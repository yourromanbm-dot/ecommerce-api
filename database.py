import json
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)

USERS_FILE    = DATA_DIR / "users.json"
PRODUCTS_FILE = DATA_DIR / "products.json"
ORDERS_FILE   = DATA_DIR / "orders.json"
META_FILE     = DATA_DIR / "meta.json"


def _read(path: Path) -> dict:
    if not path.exists():
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def _write(path: Path, data: dict) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# Users

def get_users() -> dict:
    return _read(USERS_FILE)

def get_user(username: str) -> dict | None:
    return get_users().get(username)

def add_user(user: dict) -> None:
    users = get_users()
    users[user["username"]] = user
    _write(USERS_FILE, users)


# Products

def get_products() -> dict:
    return _read(PRODUCTS_FILE)

def get_product(product_id: int) -> dict | None:
    return get_products().get(str(product_id))

def save_product(product: dict) -> None:
    products = get_products()
    products[str(product["id"])] = product
    _write(PRODUCTS_FILE, products)

def remove_product(product_id: int) -> None:
    products = get_products()
    products.pop(str(product_id), None)
    _write(PRODUCTS_FILE, products)


# Orders

def get_orders() -> dict:
    return _read(ORDERS_FILE)

def get_order(order_id: int) -> dict | None:
    return get_orders().get(str(order_id))

def save_order(order: dict) -> None:
    orders = get_orders()
    orders[str(order["id"])] = order
    _write(ORDERS_FILE, orders)


# ID counters

def _get_meta() -> dict:
    if not META_FILE.exists():
        return {"next_product_id": 0, "next_order_id": 0}
    with open(META_FILE, "r") as f:
        return json.load(f)

def _save_meta(meta: dict) -> None:
    with open(META_FILE, "w") as f:
        json.dump(meta, f, indent=2)

def next_product_id() -> int:
    meta = _get_meta()
    _id = meta["next_product_id"]
    meta["next_product_id"] += 1
    _save_meta(meta)
    return _id

def next_order_id() -> int:
    meta = _get_meta()
    _id = meta["next_order_id"]
    meta["next_order_id"] += 1
    _save_meta(meta)
    return _id


# Seed default admin

def seed_admin():
    if not get_user("admin"):
        from auth import hash_password
        add_user({
            "username": "admin",
            "hashed_password": hash_password("admin123"),
            "role": "admin",
        })

seed_admin()
