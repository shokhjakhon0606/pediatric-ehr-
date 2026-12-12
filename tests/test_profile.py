from app import db


def test_profile_page(logged_in):
    r = logged_in.get("/profile")
    assert r.status_code == 200
    assert b"drtest" in r.data


def test_edit_profile(logged_in, doctor):
    r = logged_in.post("/profile/edit", data={
        "username": "drtest", "email": "dr@test.com",
        "specialty": "Pediatrics", "phone": "+49 123", "bio": "Kids doctor"})
    assert r.status_code == 302
    db.session.refresh(doctor)
    assert doctor.specialty == "Pediatrics"


def test_dashboard_loads(logged_in):
    assert logged_in.get("/dashboard").status_code == 200
