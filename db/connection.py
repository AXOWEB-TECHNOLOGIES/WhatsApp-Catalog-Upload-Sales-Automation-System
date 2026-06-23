import sys
import sqlite3
import os
from pathlib import Path

# Add project root to sys.path for standalone execution
sys.path.append(str(Path(__file__).resolve().parent.parent))

from config import Config

def get_db_connection():
    """Establish a connection to the SQLite database with row factory enabled."""
    db_path = Path(Config.DATABASE_PATH)
    
    # Ensure database parent directory exists
    db_path.parent.mkdir(parents=True, exist_ok=True)
    
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    # Enable foreign keys support in SQLite
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db():
    """Read schema.sql and initialize the database. Seed data is also loaded."""
    schema_path = Path(__file__).resolve().parent.parent / "schema.sql"
    if not schema_path.exists():
        raise FileNotFoundError(f"schema.sql not found at {schema_path}")
        
    print(f"Initializing database at: {Config.DATABASE_PATH}")
    with get_db_connection() as conn:
        with open(schema_path, "r", encoding="utf-8") as f:
            conn.executescript(f.read())
        conn.commit()
    print("Database initialized and seeded successfully.")

if __name__ == "__main__":
    init_db()
