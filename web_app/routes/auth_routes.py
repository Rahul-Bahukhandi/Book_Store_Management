from flask import Blueprint, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
from queries.admin_queries import find_admin_by_login, admin_exists, create_admin
from utils.toast import set_toast

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if "admin_id" in session:
        return redirect(url_for("dashboard.dashboard"))
    if request.method == "POST":
        login = request.form.get("login", "").strip()
        password = request.form.get("password", "")
        if not login or not password:
            set_toast("Please enter email/phone and password!", "error")
            return redirect(url_for("auth.admin_login"))
        try:
            admin = find_admin_by_login(login)
            if admin and check_password_hash(admin[4], password):
                session["admin_id"], session["admin_name"] = admin[0], admin[1]
                set_toast("Login successful!")
                return redirect(url_for("dashboard.dashboard"))
            set_toast("Invalid email/phone or password!", "error")
        except Exception:
            set_toast("Unable to login right now. Please try again.", "error")
    return render_template("admin_auth.html")

@auth_bp.route("/admin/signup", methods=["POST"])
def admin_signup():
    username = request.form.get("username", "").strip()
    email = request.form.get("email", "").strip().lower()
    phone = request.form.get("phone", "").strip()
    password = request.form.get("password", "")
    confirm = request.form.get("confirm_password", "")
    if not all([username,email,phone,password,confirm]):
        set_toast("All fields are required!", "error")
    elif not phone.isdigit() or len(phone) != 10:
        set_toast("Phone number must be exactly 10 digits!", "error")
    elif len(password) < 8:
        set_toast("Password must contain at least 8 characters!", "error")
    elif password != confirm:
        set_toast("Passwords do not match!", "error")
    else:
        try:
            if admin_exists(email,phone):
                set_toast("Email or phone number already registered!", "error")
            else:
                create_admin(username,email,phone,generate_password_hash(password))
                set_toast("Account created successfully! Please login.")
        except Exception:
            set_toast("Unable to create account. Please try again.", "error")
    return redirect(url_for("auth.admin_login"))

@auth_bp.route("/admin/logout")
def admin_logout():
    session.clear()
    set_toast("You have been logged out successfully!")
    return redirect(url_for("auth.admin_login"))
