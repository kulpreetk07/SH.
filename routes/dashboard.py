from flask import render_template, request, url_for, redirect, Blueprint

from libs.wrapper import auth_gate

dash_bp = Blueprint('dash', __name__)

@dash_bp.route("/dashboard")
@auth_gate()
def dashboard():
    if request.cookies.get("client-id"):
        return render_template("dashboard.html")
    return redirect(url_for("auth.login"))