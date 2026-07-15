from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

from extensions import db


class User(db.Model):
    """Every human in the system: Admin, Trek Staff, or User (Trekker).
    The `role` column decides which one — no separate table per role."""
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)          # 'admin' | 'staff' | 'user'
    status = db.Column(db.String(20), nullable=False, default="active")  # 'active' | 'blacklisted'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # one-to-one: only present when role == 'staff'
    staff_profile = db.relationship(
        "StaffProfile", backref="user", uselist=False, cascade="all, delete-orphan"
    )
    # one-to-many: every trek a user has ever booked
    bookings = db.relationship(
        "Booking", backref="user", lazy=True, cascade="all, delete-orphan"
    )

    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)

    def __repr__(self):
        return f"<User {self.id} {self.email} role={self.role}>"


class StaffProfile(db.Model):
    """Extra fields that only Trek Staff need. Kept in its own table
    instead of bloating the users table with staff-only columns."""
    __tablename__ = "staff_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    contact_details = db.Column(db.String(200))
    approved = db.Column(db.Boolean, nullable=False, default=False)  # gate for staff login

    # one-to-many: a staff member can be assigned several treks
    treks = db.relationship("Trek", backref="staff", lazy=True)

    def __repr__(self):
        return f"<StaffProfile {self.id} user_id={self.user_id} approved={self.approved}>"


class Trek(db.Model):
    __tablename__ = "treks"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    location = db.Column(db.String(150), nullable=False)
    difficulty = db.Column(db.String(20), nullable=False)   # Easy | Moderate | Hard
    duration_days = db.Column(db.Integer, nullable=False)
    total_slots = db.Column(db.Integer, nullable=False)
    available_slots = db.Column(db.Integer, nullable=False)
    staff_profile_id = db.Column(db.Integer, db.ForeignKey("staff_profiles.id"), nullable=True)
    status = db.Column(db.String(20), nullable=False, default="Pending")
    # Pending -> Approved -> Open -> Closed/Ongoing -> Completed
    start_date = db.Column(db.Date, nullable=True)
    end_date = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # one-to-many: a trek receives many bookings, capped by available_slots
    bookings = db.relationship(
        "Booking", backref="trek", lazy=True, cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Trek {self.id} {self.name} status={self.status}>"


class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    trek_id = db.Column(db.Integer, db.ForeignKey("treks.id"), nullable=False)
    booking_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), nullable=False, default="Booked")
    # Booked | Waitlisted | Cancelled | Completed | Missed

    # flips to False the moment a waitlisted booking is auto-promoted;
    # the dashboard flashes a one-time notice, then flips it back to True
    promoted_notified = db.Column(db.Boolean, nullable=False, default=True)

    def __repr__(self):
        return f"<Booking {self.id} user={self.user_id} trek={self.trek_id} status={self.status}>"