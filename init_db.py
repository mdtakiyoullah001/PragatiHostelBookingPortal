# db/init_db.py
import sqlite3
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = BASE_DIR / "db" / "pragati.db"
SCHEMA_PATH = BASE_DIR / "sql" / "schema.sql"

def initialize_database():
    # Ensure db directory exists
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    # Connect to (or create) the database
    conn = sqlite3.connect(DB_PATH)
    print(f"Connected to database: {DB_PATH}")

    # Load and execute schema
    with open(SCHEMA_PATH, "r", encoding="utf-8") as schema_file:
        schema = schema_file.read()
        conn.executescript(schema)
        print("Database schema applied successfully.")

    conn.commit()
    conn.close()
    print("Database connection closed. ✅")

if __name__ == "__main__":
    initialize_database()
