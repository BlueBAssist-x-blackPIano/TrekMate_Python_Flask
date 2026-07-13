from app import create_app
from extensions import db
from models import User
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    db.create_all()   # creates trekking.db and all 4 tables, if they don't exist

    existing_admin = User.query.filter_by(role="admin").first()
    if not existing_admin:
        admin = User(
            name="Admin",
            email="admin@trekking.com",
            password_hash=generate_password_hash("admin123"),  # change before submitting
            role="admin",
            status="active",
        )
        db.session.add(admin)
        db.session.commit()
        print("Admin created:", admin.email)
    else:
        print("Admin already exists:", existing_admin.email)