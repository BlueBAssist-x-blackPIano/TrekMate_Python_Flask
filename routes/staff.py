from flask import Blueprint, render_template, request, redirect, url_for, flash, session

from extensions import db
from models import User, Trek, Booking
from utils import role_required

staff_bp = Blueprint("staff", __name__, url_prefix="/staff")


def _current_staff_profile():
    user = User.query.get(session["user_id"])
    return user.staff_profile


def _owned_trek_or_none(trek_id):
    """Returns the trek only if it belongs to the logged-in staff member,
    otherwise None — this is what enforces 'only assigned staff can manage their treks'."""
    profile = _current_staff_profile()
    trek = Trek.query.get(trek_id)
    if trek is None or profile is None or trek.staff_profile_id != profile.id:
        return None
    return trek


@staff_bp.route("/dashboard")
@role_required("staff")
def dashboard():
    profile = _current_staff_profile()
    assigned_treks = Trek.query.filter_by(staff_profile_id=profile.id).order_by(Trek.id.desc()).all()
    registered_counts = {
        t.id: Booking.query.filter_by(trek_id=t.id, status="Booked").count()
        for t in assigned_treks
    }
    return render_template("staff/dashboard.html", treks=assigned_treks, registered_counts=registered_counts)


@staff_bp.route("/profile", methods=["GET", "POST"])
@role_required("staff")
def profile():
    user = User.query.get(session["user_id"])
    if request.method == "POST":
        user.name = request.form.get("name", user.name).strip()
        user.staff_profile.contact_details = request.form.get("contact_details", "").strip()
        new_password = request.form.get("password")
        if new_password:
            user.set_password(new_password)
        db.session.commit()
        session["name"] = user.name
        flash("Profile updated.", "success")
        return redirect(url_for("staff.profile"))
    return render_template("staff/profile.html", user=user)


@staff_bp.route("/trek/<int:trek_id>/update", methods=["POST"])
@role_required("staff")
def update_trek(trek_id):
    trek = _owned_trek_or_none(trek_id)
    if trek is None:
        flash("You are not assigned to this trek.", "danger")
        return redirect(url_for("staff.dashboard"))

    new_status = request.form.get("status")
    if new_status in ("Open", "Closed", "Ongoing", "Completed"):
        trek.status = new_status
        if new_status == "Completed":
            # every still-booked trekker on this trek is marked Completed too
            Booking.query.filter_by(trek_id=trek.id, status="Booked").update({"status": "Completed"})
            # anyone still waitlisted never got a seat before the trek ended
            Booking.query.filter_by(trek_id=trek.id, status="Waitlisted").update({"status": "Missed"})

    total_slots = request.form.get("total_slots", type=int)
    if total_slots is not None:
        confirmed = Booking.query.filter_by(trek_id=trek.id, status="Booked").count()
        if total_slots < confirmed:
            flash(f"Total slots cannot be less than {confirmed} confirmed bookings.", "danger")
            return redirect(url_for("staff.dashboard"))
        trek.total_slots = total_slots
        trek.available_slots = total_slots - confirmed

    db.session.commit()
    flash(f'Trek "{trek.name}" updated.', "success")
    return redirect(url_for("staff.dashboard"))


@staff_bp.route("/trek/<int:trek_id>/participants")
@role_required("staff")
def participants(trek_id):
    trek = _owned_trek_or_none(trek_id)
    if trek is None:
        flash("You are not assigned to this trek.", "danger")
        return redirect(url_for("staff.dashboard"))
    trek_bookings = Booking.query.filter_by(trek_id=trek.id).order_by(Booking.booking_date).all()
    return render_template("staff/participants.html", trek=trek, bookings=trek_bookings)