import motor.motor_asyncio
import os
from pathlib import Path


def _load_local_env():
    env_path = Path(__file__).resolve().parents[1] / ".env"
    if not env_path.exists():
        return

    placeholder_tokens = {
        "your-mongodb-url",
        "replace-with-a-long-random-secret",
    }

    for raw_line in env_path.read_text().splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        existing = os.environ.get(key)
        should_override_placeholder = bool(
            existing and any(token in existing for token in placeholder_tokens)
        )
        if key and (existing is None or should_override_placeholder):
            os.environ[key] = value


_load_local_env()

MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://127.0.0.1:27017")
DB_NAME = os.getenv("MONGODB_DB_NAME", "calorie_tracker")

client = motor.motor_asyncio.AsyncIOMotorClient(
    MONGODB_URL,
    serverSelectionTimeoutMS=5000,
    connectTimeoutMS=10000,
    retryWrites=True,
)
db = client[DB_NAME]

def get_database():
    return db

async def check_db_connection():
    try:
        await client.admin.command('ping')
        return True
    except Exception:
        return False
