# auth_blueprint.py
import os
import time
import secrets
import hashlib
import hmac
from datetime import datetime, date
from functools import wraps

from flask import Blueprint, request, jsonify, make_response, render_template, redirect, url_for, session
from instance import db
from models.model import User

auth_bp = Blueprint('auth', __name__)

# In-memory challenge store: {challenge_token: {"nonce": "...", "username": "...", "expires": epoch}}
# For production, use DB or redis.
_challenge_store = {}

CHALLENGE_TTL = 60  # seconds


def _cleanup_challenges():
    now = time.time()
    expired = [k for k, v in _challenge_store.items() if v["expires"] < now]
    for k in expired:
        _challenge_store.pop(k, None)


def _hmac_hex(key_bytes: bytes, message_bytes: bytes) -> str:
    return hmac.new(key_bytes, message_bytes, hashlib.sha256).hexdigest()

@auth_bp.route("/auth") # /auth?red=/{any_route}
def auth():
    target = request.args.get("red", "/")
    if not target.startswith("/") or not target:
        return render_template("error.html", message="Path not Found!"), 400
    user_token = request.cookies.get("client-id")
    if not user_token: # Means User not logged in
        return redirect(url_for("login"))
    if not User.query.filter_by(user_token=user_token).first(): # User is logged in but not a valid user
        return redirect("/logout?user_invalid=True")
    return redirect(target)

@auth_bp.route("/auth/register", methods=["POST"])
def auth_register():
    """
    Expected JSON from frontend:
    {
      "username": "...",
      "email": "...",
      "dob": "YYYY-MM-DD",
      "verifier": "<hex pbkdf2 output>",
      "salt": "<hex salt used for pbkdf2>"
    }
    """
    try:
        data = request.get_json()
        username = data["username"]
        email = data["email"]
        dob = data["dob"]
        verifier_hex = data["verifier"]
        salt_hex = data["salt"]

        # Basic validation + age check
        dob_user = datetime.strptime(dob, "%Y-%m-%d").date()
        today = date.today()
        eighteen_years_ago = date(today.year - 18, today.month, today.day)
        if dob_user > eighteen_years_ago:
            return jsonify({"message": "You must be at least 18 years old to register"}), 400

        # Check username/email
        if User.query.filter_by(username=username).first():
            return jsonify({"message": "Username already taken"}), 409

        # Optional: check if email already used (you may want to store email plain or hashed separately)
        if User.query.filter_by(email=email).first():
            return jsonify({"message": "Email already registered"}), 409

        # Store verifier & salt (both hex strings) in DB
        new_user = User(
            username=username,
            email=email,
            dob=dob_user,
            password_verifier=verifier_hex,
            salt=salt_hex
        )
        db.session.add(new_user)
        db.session.commit()

        # Fetch to get token (assuming user_token created on model)
        user = User.query.filter_by(username=username).first()
        resp = make_response(jsonify({"message": "User Registered Successfully!"}))
        resp.set_cookie("client-id", user.user_token, httponly=True, max_age=3600 * 24 * 3, path="/")
        return resp, 200

    except Exception as e:
        return jsonify({"message": f"An error occurred: {e}"}), 400


@auth_bp.route("/auth/challenge", methods=["GET"])
def auth_challenge():
    """
    Client requests a login challenge:
    GET /auth/challenge?username=foo

    Server returns: {challenge_token, nonce, salt}
    nonce: random hex string
    salt: user's stored salt (hex) -- needed so client can derive verifier locally
    """
    username = request.args.get("username")
    if not username:
        return jsonify({"message": "username required"}), 400

    user = User.query.filter_by(username=username).first()
    if not user:
        # For privacy, you might return same response but indicate challenge not created.
        return jsonify({"message": "No such user"}), 404

    # Create nonce and challenge token
    nonce = secrets.token_hex(16)  # 32 hex chars
    challenge_token = secrets.token_urlsafe(24)
    expires = time.time() + CHALLENGE_TTL

    _cleanup_challenges()
    _challenge_store[challenge_token] = {
        "nonce": nonce,
        "username": username,
        "expires": expires
    }

    # return nonce + user's salt so client derives verifier
    return jsonify({
        "challenge_token": challenge_token,
        "nonce": nonce,
        "salt": user.salt
    }), 200


@auth_bp.route("/auth/login", methods=["POST"])
def auth_login():
    """
    Client POST body:
    {
      "username": "...",
      "challenge_token": "...",
      "hmac": "<hex string of HMAC(verifier, nonce)>"
    }

    Server will:
    - lookup challenge token
    - check expiry
    - fetch stored verifier for user
    - compute expected_hmac = HMAC(stored_verifier_bytes, nonce_bytes)
    - compare constant-time
    - if ok -> issue cookie/session
    """
    try:
        data = request.get_json()
        username = data.get("username")
        challenge_token = data.get("challenge_token")
        client_hmac = data.get("hmac")

        if not all([username, challenge_token, client_hmac]):
            return jsonify({"message": "username, challenge_token and hmac required"}), 400

        _cleanup_challenges()
        challenge = _challenge_store.get(challenge_token)
        if not challenge:
            return jsonify({"message": "Invalid or expired challenge token"}), 401

        if challenge["username"] != username:
            return jsonify({"message": "Challenge token does not match username"}), 401

        nonce_hex = challenge["nonce"]
        # optional: delete challenge to prevent replay
        _challenge_store.pop(challenge_token, None)

        user = User.query.filter_by(username=username).first()
        if not user:
            return jsonify({"message": "Invalid Username"}), 404

        # stored verifier is hex string; convert to bytes
        verifier_bytes = bytes.fromhex(user.password_verifier)
        nonce_bytes = bytes.fromhex(nonce_hex)

        expected_hmac = _hmac_hex(verifier_bytes, nonce_bytes)

        # constant-time compare
        if not hmac.compare_digest(expected_hmac, client_hmac):
            return jsonify({"message": "Invalid credentials"}), 401

        # Success — set cookie / session
        resp = make_response(jsonify({"message": "Successfully Logged In"}))
        resp.set_cookie("client-id", user.user_token, httponly=True, max_age=3600 * 24 * 3, path="/")
        return resp, 200

    except Exception as e:
        return jsonify({"message": f"An error occurred: {e}"}), 400


@auth_bp.route("/login")
def login():
    if request.cookies.get("client-id"):
        print(request.cookies.get("client-id"))
        return redirect(url_for("dash.dashboard"))
    return render_template("login.html")


@auth_bp.route("/register")
def register():
    if request.cookies.get("client-id"):
        return redirect(url_for("dash.dashboard"))
    return render_template("register.html")

@auth_bp.route("/logout") # /logout?user_invalid=[True/False]
def logout():
    session.clear()
    
    if request.args.get("user_invalid") == "True":
        response = make_response(redirect(url_for("auth.login")))
    else:
        response = make_response(redirect(url_for("home", status="True")))
    
    response.set_cookie("client-id", "", expires=0, path="/")
    return response