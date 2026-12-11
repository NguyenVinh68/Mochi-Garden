from __future__ import annotations

import json
import math
import os
import random
import re
import secrets
import sqlite3
import sys
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from functools import wraps
from getpass import getpass
from pathlib import Path
from typing import Any

from flask import Flask, abort, g, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from blockchain import (
    BOX_PRICE_SATS,
    DECIMAL_PLACES,
    HALVING_INTERVAL,
    MAX_SUPPLY_COINS,
    MAX_SUPPLY_SATS,
    MINING_DIFFICULTY,
    SATOSHIS_PER_COIN,
    STARTING_GRANT_SATS,
    Block,
    amount_sats,
    append_block,
    balance_sats,
    block_subsidy_sats,
    coins_to_sats,
    legacy_amount_to_sats,
    new_ledger,
    normalize_ledger,
    sats_to_number,
    sats_to_text,
    issued_supply_sats,
    validate_chain,
)
from products import DEFAULT_PRODUCTS, RARITIES, RARITY_ORDER
import db


BASE_DIR = Path(__file__).resolve().parent
DEFAULT_INSTANCE_DIR = (
    Path("/tmp/mochi-garden")
    if os.environ.get("VERCEL") == "1"
    else BASE_DIR / "instance"
)
INSTANCE_DIR = Path(os.environ.get("VIETCOIN_INSTANCE_DIR", DEFAULT_INSTANCE_DIR))
DATABASE_PATH = Path(os.environ.get("VIETCOIN_DATABASE", INSTANCE_DIR / "ledger.sqlite3"))
MAX_WALLETS_PER_USER = 8
BOX_PRICE = sats_to_text(BOX_PRICE_SATS)
ADMIN_STARTING_BALANCE_SATS = 100 * SATOSHIS_PER_COIN
ADMIN_FUND_MIGRATION_PREFIX = "admin_starting_fund_v1_"
# Only seed the first admin when a deployment owner supplies a private bootstrap password.
ADMIN_BOOTSTRAP_PASSWORD = os.environ.get("MOCHI_ADMIN_PASSWORD")
DEFAULT_ADMIN_PASSWORD_HASH = (
    generate_password_hash(ADMIN_BOOTSTRAP_PASSWORD)
    if ADMIN_BOOTSTRAP_PASSWORD
    else None
)


DBIntegrityError = db.IntegrityError


@contextmanager
def connect_db():
    if db.IS_MYSQL:
        with db.mysql_transaction() as connection:
            yield connection
        return
    INSTANCE_DIR.mkdir(parents=True, exist_ok=True)
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH, timeout=20)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 20000")
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def save_ledger(connection: sqlite3.Connection, state: dict[str, Any]) -> None:
    connection.execute(
        "INSERT INTO app_state(key, value) VALUES('ledger', ?) "
        "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
        (json.dumps(state, ensure_ascii=False, separators=(",", ":")),),
    )


def grant_admin_starting_fund(
    connection: sqlite3.Connection,
    state: dict[str, Any],
    user_id: int,
    address: str,
    label: str,
) -> bool:
    grant_key = ADMIN_FUND_MIGRATION_PREFIX + str(user_id)
    already_funded = connection.execute(
        "SELECT 1 FROM app_state WHERE key=?", (grant_key,)
    ).fetchone()
    if already_funded is not None:
        return False
    if issued_supply_sats(state) + ADMIN_STARTING_BALANCE_SATS > MAX_SUPPLY_SATS:
        return False
    grant = {
        "sender": "NETWORK",
        "sender_label": "Mạng lưới",
        "receiver": address,
        "receiver_label": label,
        "amount": sats_to_text(ADMIN_STARTING_BALANCE_SATS),
        "amount_sats": ADMIN_STARTING_BALANCE_SATS,
        "timestamp": time.time(),
        "kind": "mint",
        "details": {"note": "Quỹ khởi điểm quản trị · 100 VCO"},
    }
    append_block(state, [grant])
    connection.execute(
        "INSERT INTO app_state(key,value) VALUES(?, 'done')", (grant_key,)
    )
    return True


def ensure_relistable_trade_listings(connection: sqlite3.Connection) -> None:
    indexes = connection.execute("PRAGMA index_list(trade_listings)").fetchall()
    for index in indexes:
        if not index["unique"] or index["partial"]:
            continue
        index_name = str(index["name"]).replace('"', '""')
        indexed_columns = connection.execute(
            f'PRAGMA index_info("{index_name}")'
        ).fetchall()
        if [column["name"] for column in indexed_columns] != ["collectible_id"]:
            continue

        connection.execute(
            "ALTER TABLE trade_listings RENAME TO trade_listings_legacy"
        )
        connection.execute(
            """CREATE TABLE trade_listings (
                id TEXT PRIMARY KEY,
                collectible_id TEXT NOT NULL REFERENCES collectibles(id),
                seller_id INTEGER NOT NULL REFERENCES users(id),
                seller_wallet TEXT NOT NULL,
                desired_rarity TEXT,
                status TEXT NOT NULL DEFAULT 'open',
                created_at REAL NOT NULL,
                updated_at REAL NOT NULL
            )"""
        )
        connection.execute(
            "INSERT INTO trade_listings"
            "(id,collectible_id,seller_id,seller_wallet,desired_rarity,status,created_at,updated_at) "
            "SELECT id,collectible_id,seller_id,seller_wallet,desired_rarity,status,created_at,updated_at "
            "FROM trade_listings_legacy"
        )
        connection.execute("DROP TABLE trade_listings_legacy")
        break

    connection.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS uq_trade_listings_open_collectible "
        "ON trade_listings(collectible_id) WHERE status='open'"
    )


SHARED_SCHEMA_MARKER = "mysql_schema_v1"


def load_ledger_state(connection) -> dict[str, Any]:
    saved = connection.execute(
        "SELECT value FROM app_state WHERE key='ledger'"
    ).fetchone()
    if saved is None:
        return new_ledger()
    try:
        return normalize_ledger(json.loads(saved["value"]))
    except (TypeError, ValueError, json.JSONDecodeError):
        return new_ledger()


def session_secret(connection) -> str:
    return connection.execute(
        "SELECT value FROM app_state WHERE key='session_secret'"
    ).fetchone()["value"]


def initialize_storage() -> tuple[dict[str, Any], str]:
    if not db.IS_MYSQL:
        INSTANCE_DIR.mkdir(parents=True, exist_ok=True)
    with db.shared_lock(), connect_db() as connection:
        if db.IS_MYSQL:
            if db.table_exists(connection, "app_state") and connection.execute(
                "SELECT 1 FROM app_state WHERE key=?", (SHARED_SCHEMA_MARKER,)
            ).fetchone():
                # Already set up by an earlier instance: just read the shared state.
                return load_ledger_state(connection), session_secret(connection)
            create_shared_storage(connection)
        else:
            create_local_storage(connection)
        seed_storage(connection)
        state = load_ledger_state(connection)
        repair_storage(connection, state)
        save_ledger(connection, state)
        if db.IS_MYSQL:
            connection.execute(
                "INSERT INTO app_state(key,value) VALUES(?, 'done')", (SHARED_SCHEMA_MARKER,)
            )
        return state, session_secret(connection)


def create_shared_storage(connection) -> None:
    connection.executescript(db.MYSQL_SCHEMA)
    # A new server database gets today's catalogue directly, so the old SQLite
    # catalogue migrations only need to be recorded as done.
    connection.executemany(
        "INSERT OR IGNORE INTO app_state(key,value) VALUES(?, 'done')",
        [("catalog_rarity_200_v1",), ("catalog_rarity_200_v2",)],
    )


def create_local_storage(connection) -> None:
    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            username_key TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at REAL NOT NULL,
            role TEXT NOT NULL DEFAULT 'user'
        );
        CREATE TABLE IF NOT EXISTS wallets (
            address TEXT PRIMARY KEY,
            owner_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            label TEXT NOT NULL,
            created_at REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS app_state (key TEXT PRIMARY KEY, value TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS products (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            series TEXT NOT NULL,
            rarity TEXT NOT NULL,
            description TEXT NOT NULL,
            icon TEXT NOT NULL,
            accent TEXT NOT NULL,
            image_path TEXT NOT NULL DEFAULT '',
            drop_weight INTEGER NOT NULL DEFAULT 50,
            active INTEGER NOT NULL DEFAULT 1,
            sort_order INTEGER NOT NULL DEFAULT 0,
            created_at REAL NOT NULL,
            updated_at REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS box_inventory (
            wallet_address TEXT PRIMARY KEY,
            owner_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            count INTEGER NOT NULL DEFAULT 0 CHECK(count >= 0),
            updated_at REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS collectibles (
            id TEXT PRIMARY KEY,
            owner_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            wallet_address TEXT NOT NULL,
            product_id TEXT NOT NULL REFERENCES products(id),
            acquired_at REAL NOT NULL,
            source TEXT NOT NULL DEFAULT 'blindbox'
        );
        CREATE TABLE IF NOT EXISTS trade_listings (
            id TEXT PRIMARY KEY,
            collectible_id TEXT NOT NULL REFERENCES collectibles(id),
            seller_id INTEGER NOT NULL REFERENCES users(id),
            seller_wallet TEXT NOT NULL,
            desired_rarity TEXT,
            status TEXT NOT NULL DEFAULT 'open',
            created_at REAL NOT NULL,
            updated_at REAL NOT NULL
        );
        """
    )
    ensure_relistable_trade_listings(connection)
    columns = {row["name"] for row in connection.execute("PRAGMA table_info(users)").fetchall()}
    if "role" not in columns:
        connection.execute("ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'user'")

    product_columns = {row["name"] for row in connection.execute("PRAGMA table_info(products)").fetchall()}
    if "image_path" not in product_columns:
        connection.execute("ALTER TABLE products ADD COLUMN image_path TEXT NOT NULL DEFAULT ''")
    if "drop_weight" not in product_columns:
        connection.execute("ALTER TABLE products ADD COLUMN drop_weight INTEGER NOT NULL DEFAULT 50")


def seed_storage(connection) -> None:
    now = time.time()
    connection.executemany(
        "INSERT OR IGNORE INTO products"
        "(id,name,series,rarity,description,icon,accent,image_path,drop_weight,active,sort_order,created_at,updated_at) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [
            (
                product["id"], product["name"], product["series"], product["rarity"],
                product["description"], product["icon"], product["accent"],
                product["image_path"], product["drop_weight"],
                int(product["active"]), product["sort_order"], now, now,
            )
            for product in DEFAULT_PRODUCTS
        ],
    )
    if not db.IS_MYSQL:
        # Old local databases may predate the artwork and rarity columns' current values.
        backfill_local_catalogue(connection)
    seed_admin_and_secret(connection)


def backfill_local_catalogue(connection) -> None:
    # Backfill the new artwork for old records, preserving admin-edited product weights.
    connection.executemany(
        "UPDATE products SET image_path=? WHERE id=? AND image_path=''",
        [(product["image_path"], product["id"]) for product in DEFAULT_PRODUCTS],
    )
    rarity_migration = connection.execute(
        "SELECT value FROM app_state WHERE key='catalog_rarity_200_v1'"
    ).fetchone()
    if rarity_migration is None:
        # The new rows were initially seeded from the full-series rarity list;
        # rebalance those 100 additions once without touching the original catalogue.
        connection.executemany(
            "UPDATE products SET rarity=? WHERE id=?",
            [(product["rarity"], product["id"]) for product in DEFAULT_PRODUCTS[100:]],
        )
        connection.execute(
            "INSERT INTO app_state(key,value) VALUES('catalog_rarity_200_v1','done')"
        )

    rarity_migration_v2 = connection.execute(
        "SELECT value FROM app_state WHERE key='catalog_rarity_200_v2'"
    ).fetchone()
    if rarity_migration_v2 is None:
        # Apply the harder 70 / 20 / 7 / 2 / 1 default across built-in items.
        # Owned collectibles keep their IDs and history; only their catalogue tier changes.
        connection.executemany(
            "UPDATE products SET rarity=?,updated_at=? WHERE id=?",
            [(product["rarity"], time.time(), product["id"]) for product in DEFAULT_PRODUCTS],
        )
        connection.execute(
            "INSERT INTO app_state(key,value) VALUES('catalog_rarity_200_v2','done')"
        )


def seed_admin_and_secret(connection) -> None:
    # Seed an admin only when a private bootstrap password is configured.
    admin_exists = connection.execute(
        "SELECT 1 FROM users WHERE username_key='admin'"
    ).fetchone()
    if admin_exists is None and DEFAULT_ADMIN_PASSWORD_HASH is not None:
        cursor = connection.execute(
            "INSERT INTO users(username,username_key,password_hash,created_at,role) VALUES(?,?,?,?, 'admin')",
            ("admin", "admin", DEFAULT_ADMIN_PASSWORD_HASH, time.time()),
        )
        admin_id = cursor.lastrowid
        admin_address = "VC-" + secrets.token_hex(9).upper()
        admin_label = "admin · quản trị"
        connection.execute(
            "INSERT INTO wallets(address,owner_id,label,created_at) VALUES(?,?,?,?)",
            (admin_address, admin_id, admin_label, time.time()),
        )
        connection.execute(
            "INSERT INTO box_inventory(wallet_address,owner_id,count,updated_at) VALUES(?,?,0,?)",
            (admin_address, admin_id, time.time()),
        )

    secret = connection.execute(
        "SELECT value FROM app_state WHERE key='session_secret'"
    ).fetchone()
    if secret is None:
        connection.execute(
            "INSERT INTO app_state(key,value) VALUES('session_secret',?)",
            (secrets.token_hex(32),),
        )


def repair_storage(connection, state: dict[str, Any]) -> None:
    wallet_rows = connection.execute(
        "SELECT address,owner_id,label FROM wallets"
    ).fetchall()
    for wallet in wallet_rows:
        state["wallets"].setdefault(
            wallet["address"],
            {"label": wallet["label"], "owner_id": wallet["owner_id"], "system": False},
        )
        connection.execute(
            "INSERT OR IGNORE INTO box_inventory(wallet_address,owner_id,count,updated_at) "
            "VALUES(?,?,0,?)",
            (wallet["address"], wallet["owner_id"], time.time()),
        )

    admin_wallets = connection.execute(
        "SELECT u.id AS user_id,w.address,w.label FROM users u JOIN wallets w ON w.owner_id=u.id "
        "WHERE u.role='admin' AND w.address=(SELECT address FROM wallets w2 WHERE w2.owner_id=u.id "
        "ORDER BY w2.created_at,w2.address LIMIT 1)"
    ).fetchall()
    for admin_wallet in admin_wallets:
        grant_admin_starting_fund(
            connection,
            state,
            int(admin_wallet["user_id"]),
            admin_wallet["address"],
            admin_wallet["label"],
        )


ledger, app_secret = initialize_storage()


def refresh_ledger() -> None:
    """Reload the shared ledger so this instance sees writes made by the others."""
    if not db.IS_MYSQL:
        return
    with connect_db() as connection:
        state = load_ledger_state(connection)
    # update() swaps each top-level value at once, so a concurrent reader never sees missing keys.
    ledger.update(state)


ledger_lock = db.LedgerLock(refresh_ledger)

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY") or app_secret,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("VIETCOIN_COOKIE_SECURE") == "1",
    PERMANENT_SESSION_LIFETIME=60 * 60 * 24,
    MAX_CONTENT_LENGTH=1024 * 1024,
)


def persist_ledger(connection: sqlite3.Connection | None = None) -> None:
    if connection is not None:
        save_ledger(connection, ledger)
    else:
        with connect_db() as db:
            save_ledger(db, ledger)


def csrf_value() -> str:
    token = session.get("csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["csrf_token"] = token
    return token


@app.before_request
def protect_requests():
    protected = request.path.startswith("/api/") or request.path.startswith("/admin/api/")
    if protected and request.method in {"POST", "PUT", "PATCH", "DELETE"}:
        expected = session.get("csrf_token", "")
        supplied = request.headers.get("X-CSRF-Token", "")
        if not expected or not supplied or not secrets.compare_digest(expected, supplied):
            return jsonify({"error": "Phiên làm việc đã hết hạn. Hãy tải lại trang rồi thử lại."}), 400


@app.before_request
def sync_shared_ledger():
    # With a shared database another instance may have written since our last request.
    if db.IS_MYSQL and (request.path.startswith("/api/") or request.path.startswith("/admin/api/")):
        refresh_ledger()


@app.after_request
def secure_response(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "same-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; img-src 'self' data:; "
        "style-src 'self' https://fonts.googleapis.com; "
        "script-src 'self'; font-src 'self' https://fonts.gstatic.com; connect-src 'self'; "
        "object-src 'none'; base-uri 'self'; frame-ancestors 'none'"
    )
    if request.path.startswith("/api/") or request.path.startswith("/admin/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


def current_user():
    user_id = session.get("user_id")
    if not isinstance(user_id, int):
        return None
    with connect_db() as connection:
        return connection.execute(
            "SELECT id,username,created_at,role FROM users WHERE id=?", (user_id,)
        ).fetchone()


def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        user = current_user()
        if user is None:
            return jsonify({"error": "Vui lòng đăng nhập để tiếp tục."}), 401
        g.user = user
        return function(*args, **kwargs)
    return wrapper


def admin_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        user = current_user()
        if user is None or user["role"] != "admin":
            if request.path.startswith("/admin/api/"):
                return jsonify({"error": "Khu vực này dành riêng cho quản trị viên."}), 403
            return redirect(url_for("admin.admin_login"))
        g.admin = user
        return function(*args, **kwargs)
    return wrapper


def issue_csrf_after_auth_change() -> str:
    session.clear()
    session.permanent = True
    session["csrf_token"] = secrets.token_urlsafe(32)
    return session["csrf_token"]


def payload() -> dict[str, Any]:
    value = request.get_json(silent=True)
    return value if isinstance(value, dict) else {}


def clean_label(value: Any) -> str:
    if not isinstance(value, str):
        return ""
    return " ".join(value.strip().split())


def new_address() -> str:
    return "VC-" + secrets.token_hex(9).upper()


def wallet_rows(owner_id: int | None = None) -> list[dict[str, Any]]:
    sql = "SELECT address,owner_id,label,created_at FROM wallets"
    parameters: tuple[Any, ...] = ()
    if owner_id is not None:
        sql += " WHERE owner_id=?"
        parameters = (owner_id,)
    sql += " ORDER BY created_at,address"
    with connect_db() as connection:
        return [dict(row) for row in connection.execute(sql, parameters).fetchall()]


def owned_wallet(user_id: int, address: str | None = None):
    with connect_db() as connection:
        if address:
            return connection.execute(
                "SELECT address,owner_id,label,created_at FROM wallets WHERE owner_id=? AND address=?",
                (user_id, address),
            ).fetchone()
        return connection.execute(
            "SELECT address,owner_id,label,created_at FROM wallets WHERE owner_id=? ORDER BY created_at,address LIMIT 1",
            (user_id,),
        ).fetchone()


def active_wallet(user_id: int):
    selected = session.get("active_wallet")
    wallet = owned_wallet(user_id, selected if isinstance(selected, str) else None)
    if wallet is None:
        wallet = owned_wallet(user_id)
        if wallet:
            session["active_wallet"] = wallet["address"]
    return wallet


def product_rows(active_only: bool = False) -> list[dict[str, Any]]:
    sql = "SELECT * FROM products"
    if active_only:
        sql += " WHERE active=1"
    sql += " ORDER BY sort_order,id"
    with connect_db() as connection:
        return [dict(row) for row in connection.execute(sql).fetchall()]


def get_box_count(address: str) -> int:
    with connect_db() as connection:
        row = connection.execute(
            "SELECT count FROM box_inventory WHERE wallet_address=?", (address,)
        ).fetchone()
    return int(row["count"]) if row else 0


def collectable_rows(user_id: int, address: str | None = None) -> list[dict[str, Any]]:
    sql = (
        "SELECT c.id AS instance_id,c.wallet_address,c.acquired_at,c.source,"
        "EXISTS(SELECT 1 FROM trade_listings l WHERE l.collectible_id=c.id AND l.status='open') AS is_listed,"
        "p.id,p.name,p.series,p.rarity,p.description,p.icon,p.accent,p.image_path "
        "FROM collectibles c JOIN products p ON p.id=c.product_id WHERE c.owner_id=?"
    )
    params: tuple[Any, ...] = (user_id,)
    if address:
        sql += " AND c.wallet_address=?"
        params = (user_id, address)
    sql += " ORDER BY c.acquired_at DESC"
    with connect_db() as connection:
        return [dict(row) for row in connection.execute(sql, params).fetchall()]


def legacy_collection_rows(address: str | None) -> list[dict[str, Any]]:
    if not address:
        return []
    return [
        {
            "instance_id": f"legacy-{index}",
            "name": name,
            "series": "Bộ sưu tập phiên bản trước",
            "rarity": "common",
            "description": "Vật phẩm được giữ lại từ phiên bản cũ của sổ cái.",
            "icon": "🎀",
            "accent": "♡",
            "image_path": "/static/products/garden-001.svg",
            "legacy": True,
            "is_listed": False,
        }
        for index, name in enumerate(ledger["owned_nfts"].get(address, []), 1)
    ]


def user_wallet_summary(row: sqlite3.Row | dict[str, Any]) -> dict[str, Any]:
    item = dict(row)
    address = item["address"]
    current_balance = balance_sats(ledger, address)
    staked_sats = legacy_amount_to_sats(ledger["staked"].get(address, 0))
    return {
        "address": address,
        "label": item["label"],
        "balance": sats_to_text(current_balance),
        "balance_sats": current_balance,
        "staked": sats_to_text(staked_sats),
        "staked_sats": staked_sats,
        "boxes": get_box_count(address),
        "collectibles": (
            len(collectable_rows(item.get("owner_id", 0), address))
            + len(ledger["owned_nfts"].get(address, []))
            if item.get("owner_id") else 0
        ),
    }


def make_transaction(
    sender: str,
    receiver: str,
    value_sats: int,
    kind: str,
    sender_label: str | None = None,
    receiver_label: str | None = None,
    details: dict[str, Any] | None = None,
) -> dict[str, Any]:
    wallets = ledger["wallets"]
    transaction = {
        "sender": sender,
        "sender_label": sender_label or wallets.get(sender, {}).get("label", sender),
        "receiver": receiver,
        "receiver_label": receiver_label or wallets.get(receiver, {}).get("label", receiver),
        "amount": sats_to_text(value_sats),
        "amount_sats": int(value_sats),
        "timestamp": time.time(),
        "kind": kind,
    }
    if details:
        transaction["details"] = details
    return transaction


def seal_transactions(transactions: list[dict[str, Any]]) -> dict[str, Any]:
    batch = list(ledger.get("pending_transactions", [])) + transactions
    ledger["pending_transactions"] = []
    block, _ = append_block(ledger, batch)
    return block


def total_transaction_count() -> int:
    return sum(
        len(block.get("data", []))
        for block in ledger["chain"]
        if isinstance(block.get("data"), list)
    )


def user_history(address: str, limit: int = 18) -> list[dict[str, Any]]:
    history = []
    for block in ledger["chain"]:
        transactions = block.get("data")
        for transaction in transactions if isinstance(transactions, list) else []:
            if address in {transaction.get("sender"), transaction.get("receiver")}:
                history.append({**transaction, "block": block["index"]})
    history.sort(key=lambda row: row.get("timestamp", 0), reverse=True)
    return history[:limit]


def rarity_summary(items: list[dict[str, Any]]) -> dict[str, int]:
    result = {rarity: 0 for rarity in RARITY_ORDER}
    for item in items:
        if item.get("rarity") in result:
            result[item["rarity"]] += 1
    return result


def active_rarity_chances(connection: sqlite3.Connection | None = None) -> dict[str, int]:
    if connection is None:
        with connect_db() as owned_connection:
            return active_rarity_chances(owned_connection)
    totals = {rarity: 0 for rarity in RARITY_ORDER}
    for row in connection.execute(
        "SELECT rarity,SUM(drop_weight) AS weight FROM products WHERE active=1 GROUP BY rarity"
    ).fetchall():
        if row["rarity"] in totals:
            totals[row["rarity"]] = int(row["weight"] or 0)
    total = sum(totals.values())
    if total <= 0:
        return {rarity: 0 for rarity in RARITY_ORDER}
    result = {rarity: round(weight * 100 / total, 2) for rarity, weight in totals.items()}
    # Keep the visible percentages summing exactly to 100 after rounding.
    nonzero = [rarity for rarity in RARITY_ORDER if totals[rarity]]
    if nonzero:
        result[nonzero[-1]] = round(100 - sum(result[key] for key in RARITY_ORDER if key != nonzero[-1]), 2)
    return result


def bitcoin_economics() -> dict[str, Any]:
    height = max(0, len(ledger["chain"]) - 1)
    reward = block_subsidy_sats(height)
    return {
        "ticker": "VCO",
        "unit": "VCO",
        "smallest_unit": "satoshi",
        "decimals": DECIMAL_PLACES,
        "satoshis_per_coin": SATOSHIS_PER_COIN,
        "max_supply": str(MAX_SUPPLY_COINS),
        "max_supply_sats": MAX_SUPPLY_SATS,
        "issued": sats_to_text(issued_supply_sats(ledger)),
        "issued_sats": issued_supply_sats(ledger),
        "halving_interval": HALVING_INTERVAL,
        "next_halving_height": ((height // HALVING_INTERVAL) + 1) * HALVING_INTERVAL,
        "height": height,
        "scheduled_subsidy": sats_to_text(reward),
        "scheduled_subsidy_sats": reward,
        "price_source": "Mô phỏng nội bộ · không có giá quy đổi BTC/thị trường",
    }


def directory_rows() -> list[dict[str, Any]]:
    result = []
    for row in wallet_rows():
        address = row["address"]
        if address in {"SHOP", "MARKET"}:
            continue
        sats = balance_sats(ledger, address)
        result.append(
            {"address": address, "label": row["label"], "balance": sats_to_text(sats), "balance_sats": sats}
        )
    return sorted(result, key=lambda item: item["balance_sats"], reverse=True)


def dashboard_data(user: sqlite3.Row, selected: sqlite3.Row) -> dict[str, Any]:
    address = selected["address"]
    wallets = [user_wallet_summary(row) for row in wallet_rows(user["id"])]
    collection = collectable_rows(user["id"], address)
    legacy_collection = legacy_collection_rows(address)
    box_count = get_box_count(address)
    issued = issued_supply_sats(ledger)
    valid, message = validate_chain(ledger)
    network = {
        "blocks": len(ledger["chain"]),
        "transactions": total_transaction_count(),
        "wallets": len(directory_rows()),
        "issued": sats_to_text(issued),
        "issued_sats": issued,
        "max_supply": str(MAX_SUPPLY_COINS),
        "difficulty": int(ledger.get("difficulty", MINING_DIFFICULTY)),
        "valid": valid,
        "validation_message": message,
    }
    series = []
    total = 0
    # Đếm cột mốc hành trình trên mọi ví của người chơi, dựa vào sổ cái (bền hơn lịch sử 18 dòng của một ví).
    own_addresses = {wallet["address"] for wallet in wallets}
    journey = {"bought": 0, "opened": 0, "traded": 0}
    journey_kinds = {"blindbox_purchase": "bought", "blindbox_open": "opened", "collectible_trade": "traded"}
    for block in ledger["chain"]:
        for transaction in block.get("data", []) if isinstance(block.get("data"), list) else []:
            if transaction.get("kind") in {"mint", "mining_reward"}:
                total += amount_sats(transaction)
            key = journey_kinds.get(transaction.get("kind"))
            if key and own_addresses & {transaction.get("sender"), transaction.get("receiver")}:
                journey[key] += 1
        series.append({"index": block["index"], "issued_sats": total, "issued": sats_to_text(total)})
    return {
        "user": {"id": user["id"], "username": user["username"], "role": user["role"]},
        "active_wallet": user_wallet_summary(selected),
        "wallets": wallets,
        "directory": directory_rows(),
        "history": user_history(address),
        "collection_preview": (collection + legacy_collection)[:6],
        "collection_count": len(collection) + len(legacy_collection),
        "rarity_counts": rarity_summary(collection + legacy_collection),
        "rarity_chances": active_rarity_chances(),
        "blindboxes": box_count,
        "box_price": sats_to_text(BOX_PRICE_SATS),
        "box_price_sats": BOX_PRICE_SATS,
        "network": network,
        "economics": bitcoin_economics(),
        "supply_series": series,
        "journey": journey,
    }


@app.get("/")
def home():
    return render_template("index.html", csrf_token=csrf_value())


@app.get("/favicon.ico")
def favicon():
    return redirect(url_for("static", filename="favicon.svg"), code=301)


@app.get("/explorer")
def explorer():
    if current_user() is None:
        return redirect(url_for("home"))
    return render_template("explorer.html", csrf_token=csrf_value())


@app.get("/api/session")
def session_info():
    token = csrf_value()
    user = current_user()
    if user is None:
        return jsonify({"authenticated": False, "csrf_token": token})
    wallet = active_wallet(user["id"])
    return jsonify(
        {
            "authenticated": True,
            "csrf_token": token,
            "user": {"id": user["id"], "username": user["username"], "role": user["role"]},
            "active_wallet": user_wallet_summary(wallet) if wallet else None,
        }
    )


@app.post("/api/auth/register")
def register():
    data = payload()
    username = clean_label(data.get("username"))
    password = data.get("password")
    if not 3 <= len(username) <= 24 or not re.fullmatch(r"[\w.-]+", username, re.UNICODE):
        return jsonify({"error": "Tên đăng nhập cần từ 3–24 ký tự: chữ, số, dấu chấm, gạch ngang hoặc gạch dưới."}), 400
    if not isinstance(password, str) or not 10 <= len(password) <= 128:
        return jsonify({"error": "Mật khẩu cần có từ 10 đến 128 ký tự."}), 400
    with ledger_lock:
        try:
            with connect_db() as connection:
                if issued_supply_sats(ledger) + STARTING_GRANT_SATS > MAX_SUPPLY_SATS:
                    return jsonify({"error": "Đã đạt giới hạn phát hành tối đa 21 triệu VCO."}), 409
                cursor = connection.execute(
                    "INSERT INTO users(username,username_key,password_hash,created_at,role) VALUES(?,?,?,?, 'user')",
                    (username, username.casefold(), generate_password_hash(password), time.time()),
                )
                user_id = cursor.lastrowid
                address = new_address()
                label = username + " · chính"
                connection.execute(
                    "INSERT INTO wallets(address,owner_id,label,created_at) VALUES(?,?,?,?)",
                    (address, user_id, label, time.time()),
                )
                connection.execute(
                    "INSERT INTO box_inventory(wallet_address,owner_id,count,updated_at) VALUES(?,?,0,?)",
                    (address, user_id, time.time()),
                )
                ledger["wallets"][address] = {"label": label, "owner_id": user_id, "system": False}
                allocation = make_transaction(
                    "NETWORK", address, STARTING_GRANT_SATS, "mint", "Mạng lưới", label,
                    {"note": "Thưởng bắt đầu · 5 VCO"},
                )
                seal_transactions([allocation])
                persist_ledger(connection)
                csrf = issue_csrf_after_auth_change()
                session["user_id"] = user_id
                session["active_wallet"] = address
                return jsonify(
                    {
                        "status": "ok",
                        "csrf_token": csrf,
                        "user": {"id": user_id, "username": username, "role": "user"},
                    }
                ), 201
        except DBIntegrityError:
            return jsonify({"error": "Tên đăng nhập này đã được sử dụng."}), 409


@app.post("/api/auth/login")
def login():
    data = payload()
    username = clean_label(data.get("username"))
    password = data.get("password")
    if not username or not isinstance(password, str):
        return jsonify({"error": "Nhập tên đăng nhập và mật khẩu."}), 400
    with connect_db() as connection:
        user = connection.execute(
            "SELECT id,username,password_hash,role FROM users WHERE username_key=?",
            (username.casefold(),),
        ).fetchone()
    if user is None or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Tên đăng nhập hoặc mật khẩu chưa đúng."}), 401
    issue_csrf_after_auth_change()
    session["user_id"] = user["id"]
    wallet = owned_wallet(user["id"])
    if wallet:
        session["active_wallet"] = wallet["address"]
    return jsonify(
        {
            "status": "ok",
            "csrf_token": session["csrf_token"],
            "user": {"id": user["id"], "username": user["username"], "role": user["role"]},
        }
    )


@app.post("/api/auth/logout")
def logout():
    session.clear()
    session.permanent = True
    session["csrf_token"] = secrets.token_urlsafe(32)
    return jsonify({"status": "ok", "csrf_token": session["csrf_token"]})


@app.get("/api/dashboard")
@login_required
def dashboard():
    selected = active_wallet(g.user["id"])
    if selected is None:
        return jsonify({"error": "Tài khoản chưa có ví."}), 409
    with ledger_lock:
        return jsonify(dashboard_data(g.user, selected))


@app.post("/api/wallets")
@login_required
def create_wallet():
    label = clean_label(payload().get("label"))
    if not 2 <= len(label) <= 32 or any(ord(char) < 32 for char in label):
        return jsonify({"error": "Tên ví cần có từ 2–32 ký tự."}), 400
    with ledger_lock, connect_db() as connection:
        rows = connection.execute(
            "SELECT label FROM wallets WHERE owner_id=?", (g.user["id"],)
        ).fetchall()
        if len(rows) >= MAX_WALLETS_PER_USER:
            return jsonify({"error": "Mỗi tài khoản có thể tạo tối đa 8 ví."}), 400
        if label.casefold() in {row["label"].casefold() for row in rows}:
            return jsonify({"error": "Bạn đã có một ví cùng tên."}), 409
        address = new_address()
        connection.execute(
            "INSERT INTO wallets(address,owner_id,label,created_at) VALUES(?,?,?,?)",
            (address, g.user["id"], label, time.time()),
        )
        connection.execute(
            "INSERT INTO box_inventory(wallet_address,owner_id,count,updated_at) VALUES(?,?,0,?)",
            (address, g.user["id"], time.time()),
        )
        ledger["wallets"][address] = {"label": label, "owner_id": g.user["id"], "system": False}
        persist_ledger(connection)
    session["active_wallet"] = address
    return jsonify({"status": "ok", "address": address, "label": label}), 201


@app.post("/api/wallets/active")
@login_required
def select_wallet():
    address = payload().get("address")
    if not isinstance(address, str):
        return jsonify({"error": "Ví cần chọn không hợp lệ."}), 400
    wallet = owned_wallet(g.user["id"], address)
    if wallet is None:
        return jsonify({"error": "Ví này không thuộc tài khoản hiện tại."}), 403
    session["active_wallet"] = address
    return jsonify({"status": "ok", "address": address})


@app.post("/api/transactions")
@login_required
def send_transaction():
    data = payload()
    receiver = data.get("receiver")
    if not isinstance(receiver, str):
        return jsonify({"error": "Hãy chọn ví nhận."}), 400
    try:
        value_sats = coins_to_sats(data.get("amount"))
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    sender = active_wallet(g.user["id"])
    destination = next((row for row in wallet_rows() if row["address"] == receiver), None)
    if sender is None or destination is None or receiver in {"SHOP", "MARKET"}:
        return jsonify({"error": "Không tìm thấy ví gửi hoặc nhận."}), 404
    if receiver == sender["address"]:
        return jsonify({"error": "Không thể gửi VCO cho chính ví đang chọn."}), 400
    with ledger_lock:
        if balance_sats(ledger, sender["address"]) < value_sats:
            return jsonify({"error": "Số dư VCO khả dụng không đủ."}), 400
        transaction = make_transaction(
            sender["address"], receiver, value_sats, "transfer", sender["label"], destination["label"]
        )
        seal_transactions([transaction])
        persist_ledger()
    return jsonify({"status": "ok", "amount": sats_to_text(value_sats), "amount_sats": value_sats})


@app.post("/api/stake")
@login_required
def stake():
    try:
        value_sats = coins_to_sats(payload().get("amount"))
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    wallet = active_wallet(g.user["id"])
    if wallet is None:
        return jsonify({"error": "Không tìm thấy ví."}), 409
    address = wallet["address"]
    with ledger_lock:
        if balance_sats(ledger, address) < value_sats:
            return jsonify({"error": "Số dư khả dụng không đủ để stake."}), 400
        new_stake = legacy_amount_to_sats(ledger["staked"].get(address, 0)) + value_sats
        ledger["staked"][address] = sats_to_text(new_stake)
        persist_ledger()
    return jsonify({"status": "ok", "staked": sats_to_text(new_stake), "staked_sats": new_stake})


@app.post("/api/unstake")
@login_required
def unstake():
    try:
        value_sats = coins_to_sats(payload().get("amount"))
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    wallet = active_wallet(g.user["id"])
    if wallet is None:
        return jsonify({"error": "Không tìm thấy ví."}), 409
    address = wallet["address"]
    with ledger_lock:
        existing = legacy_amount_to_sats(ledger["staked"].get(address, 0))
        if existing < value_sats:
            return jsonify({"error": "Số stake hiện tại không đủ."}), 400
        remaining = existing - value_sats
        ledger["staked"][address] = sats_to_text(remaining)
        persist_ledger()
    return jsonify({"status": "ok", "staked": sats_to_text(remaining), "staked_sats": remaining})


@app.get("/api/shop")
@login_required
def shop():
    wallet = active_wallet(g.user["id"])
    if wallet is None:
        return jsonify({"error": "Không tìm thấy ví."}), 409
    return jsonify(
        {
            "products": product_rows(active_only=True),
            "box_price": sats_to_text(BOX_PRICE_SATS),
            "box_price_sats": BOX_PRICE_SATS,
            "box_count": get_box_count(wallet["address"]),
            "rarities": RARITIES,
            "rarity_chances": active_rarity_chances(),
            "box_theme": "Khu vườn Mochi",
        }
    )


@app.post("/api/boxes/buy")
@login_required
def buy_box():
    wallet = active_wallet(g.user["id"])
    if wallet is None:
        return jsonify({"error": "Không tìm thấy ví."}), 409
    address = wallet["address"]
    with ledger_lock, connect_db() as connection:
        if balance_sats(ledger, address) < BOX_PRICE_SATS:
            return jsonify({"error": "Ví chưa đủ 1 VCO để mua hộp."}), 400
        inventory = connection.execute(
            "SELECT count FROM box_inventory WHERE wallet_address=?", (address,)
        ).fetchone()
        if inventory and inventory["count"] >= 100:
            return jsonify({"error": "Ví đã có tối đa 100 hộp chưa mở."}), 400
        transaction = make_transaction(
            address, "SHOP", BOX_PRICE_SATS, "blindbox_purchase", wallet["label"], "Cửa hàng Blindbox"
        )
        seal_transactions([transaction])
        count = (int(inventory["count"]) if inventory else 0) + 1
        connection.execute(
            "INSERT INTO box_inventory(wallet_address,owner_id,count,updated_at) VALUES(?,?,?,?) "
            "ON CONFLICT(wallet_address) DO UPDATE SET count=excluded.count,updated_at=excluded.updated_at",
            (address, g.user["id"], count, time.time()),
        )
        persist_ledger(connection)
    return jsonify({"status": "ok", "box_count": count, "price": sats_to_text(BOX_PRICE_SATS)})


def choose_product(connection: sqlite3.Connection) -> sqlite3.Row | None:
    available = connection.execute(
        "SELECT id,name,series,rarity,description,icon,accent,image_path,drop_weight FROM products WHERE active=1"
    ).fetchall()
    if not available:
        return None
    return random.choices(
        available,
        weights=[max(1, int(item["drop_weight"] or 1)) for item in available],
        k=1,
    )[0]


@app.post("/api/boxes/open")
@login_required
def open_box():
    wallet = active_wallet(g.user["id"])
    if wallet is None:
        return jsonify({"error": "Không tìm thấy ví."}), 409
    address = wallet["address"]
    with ledger_lock, connect_db() as connection:
        inventory = connection.execute(
            "SELECT count FROM box_inventory WHERE wallet_address=? AND owner_id=?",
            (address, g.user["id"]),
        ).fetchone()
        if not inventory or inventory["count"] < 1:
            return jsonify({"error": "Bạn chưa có hộp nào. Hãy ghé cửa hàng trước."}), 400
        product = choose_product(connection)
        if product is None:
            return jsonify({"error": "Cửa hàng đang tạm hết vật phẩm."}), 503
        instance_id = secrets.token_urlsafe(12)
        now = time.time()
        connection.execute(
            "INSERT INTO collectibles(id,owner_id,wallet_address,product_id,acquired_at,source) "
            "VALUES(?,?,?,?,?,'blindbox')",
            (instance_id, g.user["id"], address, product["id"], now),
        )
        connection.execute(
            "UPDATE box_inventory SET count=count-1,updated_at=? WHERE wallet_address=?",
            (now, address),
        )
        details = {
            "product_id": product["id"],
            "product_name": product["name"],
            "rarity": product["rarity"],
            "collectible_id": instance_id,
        }
        seal_transactions(
            [make_transaction(address, address, 0, "blindbox_open", wallet["label"], wallet["label"], details)]
        )
        persist_ledger(connection)
        result = dict(product)
        result.update({"instance_id": instance_id, "acquired_at": now})
        count = int(inventory["count"]) - 1
    return jsonify({"status": "ok", "product": result, "box_count": count})


@app.get("/api/collection")
@login_required
def collection():
    wallet = active_wallet(g.user["id"])
    address = wallet["address"] if wallet else None
    items = collectable_rows(g.user["id"], address)
    legacy = legacy_collection_rows(address)
    return jsonify({"items": items, "legacy_items": legacy, "rarity_counts": rarity_summary(items + legacy)})


@app.get("/api/trades")
@login_required
def trades():
    with connect_db() as connection:
        rows = connection.execute(
            "SELECT l.id AS listing_id,l.collectible_id,l.seller_id,l.seller_wallet,"
            "l.desired_rarity,l.created_at,u.username AS seller_name,"
            "c.product_id,c.acquired_at,p.name,p.series,p.rarity,p.description,p.icon,p.accent,p.image_path,l.status "
            "FROM trade_listings l JOIN users u ON u.id=l.seller_id "
            "JOIN collectibles c ON c.id=l.collectible_id JOIN products p ON p.id=c.product_id "
            "WHERE l.status='open' ORDER BY l.created_at DESC"
        ).fetchall()
        own_rows = connection.execute(
            "SELECT l.id AS listing_id,l.collectible_id,l.seller_id,l.seller_wallet,l.desired_rarity,l.status,l.created_at,"
            "u.username AS seller_name,c.product_id,c.acquired_at,p.name,p.series,p.rarity,p.description,p.icon,p.accent,p.image_path "
            "FROM trade_listings l JOIN users u ON u.id=l.seller_id "
            "JOIN collectibles c ON c.id=l.collectible_id JOIN products p ON p.id=c.product_id "
            "WHERE l.seller_id=? ORDER BY l.updated_at DESC LIMIT 100",
            (g.user["id"],),
        ).fetchall()
    return jsonify({"listings": [dict(row) for row in rows], "my_listings": [dict(row) for row in own_rows]})


@app.post("/api/trades/list")
@login_required
def list_trade_item():
    data = payload()
    instance_id = data.get("instance_id")
    desired = data.get("desired_rarity") or None
    if desired and desired not in RARITY_ORDER:
        return jsonify({"error": "Độ hiếm cần chọn không hợp lệ."}), 400
    if not isinstance(instance_id, str):
        return jsonify({"error": "Chọn vật phẩm muốn đưa lên bảng trao đổi."}), 400
    with connect_db() as connection:
        item = connection.execute(
            "SELECT c.id,c.wallet_address,c.owner_id,l.id AS listing_id "
            "FROM collectibles c LEFT JOIN trade_listings l ON l.collectible_id=c.id AND l.status='open' "
            "WHERE c.id=? AND c.owner_id=?",
            (instance_id, g.user["id"]),
        ).fetchone()
        if item is None:
            return jsonify({"error": "Vật phẩm này không thuộc bộ sưu tập của bạn."}), 404
        if item["listing_id"]:
            return jsonify({"error": "Vật phẩm này đã được đăng trao đổi."}), 409
        try:
            connection.execute(
                "INSERT INTO trade_listings(id,collectible_id,seller_id,seller_wallet,desired_rarity,status,created_at,updated_at) "
                "VALUES(?,?,?,?,?,'open',?,?)",
                (secrets.token_urlsafe(12), instance_id, g.user["id"], item["wallet_address"], desired, time.time(), time.time()),
            )
        except DBIntegrityError:
            return jsonify({"error": "Vật phẩm này đã được đăng trao đổi."}), 409
    return jsonify({"status": "ok"})


@app.post("/api/trades/cancel")
@login_required
def cancel_trade():
    listing_id = payload().get("listing_id")
    if not isinstance(listing_id, str):
        return jsonify({"error": "Không tìm thấy tin trao đổi đang mở của bạn."}), 404
    with connect_db() as connection:
        updated = connection.execute(
            "UPDATE trade_listings SET status='cancelled',updated_at=? "
            "WHERE id=? AND seller_id=? AND status='open'",
            (time.time(), listing_id, g.user["id"]),
        ).rowcount
    if not updated:
        return jsonify({"error": "Không tìm thấy tin trao đổi đang mở của bạn."}), 404
    return jsonify({"status": "ok"})


@app.post("/api/trades/accept")
@login_required
def accept_trade():
    data = payload()
    listing_id = data.get("listing_id")
    offered_id = data.get("offered_instance_id")
    if not isinstance(listing_id, str) or not isinstance(offered_id, str):
        return jsonify({"error": "Chọn tin trao đổi và vật phẩm muốn đưa."}), 400
    with ledger_lock, connect_db() as connection:
        listing = connection.execute(
            "SELECT l.*,c.product_id AS listed_product,p.name AS listed_name,p.rarity AS listed_rarity "
            "FROM trade_listings l JOIN collectibles c ON c.id=l.collectible_id "
            "JOIN products p ON p.id=c.product_id WHERE l.id=? AND l.status='open'",
            (listing_id,),
        ).fetchone()
        offered = connection.execute(
            "SELECT c.id,c.owner_id,c.wallet_address,c.product_id,p.name,p.rarity "
            "FROM collectibles c JOIN products p ON p.id=c.product_id WHERE c.id=? AND c.owner_id=?",
            (offered_id, g.user["id"]),
        ).fetchone()
        if listing is None:
            return jsonify({"error": "Tin trao đổi không còn mở."}), 404
        if listing["seller_id"] == g.user["id"]:
            return jsonify({"error": "Bạn không thể nhận tin của chính mình."}), 400
        if offered is None:
            return jsonify({"error": "Vật phẩm đem đổi không thuộc ví của bạn."}), 404
        offered_listed = connection.execute(
            "SELECT 1 FROM trade_listings WHERE collectible_id=? AND status='open'",
            (offered_id,),
        ).fetchone()
        if offered_listed is not None:
            return jsonify({"error": "Món này đang được bạn đăng trao đổi. Hãy gỡ tin trước khi dùng nó để đổi."}), 409
        if listing["desired_rarity"] and offered["rarity"] != listing["desired_rarity"]:
            return jsonify({"error": "Người đăng đang tìm vật phẩm độ hiếm " + RARITIES[listing["desired_rarity"]]["label"] + "."}), 400
        seller = connection.execute(
            "SELECT username FROM users WHERE id=?", (listing["seller_id"],)
        ).fetchone()
        now = time.time()
        connection.execute(
            "UPDATE collectibles SET owner_id=?,wallet_address=? WHERE id=?",
            (g.user["id"], offered["wallet_address"], listing["collectible_id"]),
        )
        connection.execute(
            "UPDATE collectibles SET owner_id=?,wallet_address=? WHERE id=?",
            (listing["seller_id"], listing["seller_wallet"], offered_id),
        )
        connection.execute(
            "UPDATE trade_listings SET status='completed',updated_at=? WHERE id=?",
            (now, listing_id),
        )
        seller_address = listing["seller_wallet"]
        receiver_wallet = offered["wallet_address"]
        details = {
            "offered": offered["name"],
            "received": listing["listed_name"],
            "listing_id": listing_id,
        }
        seal_transactions(
            [
                make_transaction(
                    receiver_wallet, seller_address, 0, "collectible_trade",
                    g.user["username"], seller["username"], details,
                )
            ]
        )
        persist_ledger(connection)
    return jsonify({"status": "ok", "received": listing["listed_name"], "offered": offered["name"]})


@app.get("/api/validate")
@login_required
def validate():
    with ledger_lock:
        valid, message = validate_chain(ledger)
        return jsonify({"valid": valid, "message": message})


@app.get("/api/chain")
@login_required
def chain():
    with ledger_lock:
        return jsonify(
            {
                "format": "VietCoin Garden block ledger",
                "exported_at": datetime.now(timezone.utc).isoformat(),
                "economics": bitcoin_economics(),
                "difficulty": int(ledger.get("difficulty", MINING_DIFFICULTY)),
                "validation": dict(zip(("valid", "message"), validate_chain(ledger))),
                "chain": ledger["chain"],
            }
        )


@app.get("/api/export")
@login_required
def export_chain():
    return jsonify(chain().get_json())


def create_admin_cli() -> None:
    username = clean_label(input("Admin username (3–24 chars): "))
    if not 3 <= len(username) <= 24 or not re.fullmatch(r"[\w.-]+", username, re.UNICODE):
        raise SystemExit("Tên quản trị viên không hợp lệ.")
    password = getpass("Admin password (minimum 10 chars): ")
    confirm = getpass("Confirm password: ")
    if password != confirm or len(password) < 10:
        raise SystemExit("Mật khẩu không khớp hoặc quá ngắn.")
    with connect_db() as connection:
        existing = connection.execute(
            "SELECT id FROM users WHERE username_key=?", (username.casefold(),)
        ).fetchone()
        if existing:
            raise SystemExit("Tên này đã tồn tại; hãy chọn tên quản trị viên mới.")
        cursor = connection.execute(
            "INSERT INTO users(username,username_key,password_hash,created_at,role) VALUES(?,?,?,?, 'admin')",
            (username, username.casefold(), generate_password_hash(password), time.time()),
        )
        user_id = cursor.lastrowid
        address = new_address()
        label = username + " · admin"
        connection.execute(
            "INSERT INTO wallets(address,owner_id,label,created_at) VALUES(?,?,?,?)",
            (address, user_id, label, time.time()),
        )
        connection.execute(
            "INSERT INTO box_inventory(wallet_address,owner_id,count,updated_at) VALUES(?,?,0,?)",
            (address, user_id, time.time()),
        )
        ledger["wallets"][address] = {"label": label, "owner_id": user_id, "system": False}
        grant_admin_starting_fund(connection, ledger, user_id, address, label)
        persist_ledger(connection)
    print("Admin created. Open /admin/login to manage the shop.")


if __name__ == "__main__":
    # Keep the standalone entry point and imported application on one module
    # instance so the admin blueprint can refer to the same database and ledger.
    sys.modules["app"] = sys.modules[__name__]

from admin import admin_bp

app.register_blueprint(admin_bp)


if __name__ == "__main__":
    if "--create-admin" in sys.argv:
        create_admin_cli()
    else:
        print("VietCoin Garden · http://127.0.0.1:5000")
        app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")), debug=False)
