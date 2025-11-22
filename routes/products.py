import os
from uuid import uuid4
from datetime import datetime
from flask import Blueprint, request, jsonify, make_response

from werkzeug.utils import secure_filename
from instance import db
from models.model import User, Products

# ============================
#  BLUEPRINT INIT
# ============================

products_bp = Blueprint("products", __name__)

UPLOAD_FOLDER = "static/uploads/products"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}


# ============================
#  UTILITY HELPERS
# ============================

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def require_user():
    """Return User object based on the client-id cookie."""
    token = request.cookies.get("client-id")
    if not token:
        return None
    result = User.query.filter_by(user_token=token).first()
    return result


def product_images(pid):
    """Return image URLs belonging to a product."""
    prefix = f"{pid}_"
    imgs = []

    for f in os.listdir(UPLOAD_FOLDER):
        if f.startswith(prefix):
            imgs.append(f"/{UPLOAD_FOLDER}/{f}")

    return imgs


# ============================
#  ROUTE: SELL PRODUCT
# ============================

@products_bp.route("/sell", methods=["POST"])
def sell_item():
    user = require_user()
    if not user:
        return jsonify({"ok": False, "error": "Unauthorized"}), 401

    # Extract form data
    title = request.form.get("pname")
    condition = request.form.get("condition")
    print(condition)
    price = request.form.get("price")
    description = request.form.get("description")
    location = request.form.get("location")
    for i in [title, condition, price, location]:
        print(i)

    # Validate
    if not all([title, condition, price, location]):
        return jsonify({"ok": False, "error": "Missing required fields"}), 400

    # Create product entry
    new_pid = str(uuid4())
    product = Products(
        pid=new_pid,
        user_token=user.user_token,
        pname=title,
        price=int(price),
        quantity=1,
        location=location,
        condition=1,  # you can remap conditions if needed
        description=description
    )
    db.session.add(product)
    db.session.commit()

    # Save images
    image_paths = []
    for img in request.files.getlist("images"):
        if img and allowed_file(img.filename):
            filename = secure_filename(f"{new_pid}_{uuid4()}.png")
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            img.save(filepath)
            image_paths.append(f"/{UPLOAD_FOLDER}/{filename}")

    return jsonify({
        "ok": True,
        "product_id": new_pid,
        "images": image_paths,
        "nano_tag": {"qr_code": "PLACEHOLDER_QR"}
    }), 200


# ============================
#  ROUTE: PRODUCT FEED
# ============================

@products_bp.route("/products/feed", methods=["GET"])
def products_feed():
    category = request.args.get("category")

    query = Products.query
    if category:
        query = query.filter(Products.pname.ilike(f"%{category}%"))

    products = query.order_by(Products.listed_on.desc()).all()

    resp = []
    for p in products:
        resp.append({
            "product_id": p.pid,
            "title": p.pname,
            "price": p.price,
            "category": category or "General",
            "location": p.location,
            "condition": p.condition,
            "images": product_images(p.pid),
        })

    return jsonify({"products": resp}), 200


# ============================
#  ROUTE: PRODUCT DETAILS
# ============================

@products_bp.route("/products/<pid>", methods=["GET"])
def product_details(pid):
    conditions = {
        1: "New",
        2: "Like New",
        3: "Used",
        4: "Refurbished",
        5: "For Parts"
    }
    p = Products.query.filter_by(pid=pid).first()
    if not p:
        return jsonify({"message": "Product not found"}), 404

    return jsonify({
        "product": {
            "product_id": p.pid,
            "title": p.pname,
            "price": p.price,
            "category": "General",
            "location": p.location,
            "condition": conditions[p.condition],
            "description": p.description,
            "images": product_images(p.pid),
        },
        "blockchain_verified": False
    }), 200

# ============================
#  ROUTE: ACTIVATE PRODUCT
# ============================

@products_bp.route("/products/activate/<pid>", methods=["POST"])
def activate_product(pid):
    user = require_user()
    if not user:
        return jsonify({"message": "Unauthorized"}), 401

    product = Products.query.filter_by(pid=pid, user_token=user.user_token).first()
    if not product:
        return jsonify({"message": "Invalid Product"}), 404
    # ACTIVATE PRODUCT
    product.is_active = 1
    db.session.commit()
    return jsonify({"message": "Product Activated"}), 200