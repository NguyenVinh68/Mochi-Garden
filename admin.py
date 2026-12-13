"""Separate administrator area, led by the 200-item product catalogue."""

import re
import secrets
import time
from functools import wraps

from flask import Blueprint, abort, g, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

import app as core
from products import RARITIES, RARITY_ORDER

admin_bp = Blueprint("admin", __name__)


def admin_only(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        user = core.current_user()
        if user is None or user["role"] != "admin":
            if request.path.startswith("/admin/api/"):
                return jsonify({"error": "Khu vực này dành riêng cho quản trị viên."}), 403
            return redirect(url_for("admin.admin_login"))
        g.admin = user
        return function(*args, **kwargs)
    return wrapper


@admin_bp.get("/admin/login")
def admin_login():
    user = core.current_user()
    if user and user["role"] == "admin":
        return redirect(url_for("admin.admin_home"))
    return render_template("admin_login.html", csrf_token=core.csrf_value())


@admin_bp.get("/admin/setup")
def admin_setup():
    with core.connect_db() as connection:
        existing = connection.execute("SELECT 1 FROM users WHERE role='admin' LIMIT 1").fetchone()
    if existing:
        return redirect(url_for("admin.admin_login"))
    return render_template("admin_setup.html", csrf_token=core.csrf_value())


@admin_bp.post("/admin/api/setup")
def admin_setup_action():
    data = core.payload()
    username = core.clean_label(data.get("username"))
    password = data.get("password")
    if not 3 <= len(username) <= 24 or not re.fullmatch(r"[\w.-]+", username, re.UNICODE):
        return jsonify({"error": "Tên quản trị cần từ 3–24 ký tự: chữ, số, dấu chấm, gạch ngang hoặc gạch dưới."}), 400
    if not isinstance(password, str) or not 10 <= len(password) <= 128:
        return jsonify({"error": "Mật khẩu cần từ 10 đến 128 ký tự."}), 400
    with core.ledger_lock, core.connect_db() as connection:
        if connection.execute("SELECT 1 FROM users WHERE role='admin' LIMIT 1").fetchone():
            return jsonify({"error": "Tài khoản quản trị đã được thiết lập."}), 409
        try:
            cursor = connection.execute(
                "INSERT INTO users(username,username_key,password_hash,created_at,role) VALUES(?,?,?,?, 'admin')",
                (username, username.casefold(), generate_password_hash(password), time.time()),
            )
        except core.sqlite3.IntegrityError:
            return jsonify({"error": "Tên đăng nhập này đã được sử dụng."}), 409
        user_id = cursor.lastrowid
        address = core.new_address()
        label = username + " · admin"
        connection.execute("INSERT INTO wallets(address,owner_id,label,created_at) VALUES(?,?,?,?)", (address, user_id, label, time.time()))
        connection.execute("INSERT INTO box_inventory(wallet_address,owner_id,count,updated_at) VALUES(?,?,0,?)", (address, user_id, time.time()))
        core.ledger["wallets"][address] = {"label": label, "owner_id": user_id, "system": False}
        core.grant_admin_starting_fund(connection, core.ledger, user_id, address, label)
        core.persist_ledger(connection)
        csrf = core.issue_csrf_after_auth_change()
        session["user_id"] = user_id
        session["active_wallet"] = address
    return jsonify({"status": "ok", "csrf_token": csrf})


@admin_bp.post("/admin/api/login")
def admin_login_action():
    data = core.payload()
    username = core.clean_label(data.get("username"))
    password = data.get("password")
    if not username or not isinstance(password, str):
        return jsonify({"error": "Nhập tên quản trị viên và mật khẩu."}), 400
    with core.connect_db() as connection:
        user = connection.execute(
            "SELECT id,username,password_hash,role FROM users WHERE username_key=?",
            (username.casefold(),),
        ).fetchone()
    if user is None or user["role"] != "admin" or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Không thể xác thực tài khoản quản trị viên."}), 401
    csrf = core.issue_csrf_after_auth_change()
    session["user_id"] = user["id"]
    wallet = core.owned_wallet(user["id"])
    if wallet:
        session["active_wallet"] = wallet["address"]
    return jsonify({"status": "ok", "csrf_token": csrf, "user": {"username": user["username"]}})


@admin_bp.post("/admin/api/logout")
@admin_only
def admin_logout():
    session.clear()
    session.permanent = True
    session["csrf_token"] = secrets.token_urlsafe(32)
    return jsonify({"status": "ok", "csrf_token": session["csrf_token"]})


@admin_bp.get("/admin")
@admin_only
def admin_home():
    return redirect(url_for("admin.admin_products"))


@admin_bp.get("/admin/products")
@admin_only
def admin_products():
    return render_template("admin.html", csrf_token=core.csrf_value(), initial_view="products")


@admin_bp.get("/admin/chain")
@admin_only
def admin_chain():
    return render_template("admin.html", csrf_token=core.csrf_value(), initial_view="chain")


@admin_bp.get("/admin/accounts")
@admin_only
def admin_accounts():
    return render_template("admin.html", csrf_token=core.csrf_value(), initial_view="accounts")


@admin_bp.get("/admin/api/session")
@admin_only
def admin_session():
    return jsonify(
        {
            "authenticated": True,
            "csrf_token": core.csrf_value(),
            "user": {"id": g.admin["id"], "username": g.admin["username"]},
        }
    )


@admin_bp.get("/admin/api/products")
@admin_only
def product_catalog():
    with core.connect_db() as connection:
        rows = connection.execute(
            "SELECT p.*, (SELECT COUNT(*) FROM collectibles c WHERE c.product_id=p.id) AS owned_count "
            "FROM products p ORDER BY p.sort_order,p.id"
        ).fetchall()
    products = [dict(row) for row in rows]
    return jsonify(
        {
            "products": products,
            "total": len(products),
            "active": sum(1 for product in products if product["active"]),
            "owned_instances": sum(int(product["owned_count"]) for product in products),
            "rarities": RARITIES,
            "rarity_order": RARITY_ORDER,
            "rarity_chances": core.active_rarity_chances(),
        }
    )


@admin_bp.post("/admin/api/products")
@admin_only
def create_product():
    data = core.payload()
    name = core.clean_label(data.get("name"))
    series = core.clean_label(data.get("series") or "Khu vườn Mochi")
    description = core.clean_label(data.get("description") or "Một người bạn mới trong khu vườn Mochi.")
    rarity = data.get("rarity", "common")
    try:
        drop_weight = max(1, min(1000000, int(data.get("drop_weight", 50))))
    except (TypeError, ValueError):
        return jsonify({"error": "Trọng số mở hộp cần là số nguyên từ 1 đến 1.000.000."}), 400
    if not 3 <= len(name) <= 80 or rarity not in RARITY_ORDER:
        return jsonify({"error": "Tên sản phẩm hoặc độ hiếm chưa hợp lệ."}), 400
    if not 2 <= len(series) <= 60:
        return jsonify({"error": "Tên bộ sưu tập cần có từ 2–60 ký tự."}), 400
    description = description[:240]
    active = 0 if data.get("active") in (False, 0, "0", "false") else 1
    product_id = "extra-" + secrets.token_hex(6)
    now = time.time()
    with core.connect_db() as connection:
        connection.execute(
            "INSERT INTO products(id,name,series,rarity,description,icon,accent,image_path,drop_weight,active,sort_order,created_at,updated_at) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                product_id, name, series, rarity, description,
                "mochi", "custom", "/static/products/garden-custom.svg", drop_weight,
                active, 1000, now, now,
            ),
        )
    return jsonify({"status": "ok", "id": product_id}), 201


@admin_bp.put("/admin/api/products/<product_id>")
@admin_only
def update_product(product_id):
    data = core.payload()
    allowed = {"name", "series", "description", "rarity", "active", "drop_weight"}
    updates = {key: data[key] for key in allowed if key in data}
    if not updates:
        return jsonify({"error": "Không có thay đổi nào."}), 400
    if "name" in updates:
        updates["name"] = core.clean_label(updates["name"])
        if not 3 <= len(updates["name"]) <= 80:
            return jsonify({"error": "Tên sản phẩm cần có từ 3–80 ký tự."}), 400
    if "series" in updates:
        updates["series"] = core.clean_label(updates["series"])
        if not 2 <= len(updates["series"]) <= 60:
            return jsonify({"error": "Tên bộ sưu tập cần có từ 2–60 ký tự."}), 400
    if "description" in updates:
        updates["description"] = core.clean_label(updates["description"])[:240]
    if "rarity" in updates and updates["rarity"] not in RARITY_ORDER:
        return jsonify({"error": "Độ hiếm chưa hợp lệ."}), 400
    if "active" in updates:
        updates["active"] = 1 if updates["active"] in (True, 1, "1", "true") else 0
    if "drop_weight" in updates:
        try:
            updates["drop_weight"] = max(1, min(1000000, int(updates["drop_weight"])))
        except (TypeError, ValueError):
            return jsonify({"error": "Trọng số mở hộp cần là số nguyên từ 1 đến 1.000.000."}), 400
    for key in {"icon", "accent"} & updates.keys():
        updates[key] = str(updates[key])[:8]
    updates["updated_at"] = time.time()
    assignment = ",".join(key + "=?" for key in updates)
    with core.connect_db() as connection:
        result = connection.execute(
            "UPDATE products SET " + assignment + " WHERE id=?",
            (*updates.values(), product_id),
        ).rowcount
    if not result:
        return jsonify({"error": "Không tìm thấy sản phẩm."}), 404
    return jsonify({"status": "ok"})


@admin_bp.delete("/admin/api/products/<product_id>")
@admin_only
def archive_product(product_id):
    with core.connect_db() as connection:
        result = connection.execute(
            "UPDATE products SET active=0,updated_at=? WHERE id=?",
            (time.time(), product_id),
        ).rowcount
    if not result:
        return jsonify({"error": "Không tìm thấy sản phẩm."}), 404
    return jsonify({"status": "ok", "archived": True})


@admin_bp.get("/admin/api/accounts")
@admin_only
def accounts():
    with core.connect_db() as connection:
        rows = connection.execute(
            "SELECT u.id,u.username,u.role,u.created_at,"
            "(SELECT COUNT(*) FROM wallets w WHERE w.owner_id=u.id) AS wallet_count,"
            "(SELECT COUNT(*) FROM collectibles c WHERE c.owner_id=u.id) AS collection_count "
            "FROM users u ORDER BY u.created_at DESC"
        ).fetchall()
    return jsonify({"accounts": [dict(row) for row in rows]})


@admin_bp.get("/admin/api/ledger")
@admin_only
def ledger_json():
    with core.ledger_lock:
        valid, message = core.validate_chain(core.ledger)
        document = {
            "about": {
                "network": "VietCoin Garden · local educational simulation",
                "format_version": 2,
                "exported_at": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
            },
            "monetary_model": core.bitcoin_economics(),
            "validation": {"valid": valid, "message": message},
            "wallets": [
                {"address": wallet["address"], "label": wallet["label"]}
                for wallet in core.wallet_rows()
            ],
            "block_count": len(core.ledger["chain"]),
            "transaction_count": core.total_transaction_count(),
            "blocks": core.ledger["chain"],
        }
    return jsonify(document)


@admin_bp.post("/admin/api/ledger/validate")
@admin_only
def validate_ledger():
    with core.ledger_lock:
        valid, message = core.validate_chain(core.ledger)
    return jsonify({"valid": valid, "message": message})
