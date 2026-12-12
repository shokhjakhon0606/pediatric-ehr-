import os

from app import create_app, db
from app.models import Doctor

app = create_app()

# Create tables + seed default doctor account
with app.app_context():
    db.create_all()

    default_email = os.getenv("ADMIN_EMAIL", "admin@ehr.com")
    default_username = os.getenv("ADMIN_USERNAME", "admin")
    default_password = os.getenv("ADMIN_PASSWORD")

    existing = Doctor.query.filter_by(email=default_email).first()
    if not existing and default_password:
        d = Doctor(username=default_username, email=default_email)
        d.set_password(default_password)
        db.session.add(d)
        db.session.commit()
        print("Default doctor/admin created:", default_email)

if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "0") == "1")
