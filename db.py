"""Database access for Mochi Garden.

Locally the app keeps using SQLite. When ``DATABASE_URL`` points at MySQL or
TiDB (``mysql://user:password@host:4000/mochi_garden``) every connection goes
to that shared server instead, so all serverless instances see the same data.

The rest of the code is written in SQLite's dialect; ``to_mysql`` translates
the handful of differences so both back-ends run the same statements.
"""

from __future__ import annotations

import logging
import os
import re
import sqlite3
import threading
import time
from contextlib import contextmanager
from decimal import Decimal
from typing import Any, Callable, Iterable, Iterator
from urllib.parse import parse_qs, unquote, urlparse

log = logging.getLogger("mochi.db")

DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()
IS_MYSQL = DATABASE_URL.startswith(("mysql://", "mysql+pymysql://", "tidb://"))

if IS_MYSQL:
    import pymysql
    from pymysql.constants import CLIENT

    IntegrityError: tuple[type[Exception], ...] = (sqlite3.IntegrityError, pymysql.err.IntegrityError)
else:
    IntegrityError = (sqlite3.IntegrityError,)

LEDGER_LOCK_NAME = "mochi_garden_ledger"
LOCK_TIMEOUT_SECONDS = 30
POOL_SIZE = 4
PING_AFTER_IDLE_SECONDS = 30


# ---------------------------------------------------------------- SQL dialect

_CONFLICT = re.compile(r"ON CONFLICT\s*\([^)]*\)\s*DO UPDATE SET", re.IGNORECASE)
_EXCLUDED = re.compile(r"\bexcluded\.(\w+)")
# `key` is a reserved word in MySQL; quote it where it is used as a column name.
_KEY_COLUMN = re.compile(r"(?<![\w`.])key(?=\s*[=,)])")


def to_mysql(sql: str, has_params: bool) -> str:
    sql = sql.replace("INSERT OR IGNORE", "INSERT IGNORE")
    sql = _CONFLICT.sub("ON DUPLICATE KEY UPDATE", sql)
    sql = _EXCLUDED.sub(r"VALUES(\1)", sql)
    sql = _KEY_COLUMN.sub("`key`", sql)
    if has_params:
        # PyMySQL formats parameters with %, so a literal % must be doubled.
        sql = sql.replace("%", "%%")
    return sql.replace("?", "%s")


MYSQL_SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(64) NOT NULL,
    username_key VARCHAR(64) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at DOUBLE NOT NULL,
    role VARCHAR(16) NOT NULL DEFAULT 'user'
) DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
CREATE TABLE IF NOT EXISTS wallets (
    address VARCHAR(64) PRIMARY KEY,
    owner_id BIGINT NOT NULL,
    label VARCHAR(128) NOT NULL,
    created_at DOUBLE NOT NULL,
    KEY idx_wallets_owner (owner_id),
    CONSTRAINT fk_wallets_owner FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE CASCADE
) DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
CREATE TABLE IF NOT EXISTS app_state (
    `key` VARCHAR(128) PRIMARY KEY,
    value LONGTEXT NOT NULL
) DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
CREATE TABLE IF NOT EXISTS products (
    id VARCHAR(64) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    series VARCHAR(255) NOT NULL,
    rarity VARCHAR(32) NOT NULL,
    description TEXT NOT NULL,
    icon VARCHAR(64) NOT NULL,
    accent VARCHAR(64) NOT NULL,
    image_path VARCHAR(255) NOT NULL DEFAULT '',
    drop_weight INT NOT NULL DEFAULT 50,
    active TINYINT NOT NULL DEFAULT 1,
    sort_order INT NOT NULL DEFAULT 0,
    created_at DOUBLE NOT NULL,
    updated_at DOUBLE NOT NULL
) DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
CREATE TABLE IF NOT EXISTS box_inventory (
    wallet_address VARCHAR(64) PRIMARY KEY,
    owner_id BIGINT NOT NULL,
    count INT NOT NULL DEFAULT 0,
    updated_at DOUBLE NOT NULL,
    KEY idx_box_inventory_owner (owner_id),
    CONSTRAINT fk_box_inventory_owner FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE CASCADE
) DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
CREATE TABLE IF NOT EXISTS collectibles (
    id VARCHAR(64) PRIMARY KEY,
    owner_id BIGINT NOT NULL,
    wallet_address VARCHAR(64) NOT NULL,
    product_id VARCHAR(64) NOT NULL,
    acquired_at DOUBLE NOT NULL,
    source VARCHAR(32) NOT NULL DEFAULT 'blindbox',
    KEY idx_collectibles_owner (owner_id, wallet_address),
    KEY idx_collectibles_product (product_id),
    CONSTRAINT fk_collectibles_owner FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_collectibles_product FOREIGN KEY (product_id) REFERENCES products(id)
) DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
CREATE TABLE IF NOT EXISTS trade_listings (
    id VARCHAR(64) PRIMARY KEY,
    collectible_id VARCHAR(64) NOT NULL,
    seller_id BIGINT NOT NULL,
    seller_wallet VARCHAR(64) NOT NULL,
    desired_rarity VARCHAR(32),
    status VARCHAR(16) NOT NULL DEFAULT 'open',
    created_at DOUBLE NOT NULL,
    updated_at DOUBLE NOT NULL,
    -- MySQL has no partial index, so closed listings store NULL here and only open ones must be unique.
    open_collectible VARCHAR(64) AS (CASE WHEN status = 'open' THEN collectible_id END) STORED,
    UNIQUE KEY uq_trade_listings_open_collectible (open_collectible),
    KEY idx_trade_listings_collectible (collectible_id),
    KEY idx_trade_listings_seller (seller_id),
    CONSTRAINT fk_trade_listings_collectible FOREIGN KEY (collectible_id) REFERENCES collectibles(id),
    CONSTRAINT fk_trade_listings_seller FOREIGN KEY (seller_id) REFERENCES users(id)
) DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin
"""


# ------------------------------------------------------- sqlite3-like wrappers

def _plain(value: Any) -> Any:
    # SUM() comes back as Decimal from MySQL; the app expects plain numbers.
    if isinstance(value, Decimal):
        return int(value) if value == value.to_integral_value() else float(value)
    return value


class Row(dict):
    """Behaves like sqlite3.Row: row["name"], row[0] and dict(row) all work."""

    def __init__(self, columns: list[str], values: Iterable[Any]):
        self._values = tuple(_plain(value) for value in values)
        super().__init__(zip(columns, self._values))

    def __getitem__(self, key: Any) -> Any:
        if isinstance(key, int):
            return self._values[key]
        return dict.__getitem__(self, key)


class Cursor:
    def __init__(self, cursor: Any):
        self._cursor = cursor

    def _columns(self) -> list[str]:
        return [column[0] for column in self._cursor.description or ()]

    def fetchone(self) -> Row | None:
        row = self._cursor.fetchone()
        return None if row is None else Row(self._columns(), row)

    def fetchall(self) -> list[Row]:
        columns = self._columns()
        return [Row(columns, row) for row in self._cursor.fetchall()]

    def __iter__(self) -> Iterator[Row]:
        return iter(self.fetchall())

    @property
    def rowcount(self) -> int:
        return self._cursor.rowcount

    @property
    def lastrowid(self) -> int:
        return self._cursor.lastrowid


class Connection:
    def __init__(self, raw: Any):
        self.raw = raw

    def execute(self, sql: str, params: Iterable[Any] = ()) -> Cursor:
        params = tuple(params)
        cursor = self.raw.cursor()
        cursor.execute(to_mysql(sql, bool(params)), params or None)
        return Cursor(cursor)

    def executemany(self, sql: str, rows: Iterable[Iterable[Any]]) -> Cursor:
        rows = [tuple(row) for row in rows]
        cursor = self.raw.cursor()
        if rows:
            cursor.executemany(to_mysql(sql, True), rows)
        return Cursor(cursor)

    def executescript(self, script: str) -> None:
        for statement in script.split(";"):
            if statement.strip():
                self.execute(statement)

    def commit(self) -> None:
        self.raw.commit()

    def rollback(self) -> None:
        self.raw.rollback()


# ------------------------------------------------------------ connection pool

_pool: list[tuple[Any, float]] = []
_pool_lock = threading.Lock()


def _connect_args() -> dict[str, Any]:
    url = urlparse(DATABASE_URL)
    options = {key: values[-1] for key, values in parse_qs(url.query).items()}
    args: dict[str, Any] = {
        "host": url.hostname,
        "port": url.port or 4000,
        "user": unquote(url.username or ""),
        "password": unquote(url.password or ""),
        "database": url.path.lstrip("/") or "mochi_garden",
        "charset": "utf8mb4",
        "autocommit": False,
        "connect_timeout": 10,
        # rowcount counts matched rows, like SQLite, not only rows whose values changed.
        "client_flag": CLIENT.FOUND_ROWS,
    }
    if options.get("ssl", "true").lower() not in {"false", "0", "off"}:
        import certifi  # TiDB Cloud only accepts verified TLS connections.

        args.update(ssl_ca=certifi.where(), ssl_verify_cert=True, ssl_verify_identity=True)
    return args


def _open() -> Any:
    args = _connect_args()
    try:
        return pymysql.connect(**args)
    except pymysql.err.OperationalError as error:
        if error.args and error.args[0] == 1049:  # unknown database: create it once
            database = args.pop("database")
            server = pymysql.connect(**args)
            try:
                with server.cursor() as cursor:
                    cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{database}` CHARACTER SET utf8mb4")
            finally:
                server.close()
            return pymysql.connect(database=database, **args)
        raise


def _checkout() -> Any:
    raw = None
    idle_since = time.time()
    with _pool_lock:
        if _pool:
            raw, idle_since = _pool.pop()
    if raw is not None and time.time() - idle_since > PING_AFTER_IDLE_SECONDS:
        try:
            raw.ping(reconnect=True)
        except Exception:
            _discard(raw)
            raw = None
    return raw if raw is not None else _open()


def _checkin(raw: Any) -> None:
    with _pool_lock:
        if len(_pool) < POOL_SIZE:
            _pool.append((raw, time.time()))
            return
    _discard(raw)


def _discard(raw: Any) -> None:
    try:
        raw.close()
    except Exception:
        pass


@contextmanager
def mysql_transaction() -> Iterator[Connection]:
    raw = _checkout()
    try:
        yield Connection(raw)
        raw.commit()
    except Exception:
        try:
            raw.rollback()
        except Exception:
            _discard(raw)
            raise
        _checkin(raw)
        raise
    else:
        _checkin(raw)


# ------------------------------------------------------- cross-instance lock

_named_lock_supported = True


@contextmanager
def shared_lock() -> Iterator[None]:
    """Serialise ledger writers across every server instance (no-op on SQLite)."""
    global _named_lock_supported
    if not IS_MYSQL or not _named_lock_supported:
        yield
        return
    raw = _checkout()
    acquired = False
    try:
        with raw.cursor() as cursor:
            try:
                cursor.execute("SELECT GET_LOCK(%s, %s)", (LEDGER_LOCK_NAME, LOCK_TIMEOUT_SECONDS))
                acquired = (cursor.fetchone() or [0])[0] == 1
            except pymysql.err.MySQLError as error:
                _named_lock_supported = False
                log.warning("GET_LOCK is unavailable (%s); ledger writes are not serialised.", error)
        if _named_lock_supported and not acquired:
            raise RuntimeError("Sổ cái đang bận, vui lòng thử lại sau giây lát.")
        yield
    finally:
        if acquired:
            try:
                with raw.cursor() as cursor:
                    cursor.execute("SELECT RELEASE_LOCK(%s)", (LEDGER_LOCK_NAME,))
            except Exception:
                _discard(raw)  # closing the session also frees its locks
                raw = None
        if raw is not None:
            try:
                raw.commit()
                _checkin(raw)
            except Exception:
                _discard(raw)


class LedgerLock:
    """Drop-in for threading.RLock that also reloads the shared ledger on entry."""

    def __init__(self, on_acquire: Callable[[], None]):
        self._on_acquire = on_acquire
        self._thread_lock = threading.RLock()
        self._local = threading.local()

    def __enter__(self) -> "LedgerLock":
        self._thread_lock.acquire()
        depth = getattr(self._local, "depth", 0)
        if depth == 0 and IS_MYSQL:
            guard = shared_lock()
            try:
                guard.__enter__()
                self._on_acquire()
            except BaseException:
                guard.__exit__(None, None, None)
                self._thread_lock.release()
                raise
            self._local.guard = guard
        self._local.depth = depth + 1
        return self

    def __exit__(self, *exc_info: Any) -> None:
        self._local.depth -= 1
        try:
            if self._local.depth == 0 and IS_MYSQL:
                guard = self._local.__dict__.pop("guard", None)
                if guard is not None:
                    guard.__exit__(None, None, None)
        finally:
            self._thread_lock.release()


def table_exists(connection: Connection, name: str) -> bool:
    row = connection.execute(
        "SELECT 1 FROM information_schema.tables WHERE table_schema=DATABASE() AND table_name=?",
        (name,),
    ).fetchone()
    return row is not None
