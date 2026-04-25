"""
One-shot migration: adds `price` column to career_events table.
Run once if the DB already exists: python migrate_add_price.py
"""
import sys
from sqlalchemy import text
from app.database import engine


def main() -> None:
    with engine.connect() as conn:
        # Check if column already exists
        result = conn.execute(text("PRAGMA table_info(career_events)"))
        columns = [row[1] for row in result]
        if "price" in columns:
            print("Column 'price' already exists — nothing to do.")
            return
        conn.execute(text("ALTER TABLE career_events ADD COLUMN price VARCHAR(128)"))
        conn.commit()
        print("Column 'price' added to career_events.")


if __name__ == "__main__":
    # Allow running from the backend/ directory
    import os
    sys.path.insert(0, os.path.dirname(__file__))
    main()
