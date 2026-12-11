import sqlite3

DB_PATH = "backend/agri.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Lets us convert rows directly to dicts
    return conn


def init_db():
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS farmers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                tehsil TEXT NOT NULL,
                soil_type TEXT NOT NULL,
                water_availability TEXT NOT NULL,
                land_area_acres REAL NOT NULL,
                UNIQUE(name COLLATE NOCASE, tehsil)
            )
        """)


def create_farmer(name: str, tehsil: str, soil_type: str, water_availability: str, land_area_acres: float) -> int:
    clean_name = name.strip()
    with get_conn() as conn:
        existing = conn.execute(
            "SELECT id FROM farmers WHERE LOWER(TRIM(name)) = LOWER(?) AND tehsil = ?",
            (clean_name, tehsil),
        ).fetchone()
        if existing:
            raise ValueError("Duplicate entry: a farmer profile with this name and tehsil already exists")
        cur = conn.execute(
            """INSERT INTO farmers (name, tehsil, soil_type, water_availability, land_area_acres)
               VALUES (?, ?, ?, ?, ?)""",
            (clean_name, tehsil, soil_type, water_availability, land_area_acres)
        )
        return cur.lastrowid


def get_farmer(farmer_id: int) -> dict | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM farmers WHERE id = ?", (farmer_id,)).fetchone()
        return dict(row) if row else None


def get_farmer_by_name_tehsil(name: str, tehsil: str) -> dict | None:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM farmers WHERE LOWER(TRIM(name)) = LOWER(?) AND tehsil = ?",
            (name.strip(), tehsil),
        ).fetchone()
        return dict(row) if row else None