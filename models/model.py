from datetime import datetime
from instance import db

from uuid import uuid4

class User(db.Model):
    __tablename__ = "users"

    # user_token acts as primary key/session identifier
    user_token = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid4()))

    username = db.Column(db.String(80), unique=True, nullable=False)

    # No more plaintext/hashed passwords stored directly
    # Now storing PBKDF2-derived verifier (hex) and salt (hex)
    password_verifier = db.Column(db.String(256), nullable=False)
    salt = db.Column(db.String(64), nullable=False)

    # Email stays unique in plain text (makes lookup easy)
    email = db.Column(db.String(120), unique=True, nullable=False)

    dob = db.Column(db.Date)
    joined_on = db.Column(db.Date, default=lambda: datetime.utcnow().date())

    # Your existing relationship to Products
    products = db.relationship('Products', backref='user', lazy=True)

    def __repr__(self):
        return f"<User {self.username}>"

class Products(db.Model):
    __tablename__ = "products"

    pid = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid4()))
    user_token = db.Column(db.String(36), db.ForeignKey('users.user_token'), nullable=False)
    pname = db.Column(db.String(32), nullable=False)
    listed_on = db.Column(db.Date, default=lambda: datetime.utcnow().date())
    price = db.Column(db.Integer, nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    location = db.Column(db.String(100), nullable=False)
    condition = db.Column(db.Integer, nullable=False)
    description = db.Column(db.String(300), nullable=True)
    is_active = db.Column(db.Boolean, default=False)

    def __repr__(self):
        return f"<Product {self.pname}>"
