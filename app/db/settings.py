import os

from dotenv import load_dotenv

load_dotenv()


def _get_required_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


APP_HOST: str = os.getenv("APP_HOST", "0.0.0.0")
APP_PORT: int = int(os.getenv("APP_PORT", "8000"))
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO").upper()

# Full SQLAlchemy database URL (e.g. postgresql+psycopg2://user:pass@host:5432/dbname)
DATABASE_URL: str = os.getenv("DATABASE_URL", "")
if not DATABASE_URL:
    # Allow composing from individual Postgres vars for convenience.
    pg_user = os.getenv("POSTGRES_USER", "")
    pg_password = os.getenv("POSTGRES_PASSWORD", "")
    pg_db = os.getenv("POSTGRES_DB", "")
    pg_host = os.getenv("POSTGRES_HOST", "localhost")
    pg_port = os.getenv("POSTGRES_PORT", "5432")
    if pg_user and pg_password and pg_db:
        DATABASE_URL = (
            "postgresql+psycopg2://"
            f"{pg_user}:{pg_password}@{pg_host}:{pg_port}/{pg_db}"
        )

if not DATABASE_URL:
    # Safe fallback for local dev/tests; production should always set DATABASE_URL.
    DATABASE_URL = os.getenv("SQLITE_DATABASE_URL", "sqlite+pysqlite:///./urlshortener.db")

