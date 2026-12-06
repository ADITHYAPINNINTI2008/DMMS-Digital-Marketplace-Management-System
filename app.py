"""DMMS REST API (Flask) - code snippets for the core flow:
register/login (JWT + role-based access) -> catalog -> order -> payment -> delivery -> review.

Run:  pip install -r requirements.txt && python app.py
"""
from functools import wraps
from decimal import Decimal

from flask import Flask, jsonify, request
from flask_jwt_extended import (JWTManager, create_access_token,
                                get_jwt, jwt_required, get_jwt_identity)
from werkzeug.security import check_password_hash, generate_password_hash

from models import (db, User, Seller, Product, Order, OrderItem, Payment,
                    Delivery, Review)

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///dmms.db"  # MySQL/PostgreSQL in production
app.config["JWT_SECRET_KEY"] = "change-me-in-production"
db.init_app(app)
jwt = JWTManager(app)


def roles_required(*roles):
    """Role-based access control: only listed roles may call the endpoint."""
    def wrapper(fn):
        @wraps(fn)
        @jwt_required()
        def inner(*args, **kwargs):
            if get_jwt().get("role") not in roles:
                return jsonify(error="Access denied"), 403      # TC12
            return fn(*args, **kwargs)
        return inner
    return wrapper


# ---------- Authentication ----------
@app.post("/api/auth/register")
def register():
    d = request.get_json()
    if User.query.filter_by(email=d["email"]).first():
        return jsonify(error="Email already registered"), 409
    user = User(name=d["name"], email=d["email"], phone=d.get("phone"),
                password_hash=generate_password_hash(d["password"]),
                role=d.get("role", "buyer"))
    db.session.add(user)
    db.session.commit()
    return jsonify(user_id=user.user_id), 201


@app.post("/api/auth/login")
def login():
    d = request.get_json()
    user = User.query.filter_by(email=d["email"]).first()
    if not user or not check_password_hash(user.password_hash, d["password"]):
        return jsonify(error="Invalid email or password"), 401   # TC02
    token = create_access_token(identity=str(user.user_id),
                                additional_claims={"role": user.role})
    return jsonify(access_token=token, role=user.role)          # TC01


# ---------- Product catalog ----------
@app.get("/api/products")
def search_products():
    q = request.args.get("q", "")
    items = Product.query.filter(Product.name.ilike(f"%{q}%"),
                                 Product.status == "active").all()   # TC04
    return jsonify([{"id": p.product_id, "name": p.name,
                     "price": float(p.price), "stock": p.stock_quantity}
                    for p in items])


@app.post("/api/products")
@roles_required("seller")
def add_product():
    d = request.get_json()
    seller = Seller.query.filter_by(user_id=int(get_jwt_identity())).first()
    if not seller or seller.approval_status != "approved":
        return jsonify(error="Seller not approved"), 403
    p = Product(seller_id=seller.seller_id, category_id=d.get("category_id"),
                name=d["name"], description=d.get("description"),
                price=d["price"], stock_quantity=d["stock"])
    db.session.add(p)
    db.session.commit()
    return jsonify(product_id=p.product_id), 201               # TC03


@app.put("/api/sellers/<int:seller_id>/approve")
@roles_required("admin")
def approve_seller(seller_id):
    s = Seller.query.get_or_404(seller_id)
    s.approval_status = "approved"
    db.session.commit()
    return jsonify(status="approved")


# ---------- Orders ----------
@app.post("/api/orders")
@roles_required("buyer")
def place_order():
    d = request.get_json()           # {"address": "...", "items": [{"product_id":1,"quantity":2}]}
    order = Order(buyer_id=int(get_jwt_identity()), delivery_address=d["address"])
    total = Decimal("0")
    for it in d["items"]:
        p = Product.query.get_or_404(it["product_id"])
        if it["quantity"] > p.stock_quantity:                  # TC08
            db.session.rollback()
            return jsonify(error=f"Insufficient stock for {p.name}"), 400
        order.items.append(OrderItem(product_id=p.product_id,
                                     quantity=it["quantity"], unit_price=p.price))
        total += p.price * it["quantity"]
    order.total_amount = total
    db.session.add(order)
    db.session.commit()
    return jsonify(order_id=order.order_id, total=float(total)), 201   # TC06


@app.post("/api/orders/<int:order_id>/cancel")
@roles_required("buyer")
def cancel_order(order_id):
    o = Order.query.get_or_404(order_id)
    if o.buyer_id != int(get_jwt_identity()):
        return jsonify(error="Access denied"), 403
    o.order_status = "cancelled"
    pay = Payment.query.filter_by(order_id=order_id).first()
    if pay and pay.payment_status == "success":
        pay.payment_status = "refund_initiated"
    db.session.commit()
    return jsonify(status="cancelled")                          # TC10


# ---------- Payment (gates the order: seller only sees PAID orders) ----------
@app.post("/api/orders/<int:order_id>/pay")
@roles_required("buyer")
def pay_order(order_id):
    d = request.get_json()           # {"method": "online", "transaction_id": "TXN123"}
    o = Order.query.get_or_404(order_id)
    # In production: verify transaction_id with Razorpay/Stripe before marking success.
    ok = bool(d.get("transaction_id")) or d.get("method") == "cod"
    pay = Payment(order_id=order_id, payment_method=d["method"],
                  amount=o.total_amount, transaction_id=d.get("transaction_id"),
                  payment_status="success" if ok else "failed")
    db.session.add(pay)
    if ok:
        o.order_status = "paid"
        for it in o.items:                                      # reduce stock
            Product.query.get(it.product_id).stock_quantity -= it.quantity
    db.session.commit()
    return jsonify(payment_status=pay.payment_status), (200 if ok else 402)   # TC07


@app.get("/api/seller/orders")
@roles_required("seller")
def seller_orders():
    seller = Seller.query.filter_by(user_id=int(get_jwt_identity())).first()
    rows = (db.session.query(Order).join(OrderItem).join(Product)
            .filter(Product.seller_id == seller.seller_id,
                    Order.order_status.in_(["paid", "confirmed", "shipped", "delivered"]))
            .distinct().all())
    return jsonify([{"order_id": o.order_id, "status": o.order_status} for o in rows])


@app.put("/api/orders/<int:order_id>/confirm")
@roles_required("seller")
def confirm_order(order_id):
    o = Order.query.get_or_404(order_id)
    if o.order_status != "paid":
        return jsonify(error="Order not paid yet"), 400
    o.order_status = "confirmed"
    db.session.commit()
    return jsonify(status="confirmed")


# ---------- Delivery ----------
@app.put("/api/deliveries/<int:order_id>/status")
@roles_required("delivery")
def update_shipment(order_id):
    d = request.get_json()           # {"status": "shipped" | "delivered"}
    dl = Delivery.query.filter_by(order_id=order_id).first_or_404()
    dl.shipping_status = d["status"]
    Order.query.get(order_id).order_status = d["status"]
    db.session.commit()
    return jsonify(status=dl.shipping_status)                   # TC09


# ---------- Reviews ----------
@app.post("/api/products/<int:product_id>/reviews")
@roles_required("buyer")
def add_review(product_id):
    d = request.get_json()
    r = Review(product_id=product_id, buyer_id=int(get_jwt_identity()),
               rating=d["rating"], comment=d.get("comment"))
    db.session.add(r)
    db.session.commit()
    return jsonify(review_id=r.review_id), 201                  # TC11


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
