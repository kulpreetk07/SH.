from functools import wraps
from flask import request, redirect, url_for
from models.model import User    # import your User model

def auth_gate():
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            user_token = request.cookies.get("client-id")

            # 1. Not logged in → send to login
            if not user_token:
                return redirect(url_for("auth.login", next=request.path))

            # 2. Logged in but invalid → send to logout
            user = User.query.filter_by(user_token=user_token).first()
            if not user:
                return redirect("/logout?user_invalid=True")

            # 3. Valid user → allow route to continue
            return func(*args, **kwargs)

        return wrapper
    return decorator
