
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "data" / "mindsense_journal.db"


def get_connection():

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    return sqlite3.connect(DB_PATH)


def initialize_database():

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS checkins (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                date TEXT NOT NULL,

                mood TEXT NOT NULL,

                intensity TEXT NOT NULL,

                intensity_value INTEGER NOT NULL,

                reflection TEXT
            )
        """)


def save_checkin(entry):

    with get_connection() as connection:

        connection.execute("""
            INSERT INTO checkins
            (date, mood, intensity, intensity_value, reflection)

            VALUES (?, ?, ?, ?, ?)
        """, (
            entry["date"],
            entry["mood"],
            entry["intensity"],
            entry["intensity_value"],
            entry["reflection"]
        ))


def get_all_checkins():

    with get_connection() as connection:

        rows = connection.execute("""
            SELECT date, mood, intensity,
                   intensity_value, reflection

            FROM checkins

            ORDER BY id DESC
        """).fetchall()

    columns = [
        "date",
        "mood",
        "intensity",
        "intensity_value",
        "reflection"
    ]

    return [
        dict(zip(columns, row))
        for row in rows
    ]


def clear_all_checkins():

    with get_connection() as connection:

        connection.execute("DELETE FROM checkins")
