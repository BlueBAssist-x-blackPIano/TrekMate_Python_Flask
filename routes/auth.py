from flask import Blueprint, render_template, request, redirect, url_for, session, flash

from extensions import db
from models import User, StaffProfile

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    """Registration is open to Trek Staff and Users only.
    Admin can never register — it is pre-created by seed.py."""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        role = request.form.get("role", "user")
        contact_details = request.form.get("contact_details", "").strip()

        if role not in ("user", "staff"):
            flash("Invalid role selected.", "danger")
            return redirect(url_for("auth.register"))

        if not name or not email or not password:
            flash("Name, email and password are required.", "danger")
            return redirect(url_for("auth.register"))

        if User.query.filter_by(email=email).first():
            flash("An account with this email already exists.", "danger")
            return redirect(url_for("auth.register"))

        user = User(name=name, email=email, role=role, status="active")
        user.set_password(password)
        db.session.add(user)
        db.session.flush()  # assigns user.id without committing yet

        if role == "staff":
            profile = StaffProfile(user_id=user.id, contact_details=contact_details, approved=False)
            db.session.add(profile)

        db.session.commit()

        if role == "staff":
            flash("Registered! Your account needs Admin approval before you can log in.", "info")
        else:
            flash("Registration successful. Please log in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if not user or not user.check_password(password):
            flash("Invalid email or password.", "danger")
            return redirect(url_for("auth.login"))

        if user.status == "blacklisted":
            flash("Your account has been deactivated. Contact the Admin.", "danger")
            return redirect(url_for("auth.login"))

        if user.role == "staff" and not (user.staff_profile and user.staff_profile.approved):
            flash("Your staff account is awaiting Admin approval.", "warning")
            return redirect(url_for("auth.login"))

        # session-based login (no Flask-Login needed for the core requirement)
        session.clear()
        session["user_id"] = user.id
        session["role"] = user.role
        session["name"] = user.name

        if user.role == "admin":
            return redirect(url_for("admin.dashboard"))
        if user.role == "staff":
            return redirect(url_for("staff.dashboard"))
        return redirect(url_for("user.dashboard"))

    return render_template("auth/login.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))