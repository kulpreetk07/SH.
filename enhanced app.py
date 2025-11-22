
from flask import Flask, render_template, jsonify, request, redirect, url_for, session
import json, os

app = Flask(__name__)
app.secret_key = 'enhanced-secret-key'

BASE = os.path.dirname(__file__)
PRODUCTS_FILE = os.path.join(BASE, 'static', 'data', 'products.json')

def load_products():
    with open(PRODUCTS_FILE) as f:
        return json.load(f)

@app.route('/enhanced')
def enhanced_index():
    products = load_products()
    return render_template('enhanced_index.html', products=products)

@app.route('/enhanced/product/<int:pid>')
def product_detail(pid):
    products = load_products()
    product = next((p for p in products if p['id']==pid), None)
    if not product:
        return "Product not found", 404
    return render_template('enhanced_product.html', product=product)

@app.route('/enhanced/cart')
def view_cart():
    cart = session.get('cart', {})
    products = load_products()
    items = []
    total = 0
    for pid, qty in cart.items():
        prod = next((p for p in products if p['id']==int(pid)), None)
        if prod:
            prod_copy = prod.copy()
            prod_copy['qty'] = qty
            prod_copy['subtotal'] = prod_copy['price'] * qty
            total += prod_copy['subtotal']
            items.append(prod_copy)
    return render_template('enhanced_cart.html', items=items, total=total)

@app.route('/enhanced/add_to_cart', methods=['POST'])
def add_to_cart():
    pid = request.form.get('product_id')
    qty = int(request.form.get('qty', 1))
    cart = session.get('cart', {})
    cart[pid] = cart.get(pid, 0) + qty
    session['cart'] = cart
    return redirect(url_for('view_cart'))

@app.route('/enhanced/checkout', methods=['GET','POST'])
def checkout():
    if request.method == 'GET':
        return render_template('enhanced_checkout.html')
    # Mock checkout: create order summary and "transfer ownership" (simulated)
    cart = session.get('cart', {})
    session['last_order'] = cart
    session['cart'] = {}
    return render_template('enhanced_order_success.html', order=cart)

@app.route('/enhanced/verify/<ntag>')
def verify_ntag(ntag):
    # Mock verification: check if any product has this nano_tag
    products = load_products()
    found = next((p for p in products if p.get('nano_tag')==ntag), None)
    return render_template('enhanced_verify.html', ntag=ntag, product=found)

if __name__ == '__main__':
    app.run(debug=True)
