from datetime import datetime
from extensions import db

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)       # 'admin' / 'staff' / 'trekker'
    status = db.Column(db.String(20), default="active")    # 'active' / 'blacklisted'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # one-to-one: only staff users get a StaffProfile row
    staff_profile = db.relationship("StaffProfile", back_populates="user", uselist=False)
    # one-to-many: a trekker can make many bookings
    bookings = db.relationship("Booking", back_populates="user")

    def __repr__(self):
        return f"<User {self.email} ({self.role})>"


class StaffProfile(db.Model):
    __tablename__ = "staff_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    contact_details = db.Column(db.String(150))
    approved = db.Column(db.Boolean, default=False)   # Admin flips this to True

    user = db.relationship("User", back_populates="staff_profile")
    treks = db.relationship("Trek", back_populates="staff")

    def __repr__(self):
        return f"<StaffProfile of user_id={self.user_id} approved={self.approved}>"


class Trek(db.Model):
    __tablename__ = "treks"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    location = db.Column(db.String(120))
    difficulty = db.Column(db.String(20))          # 'Easy' / 'Moderate' / 'Difficult'
    duration_days = db.Column(db.Integer)
    total_slots = db.Column(db.Integer, nullable=False)
    available_slots = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), default="open")   # 'open' / 'closed' / 'completed'
    start_date = db.Column(db.Date)

    staff_id = db.Column(db.Integer, db.ForeignKey("staff_profiles.id"), nullable=True)
    staff = db.relationship("StaffProfile", back_populates="treks")
    bookings = db.relationship("Booking", back_populates="trek")

    def __repr__(self):
        return f"<Trek {self.name} slots={self.available_slots}/{self.total_slots}>"


class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    trek_id = db.Column(db.Integer, db.ForeignKey("treks.id"), nullable=False)
    booking_status = db.Column(db.String(20), default="booked")   # 'booked' / 'waitlisted' / 'cancelled'
    payment_status = db.Column(db.String(20), default="pending")  # 'pending' / 'paid'
    booking_date = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship("User", back_populates="bookings")
    trek = db.relationship("Trek", back_populates="bookings")

    def __repr__(self):
        return f"<Booking user={self.user_id} trek={self.trek_id} status={self.booking_status}>"