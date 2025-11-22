import os
import io
import qrcode

from flask import Flask, url_for, send_file, redirect, render_template, request
from flask_cors import CORS

from libs.config_utils import config_manager, secret_manager
from libs.wrapper import auth_gate
from instance.instance import Config
from instance import db

from routes.auth import auth_bp
from routes.dashboard import dash_bp
from routes.products import products_bp

ABS_PATH_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_MANAGER = config_manager(os.path.dirname(__file__))
secret_manager = secret_manager(ABS_PATH_DIR)

def create_app():
    app = Flask(__name__)
    CORS(
        app,
        resources={r"/*": {"origins": [
            "http://localhost:5000",
            "http://127.0.0.1:5000",
            "http://localhost:5500",
            "http://127.0.0.1:5500",
        ]}},
        supports_credentials=True,
        allow_headers=["Content-Type"],
        methods=["GET", "POST", "OPTIONS"]
    )
    app.config.from_object(Config)

    db.init_app(app)
    with app.app_context():
        db.create_all()
    return app

app = create_app()
secret_manager.load_secrets()
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY") # Added the Security Key
app.register_blueprint(auth_bp) # registered the authentication blueprint
app.register_blueprint(dash_bp) # registered the dashboard blueprint
app.register_blueprint(products_bp) # registered the products blueprint

@app.route("/")
def index():
    return redirect(url_for("home"))

@app.route("/home")
def home():
    # Read query parameter ?nored=true
    no_redirect = request.args.get("nored", "").lower() in ["1", "true", "yes"]

    # If user explicitly said "no redirect", skip cookie check
    if no_redirect:
        return render_template("home.html")

    # Normal behavior: redirect if cookie exists
    if request.cookies.get("client-id"):
        return redirect(url_for("dash.dashboard"))

    return render_template("home.html")

# Currently not fuly functional only for test
@app.route("/qrcode/<string:data>")
def generate_qr(data):
    qr = qrcode.QRCode(
        version=1,  # controls size (1 = smallest)
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=2
    )

    qr.add_data(data)
    qr.make(fit=True)

    # Generate image
    img = qr.make_image(fill_color="black", back_color="white")

    #img = qrcode.make(data)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return send_file(buf, mimetype="image/png")

@app.route("/register")
def register():
    return render_template("register.html")


if __name__ == "__main__":
    CONFIG = CONFIG_MANAGER.load_config()
    # You can change the host, port and debug in the config/config.json
    app.run(host=CONFIG["host"], port=CONFIG["port"], debug=CONFIG["debug"])