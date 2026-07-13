from flask import Blueprint, render_template, request, redirect, url_for, flash, session

from extensions import db
from models import User, Trek, Booking
from utils import role_required

user_bp = Blueprint("user", __name__, url_prefix="/user")


def _notify_promotions(user_id):
    """Milestone 6 / unique feature: tell the user, on their next visit,
    if they were auto-promoted off a waitlist while they were away."""
    promoted = Booking.query.filter_by(user_id=user_id, status="Booked", promoted_notified=False).all()
    for b in promoted:
        flash(f'Good news! A slot opened up on "{b.trek.name}" and you were moved '
              f'from the waitlist to Booked.', "success")
        b.promoted_notified = True
    if promoted:
        db.session.commit()


@user_bp.route("/dashboard")
@role_required("user")
def dashboard():
    user_id = session["user_id"]
    _notify_promotions(user_id)

    booked = (Booking.query.filter_by(user_id=user_id, status="Booked")
              .join(Trek).order_by(Trek.start_date).all())
    waitlisted = Booking.query.filter_by(user_id=user_id, status="Waitlisted").all()
    open_trek_count = Trek.query.filter_by(status="Open").count()

    return render_template("user/dashboard.html", booked=booked, waitlisted=waitlisted,
                            open_trek_count=open_trek_count)


@user_bp.route("/treks")
@role_required("user")
def browse_treks():
    q = request.args.get("q", "").strip()
    difficulty = request.args.get("difficulty", "").strip()
    location = request.args.get("location", "").strip()

    query = Trek.query.filter_by(status="Open")
    if q:
        query = query.filter(Trek.name.ilike(f"%{q}%"))
    if difficulty:
        query = query.filter_by(difficulty=difficulty)
    if location:
        query = query.filter(Trek.location.ilike(f"%{location}%"))
    treks = query.order_by(Trek.start_date).all()

    user_id = session["user_id"]
    active_statuses = ("Booked", "Waitlisted")
    my_bookings = {
        b.trek_id: b.status
        for b in Booking.query.filter_by(user_id=user_id).filter(Booking.status.in_(active_statuses)).all()
    }

    return render_template("user/treks.html", treks=treks, my_bookings=my_bookings,
                            q=q, difficulty=difficulty, location=location)


@user_bp.route("/trek/<int:trek_id>/book", methods=["POST"])
@role_required("user")
def book_trek(trek_id):
    user_id = session["user_id"]
    trek = Trek.query.get_or_404(trek_id)

    # Core rule: booking only allowed while the trek is Open
    if trek.status != "Open":
        flash("This trek is not open for booking.", "danger")
        return redirect(url_for("user.browse_treks"))

    # Core rule: no duplicate active bookings for the same trek
    existing = (Booking.query.filter_by(user_id=user_id, trek_id=trek_id)
                .filter(Booking.status.in_(("Booked", "Waitlisted"))).first())
    if existing:
        flash("You already have an active booking (or waitlist spot) for this trek.", "warning")
        return redirect(url_for("user.browse_treks"))

    # Core rule: never exceed available_slots -> otherwise, join waitlist
    if trek.available_slots > 0:
        booking = Booking(user_id=user_id, trek_id=trek_id, status="Booked")
        trek.available_slots -= 1
        db.session.add(booking)
        db.session.commit()
        flash(f'Trek "{trek.name}" booked successfully!', "success")
    else:
        booking = Booking(user_id=user_id, trek_id=trek_id, status="Waitlisted")
        db.session.add(booking)
        db.session.commit()
        flash(f'"{trek.name}" is fully booked. You have been added to the waitlist '
              f"and will be auto-promoted if a spot opens up.", "info")

    return redirect(url_for("user.browse_treks"))

@user_bp.route("/booking/<int:booking_id>/cancel", methods=["POST"])
@role_required("user")
def cancel_booking(booking_id):
    user_id = session["user_id"]
    booking = Booking.query.get_or_404(booking_id)

    if booking.user_id != user_id:
        flash("You cannot modify this booking.", "danger")
        return redirect(url_for("user.my_bookings"))

    if booking.status not in ("Booked", "Waitlisted"):
        flash("This booking can no longer be cancelled.", "warning")
        return redirect(url_for("user.my_bookings"))

    was_confirmed = booking.status == "Booked"
    booking.status = "Cancelled"
    trek = booking.trek

    if was_confirmed:
        trek.available_slots += 1
        # unique feature: auto-promote the earliest waitlisted booking into the freed seat
        next_in_line = (Booking.query.filter_by(trek_id=trek.id, status="Waitlisted")
                         .order_by(Booking.booking_date).first())
        if next_in_line:
            next_in_line.status = "Booked"
            next_in_line.promoted_notified = False   # they'll be told on their next dashboard visit
            trek.available_slots -= 1

    db.session.commit()
    flash("Booking cancelled.", "info")
    return redirect(url_for("user.my_bookings"))


@user_bp.route("/bookings")
@role_required("user")
def my_bookings():
    """Complete trekking history for this user, newest first.
    Optional status filter lets the user isolate e.g. only Completed treks."""
    user_id = session["user_id"]
    _notify_promotions(user_id)

    status_filter = request.args.get("status", "").strip()
    query = Booking.query.filter_by(user_id=user_id)
    if status_filter:
        query = query.filter_by(status=status_filter)
    bookings = query.order_by(Booking.booking_date.desc()).all()

    return render_template("user/bookings.html", bookings=bookings, status_filter=status_filter)

@user_bp.route("/profile", methods=["GET", "POST"])
@role_required("user")
def profile():
    user = User.query.get(session["user_id"])
    if request.method == "POST":
        user.name = request.form.get("name", user.name).strip()
        new_password = request.form.get("password")
        if new_password:
            user.set_password(new_password)
        db.session.commit()
        session["name"] = user.name
        flash("Profile updated.", "success")
        return redirect(url_for("user.profile"))
    return render_template("user/profile.html", user=user)