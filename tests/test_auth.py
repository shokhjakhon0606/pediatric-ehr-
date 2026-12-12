from app.models import Doctor


def test_health_endpoint(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json()["status"] == "ok"


def test_home_redirects_to_login(client):
    r = client.get("/")
    assert r.status_code == 302
    assert "/login" in r.headers["Location"]


def test_register_creates_doctor_with_hashed_password(client, app):
    r = client.post("/register", data={
        "username": "newdoc", "email": "New@Doc.com", "password": "pw12345"})
    assert r.status_code == 302
    d = Doctor.query.filter_by(username="newdoc").first()
    assert d is not None
    assert d.email == "new@doc.com"
    assert d.password_hash != "pw12345"
    assert d.check_password("pw12345")


def test_register_rejects_duplicate_email(client, doctor):
    client.post("/register", data={
        "username": "other", "email": "dr@test.com", "password": "x"})
    assert Doctor.query.count() == 1


def test_login_success(client, doctor):
    r = client.post("/login", data={"email": "dr@test.com", "password": "secret123"})
    assert r.status_code == 302
    assert "/dashboard" in r.headers["Location"]


def test_login_with_username(client, doctor):
    r = client.post("/login", data={"email": "drtest", "password": "secret123"})
    assert "/dashboard" in r.headers["Location"]


def test_login_wrong_password(client, doctor):
    r = client.post("/login", data={"email": "dr@test.com", "password": "wrong"})
    assert "/login" in r.headers["Location"]


def test_protected_pages_require_login(client):
    for url in ["/dashboard", "/patients", "/appointments", "/profile"]:
        r = client.get(url)
        assert r.status_code == 302, url
        assert "/login" in r.headers["Location"]


def test_logout(logged_in):
    r = logged_in.get("/logout")
    assert r.status_code == 302
    assert logged_in.get("/dashboard").status_code == 302
