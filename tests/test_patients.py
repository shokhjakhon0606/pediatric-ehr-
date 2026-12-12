from datetime import date

from app import db
from app.models import Doctor, Patient


def _add_patient(client, name="Anna Kid"):
    return client.post("/patients/add", data={
        "full_name": name, "birth_date": "2019-05-01", "gender": "Female",
        "allergies": "Penicillin", "medical_history": "Asthma"})


def test_add_patient(logged_in, doctor):
    r = _add_patient(logged_in)
    assert r.status_code == 302
    p = Patient.query.one()
    assert p.full_name == "Anna Kid"
    assert p.birth_date == date(2019, 5, 1)
    assert p.allergies == "Penicillin"
    assert p.doctor_id == doctor.id


def test_add_patient_requires_name_and_birthdate(logged_in):
    logged_in.post("/patients/add", data={"full_name": "", "birth_date": ""})
    assert Patient.query.count() == 0


def test_patient_list_and_detail(logged_in):
    _add_patient(logged_in)
    p = Patient.query.one()
    assert b"Anna Kid" in logged_in.get("/patients").data
    assert logged_in.get(f"/patients/{p.id}").status_code == 200


def test_doctor_cannot_see_other_doctors_patient(logged_in):
    """Patient data isolation: a doctor must only access their own patients."""
    other = Doctor(username="other", email="other@test.com")
    other.set_password("x")
    db.session.add(other)
    db.session.commit()
    p = Patient(doctor_id=other.id, full_name="Secret Child",
                birth_date=date(2020, 1, 1))
    db.session.add(p)
    db.session.commit()

    assert logged_in.get(f"/patients/{p.id}").status_code == 403
    assert b"Secret Child" not in logged_in.get("/patients").data


def test_delete_patient(logged_in):
    _add_patient(logged_in)
    p = Patient.query.one()
    r = logged_in.post(f"/patients/{p.id}/delete")
    assert r.status_code == 302
    assert Patient.query.count() == 0


def test_edit_patient(logged_in):
    _add_patient(logged_in)
    p = Patient.query.one()
    r = logged_in.post(f"/patients/{p.id}/edit", data={
        "full_name": "Anna Updated", "birth_date": "2019-06-02",
        "gender": "Female", "allergies": "None", "medical_history": ""})
    assert r.status_code == 302
    db.session.refresh(p)
    assert p.full_name == "Anna Updated"
    assert p.birth_date == date(2019, 6, 2)
