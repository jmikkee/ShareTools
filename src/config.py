import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

def _load_dotenv(env_path: Path) -> None:
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))

_load_dotenv(BASE_DIR / ".env")

CONFIG = {
    "APP_TITLE": os.getenv("APP_TITLE", "ShareTools — Community Tool Library & Makerspace"),
    "DB_PATH": str(BASE_DIR / os.getenv("DB_PATH", "sharetools.db")),
    "QUERIES_PATH": str(BASE_DIR / os.getenv("QUERIES_PATH", "sql/queries.sql")),
    "SCHEMA_PATH": str(BASE_DIR / os.getenv("SCHEMA_PATH", "sql/schema.sql")),
    "DATA_PATH": str(BASE_DIR / os.getenv("DATA_PATH", "sql/data.sql")),
}
