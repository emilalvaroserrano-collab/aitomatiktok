import os
from pathlib import Path

from cryptography.fernet import Fernet
from dotenv import load_dotenv
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")
DATA = Path(os.getenv("DATA_DIR", ROOT / ".runtime")).resolve()
DATA.mkdir(mode=0o700, parents=True, exist_ok=True)
ASSETS = DATA / "media"
ASSETS.mkdir(mode=0o700, exist_ok=True)
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DATA / 'studio.db'}")
REDIS_URL = os.getenv("REDIS_URL", "")
PASSWORD = os.getenv("STUDIO_PASSWORD", "")
APP_ORIGIN = os.getenv("APP_ORIGIN", "").rstrip("/")
PRODUCTION = os.getenv("APP_ENV") == "production"
ORIGIN_SECRET = os.getenv("STUDIO_ORIGIN_SECRET", "")

if PRODUCTION and (len(PASSWORD) < 12 or not APP_ORIGIN.startswith("https://") or not os.getenv("STUDIO_KEY")):
    raise RuntimeError("Production requires STUDIO_PASSWORD, STUDIO_KEY and an HTTPS APP_ORIGIN.")
if ORIGIN_SECRET and (not PRODUCTION or len(ORIGIN_SECRET) < 32):
    raise RuntimeError("The Vercel API origin requires production settings and a STUDIO_ORIGIN_SECRET of at least 32 characters.")


def load_key():
    configured = os.getenv("STUDIO_KEY")
    if configured:
        return configured.encode()
    key_file = DATA / "encryption.key"
    try:
        with open(key_file, "xb", opener=lambda name, flags: os.open(name, flags, 0o600)) as handle:
            handle.write(Fernet.generate_key())
    except FileExistsError:
        pass
    return key_file.read_bytes()


vault = Fernet(load_key())
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
if engine.dialect.name == "sqlite":
    @event.listens_for(engine, "connect")
    def sqlite_pragmas(connection, _):
        connection.execute("PRAGMA foreign_keys=ON")
        connection.execute("PRAGMA busy_timeout=10000")
        connection.execute("PRAGMA journal_mode=WAL")

Session = sessionmaker(engine, expire_on_commit=False)
