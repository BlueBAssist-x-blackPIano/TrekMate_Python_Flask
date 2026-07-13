"""
Run this once to set up the database:  python seed.py

Creates every table from models.py via db.create_all() and inserts the
single pre-existing Admin account. This is the ONLY place the Admin is
created — there is no admin registration route, per the project spec.
"""
from app import create_app
from extensions import db
from models import User

app = create_app()

with app.app_context():
    db.create_all()

    admin = User.query.filter_by(role="admin").first()
    if admin is None:
        admin = User(
            name="Administrator",
            email="admin@trekapp.com",
            role="admin",
            status="active",
        )
        admin.set_password("Admin@123")
        db.session.add(admin)
        db.session.commit()
        print("Database created. Admin account: admin@trekapp.com / Admin@123")
    else:
        print("Database already set up. Admin account already exists.")