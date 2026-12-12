import pytest

from app import create_app, db
from app.models import Doctor
from config import TestConfig


@pytest.fixture
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def doctor(app):
    d = Doctor(username="drtest", email="dr@test.com")
    d.set_password("secret123")
    db.session.add(d)
    db.session.commit()
    return d


@pytest.fixture
def logged_in(client, doctor):
    client.post("/login", data={"email": "dr@test.com", "password": "secret123"})
    return client
