import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "agri.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS farmers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                tehsil TEXT NOT NULL,
                lat REAL NOT NULL,
                lon REAL NOT NULL,
                soil_type TEXT NOT NULL,
                water_availability TEXT NOT NULL,
                land_area_acres REAL NOT NULL
            )
            """
        )
        conn.commit()


def create_farmer(data: dict) -> dict:
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO farmers (
                name, tehsil, lat, lon, soil_type, water_availability, land_area_acres
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data["name"],
                data["tehsil"],
                data["lat"],
                data["lon"],
                data["soil_type"],
                data["water_availability"],
                data["land_area_acres"],
            ),
        )
        conn.commit()
        farmer_id = cursor.lastrowid
        return get_farmer(farmer_id)


def get_farmer(farmer_id: int) -> dict | None:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM farmers WHERE id = ?",
            (farmer_id,),
        ).fetchone()
        return dict(row) if row else None