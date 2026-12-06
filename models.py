"""Database models for the Digital Marketplace Management System (DMMS).
Mirrors the tables in Section 3.3 of the project report.
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "user"
    user_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20))
    password_hash = db.Column(db.String(255), nullable=False)
    # buyer | seller | delivery | support | finance | admin
    role = db.Column(db.String(20), nullable=False, default="buyer")
    status = db.Column(db.String(20), default="active")


class Seller(db.Model):
    __tablename__ = "seller"
    seller_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.user_id"), unique=True)  # 1:1
    store_name = db.Column(db.String(120), nullable=False)
    business_details = db.Column(db.Text)
    approval_status = db.Column(db.String(20), default="pending")


class Category(db.Model):
    __tablename__ = "category"
    category_id = db.Column(db.Integer, primary_key=True)
    category_name = db.Column(db.String(100), nullable=False)
    parent_category_id = db.Column(db.Integer, db.ForeignKey("category.category_id"))


class Product(db.Model):
    __tablename__ = "product"
    product_id = db.Column(db.Integer, primary_key=True)
    seller_id = db.Column(db.Integer, db.ForeignKey("seller.seller_id"))
    category_id = db.Column(db.Integer, db.ForeignKey("category.category_id"))
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    stock_quantity = db.Column(db.Integer, default=0)
    status = db.Column(db.String(20), default="active")


class Order(db.Model):
    __tablename__ = "orders"
    order_id = db.Column(db.Integer, primary_key=True)
    buyer_id = db.Column(db.Integer, db.ForeignKey("user.user_id"))
    order_date = db.Column(db.DateTime, default=datetime.utcnow)
    total_amount = db.Column(db.Numeric(10, 2), default=0)
    # created -> paid -> confirmed -> shipped -> delivered | cancelled
    order_status = db.Column(db.String(20), default="created")
    delivery_address = db.Column(db.Text)
    items = db.relationship("OrderItem", backref="order", lazy=True)


class OrderItem(db.Model):
    __tablename__ = "order_item"
    item_id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.order_id"))
    product_id = db.Column(db.Integer, db.ForeignKey("product.product_id"))
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Numeric(10, 2), nullable=False)


class Payment(db.Model):
    __tablename__ = "payment"
    payment_id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.order_id"), unique=True)  # 1:1
    payment_method = db.Column(db.String(30))  # online | cod
    amount = db.Column(db.Numeric(10, 2))
    transaction_id = db.Column(db.String(80))
    payment_status = db.Column(db.String(20), default="pending")


class Delivery(db.Model):
    __tablename__ = "delivery"
    delivery_id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.order_id"), unique=True)  # 1:1
    partner_id = db.Column(db.Integer, db.ForeignKey("user.user_id"))
    shipping_status = db.Column(db.String(20), default="assigned")
    delivery_date = db.Column(db.DateTime)


class Review(db.Model):
    __tablename__ = "review"
    review_id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey("product.product_id"))
    buyer_id = db.Column(db.Integer, db.ForeignKey("user.user_id"))
    rating = db.Column(db.Integer)
    comment = db.Column(db.Text)
    review_date = db.Column(db.DateTime, default=datetime.utcnow)


class Complaint(db.Model):
    __tablename__ = "complaint"
    complaint_id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.order_id"))
    buyer_id = db.Column(db.Integer, db.ForeignKey("user.user_id"))
    issue = db.Column(db.Text)
    resolution_status = db.Column(db.String(20), default="open")
