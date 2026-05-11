from fastapi import FastAPI, Depends
from fastapi.security import OAuth2PasswordRequestForm

from auth import get_current_user, hash_password, verify_password, create_access_token
from schemas import UserCreate, Token, ProductCreate, ProductUpdate, OrderCreate, OrderStatusUpdate
from services import AuthService, ProductService, OrderService

app = FastAPI(
    title="E-commerce REST API",
    description="Katalog produktów z zamówieniami - ocena 4",
    version="2.0.0",
)

# Auth

@app.post("/auth/register", status_code=201, tags=["Auth"])
def register(user: UserCreate):
    AuthService.register(user.username, hash_password(user.password))
    return {"message": f"Użytkownik '{user.username}' zarejestrowany pomyślnie"}


@app.post("/auth/login", response_model=Token, tags=["Auth"])
def login(form: OAuth2PasswordRequestForm = Depends()):
    user = AuthService.authenticate(form.username, form.password, verify_password)
    token = create_access_token({"sub": user["username"]})
    return {"access_token": token, "token_type": "bearer"}


# Products

@app.get("/products", tags=["Products"])
def get_products(current_user=Depends(get_current_user)):
    products = ProductService.get_all()
    return {"products": products, "total": len(products)}


@app.get("/products/{product_id}", tags=["Products"])
def get_product(product_id: int, current_user=Depends(get_current_user)):
    return ProductService.get_by_id(product_id)


@app.post("/products", status_code=201, tags=["Products"])
def create_product(data: ProductCreate, current_user=Depends(get_current_user)):
    return ProductService.create(data)


@app.put("/products/{product_id}", tags=["Products"])
def update_product(product_id: int, data: ProductUpdate, current_user=Depends(get_current_user)):
    return ProductService.update(product_id, data)


@app.delete("/products/{product_id}", tags=["Products"])
def delete_product(product_id: int, current_user=Depends(get_current_user)):
    deleted = ProductService.delete(product_id)
    return {"message": "Produkt usunięty", "product": deleted}


# Orders

@app.get("/orders", tags=["Orders"])
def get_orders(current_user=Depends(get_current_user)):
    orders = OrderService.get_all()
    return {"orders": orders, "total": len(orders)}


@app.get("/orders/{order_id}", tags=["Orders"])
def get_order(order_id: int, current_user=Depends(get_current_user)):
    return OrderService.get_by_id(order_id)


@app.post("/orders", status_code=201, tags=["Orders"])
def create_order(data: OrderCreate, current_user=Depends(get_current_user)):
    return OrderService.create(data)


@app.patch("/orders/{order_id}/status", tags=["Orders"])
def update_order_status(order_id: int, body: OrderStatusUpdate, current_user=Depends(get_current_user)):
    updated = OrderService.update_status(order_id, body.status)
    return {"message": f"Status zamówienia {order_id} zmieniony na '{body.status}'", "order": updated}
