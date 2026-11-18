from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def load_env_file() -> dict:
    env_vars = {
        "DB_PATH": str(BASE_DIR / "sharetools.db"),
        "SCHEMA_PATH": str(BASE_DIR / "sql" / "schema.sql"),
        "DATA_PATH": str(BASE_DIR / "sql" / "data.sql"),
        "QUERIES_PATH": str(BASE_DIR / "sql" / "queries.sql"),
    }
    env_file = BASE_DIR / ".env"
    if env_file.exists():
        with open(env_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, val = line.split("=", 1)
                key = key.strip()
                val = val.strip()
                if key in env_vars and val:
                    path_obj = Path(val)
                    env_vars[key] = str(path_obj if path_obj.is_absolute() else BASE_DIR / path_obj)
    return env_vars


CONFIG = load_env_file()
