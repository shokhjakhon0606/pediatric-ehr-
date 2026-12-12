import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


def _database_url():
    """Read the DB connection from the environment (12-factor style)."""
    url = os.getenv("DATABASE_URL", "mysql+pymysql://root:@localhost/ehr_db")
    # Render/Heroku hand out postgres:// URLs; SQLAlchemy needs postgresql://
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql://", 1)
    return url


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    SQLALCHEMY_DATABASE_URI = _database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join("static", "uploads")
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB upload limit
    SESSION_COOKIE_HTTPONLY = True


class TestConfig(Config):
    """Used by pytest in CI: in-memory SQLite, no MySQL server needed."""
    TESTING = True
    SECRET_KEY = "test-secret-key"
    # CI can override this to run the same tests against a real MySQL service
    SQLALCHEMY_DATABASE_URI = os.getenv("TEST_DATABASE_URL", "sqlite:///:memory:")
    WTF_CSRF_ENABLED = False
