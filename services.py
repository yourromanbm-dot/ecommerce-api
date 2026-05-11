from datetime import datetime
from fastapi import HTTPException
import database as db
from schemas import ProductCreate, ProductUpdate, OrderCreate


class AuthService:
    @staticmethod
    def register(username: str, hashed_password: str) -> dict:
        if db.get_user(username):
            raise HTTPException(status_code=400, detail="Użytkownik o tej nazwie już istnieje")
        user = {"username": username, "hashed_password": hashed_password, "role": "user"}
        db.add_user(user)
        return user

    @staticmethod
    def authenticate(username: str, password: str, verify_fn) -> dict:
        user = db.get_user(username)
        if not user or not verify_fn(password, user["hashed_password"]):
            raise HTTPException(status_code=401, detail="Nieprawidłowa nazwa użytkownika lub hasło")
        return user


class ProductService:
    @staticmethod
    def get_all() -> list:
        return list(db.get_products().values())

    @staticmethod
    def get_by_id(product_id: int) -> dict:
        product = db.get_product(product_id)
        if not product:
            raise HTTPException(status_code=404, detail=f"Produkt o ID {product_id} nie istnieje")
        return product

    @staticmethod
    def create(data: ProductCreate) -> dict:
        pid = db.next_product_id()
        product = {"id": pid, **data.dict()}
        db.save_product(product)
        return product

    @staticmethod
    def update(product_id: int, data: ProductUpdate) -> dict:
        product = ProductService.get_by_id(product_id)
        updates = {k: v for k, v in data.dict().items() if v is not None}
        product.update(updates)
        db.save_product(product)
        return product

    @staticmethod
    def delete(product_id: int) -> dict:
        product = ProductService.get_by_id(product_id)
        active = [
            o for o in db.get_orders().values()
            if o["product_id"] == product_id and o["status"] in ("pending", "confirmed")
        ]
        if active:
            ids = [o["id"] for o in active]
            raise HTTPException(
                status_code=400,
                detail=f"Nie można usunąć produktu z aktywnymi zamówieniami (ID: {ids})",
            )
        db.remove_product(product_id)
        return product


class OrderService:
    @staticmethod
    def get_all() -> list:
        return list(db.get_orders().values())

    @staticmethod
    def get_by_id(order_id: int) -> dict:
        order = db.get_order(order_id)
        if not order:
            raise HTTPException(status_code=404, detail=f"Zamówienie o ID {order_id} nie istnieje")
        return order

    @staticmethod
    def create(data: OrderCreate) -> dict:
        product = ProductService.get_by_id(data.product_id)
        if product["stock"] < data.quantity:
            raise HTTPException(
                status_code=400,
                detail=f"Niewystarczający stan magazynowy. Dostępne: {product['stock']}, zamówione: {data.quantity}",
            )
        # Decrease stock and persist
        product["stock"] -= data.quantity
        db.save_product(product)

        oid = db.next_order_id()
        order = {
            "id": oid,
            "product_id": data.product_id,
            "product_name": product["name"],
            "quantity": data.quantity,
            "unit_price": product["price"],
            "total_price": round(product["price"] * data.quantity, 2),
            "customer": data.customer,
            "status": "pending",
            "created_at": datetime.now().isoformat(),
        }
        db.save_order(order)
        return order

    @staticmethod
    def update_status(order_id: int, new_status: str) -> dict:
        order = OrderService.get_by_id(order_id)
        if order["status"] == "delivered" and new_status != "delivered":
            raise HTTPException(status_code=400, detail="Nie można zmienić statusu dostarczonego zamówienia")
        order["status"] = new_status
        db.save_order(order)
        return order
