from datetime import date, datetime, timedelta

from app import db
from app.models import Appointment, Patient


def _patient(doctor):
    p = Patient(doctor_id=doctor.id, full_name="Ben Kid", birth_date=date(2018, 3, 3))
    db.session.add(p)
    db.session.commit()
    return p


def test_create_future_appointment(logged_in, doctor):
    p = _patient(doctor)
    when = (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%dT%H:%M")
    r = logged_in.post("/appointments/add", data={
        "patient_id": p.id, "scheduled_at": when, "reason": "Check-up"})
    assert r.status_code == 302
    a = Appointment.query.one()
    assert a.reason == "Check-up"
    assert a.status == "Scheduled"


def test_cannot_book_appointment_in_past(logged_in, doctor):
    p = _patient(doctor)
    when = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%dT%H:%M")
    logged_in.post("/appointments/add", data={"patient_id": p.id, "scheduled_at": when})
    assert Appointment.query.count() == 0


def test_appointment_requires_patient_and_time(logged_in):
    logged_in.post("/appointments/add", data={"patient_id": "", "scheduled_at": ""})
    assert Appointment.query.count() == 0


def test_appointments_page_loads(logged_in):
    assert logged_in.get("/appointments").status_code == 200
