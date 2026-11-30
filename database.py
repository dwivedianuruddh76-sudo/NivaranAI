import sqlite3
import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "complaints.db")

os.makedirs(DATA_DIR, exist_ok=True)


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            complaint_id TEXT UNIQUE,
            title TEXT,
            description TEXT,
            language TEXT,
            department TEXT,
            category TEXT,
            district TEXT,
            service_type TEXT,
            date TEXT,
            status TEXT,
            resolution_date TEXT,
            resolution_quality TEXT
        )
        """
    )
    conn.commit()
    conn.close()


def insert_complaint(record):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        """
        INSERT OR IGNORE INTO complaints
        (complaint_id, title, description, language, department, category,
         district, service_type, date, status, resolution_date, resolution_quality)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            record.get("complaint_id"),
            record.get("title"),
            record.get("description"),
            record.get("language"),
            record.get("department"),
            record.get("category"),
            record.get("district"),
            record.get("service_type"),
            record.get("date"),
            record.get("status"),
            record.get("resolution_date"),
            record.get("resolution_quality"),
        ),
    )
    conn.commit()
    conn.close()


def load_complaints():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM complaints ORDER BY date DESC", conn)
    conn.close()
    return df


def save_dataframe(df):
    conn = get_connection()
    df.to_sql("complaints", conn, if_exists="replace", index=False)
    conn.commit()
    conn.close()


def init_interventions_table():
    """Create the interventions table if it does not exist.
    Never touches the complaints table."""
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS interventions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cluster TEXT,
            action TEXT,
            officer TEXT,
            date TEXT,
            status TEXT,
            target INTEGER
        )
        """
    )
    conn.commit()
    conn.close()


def insert_intervention(record):
    """Insert a new intervention into SQLite."""
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        """
        INSERT INTO interventions
        (cluster, action, officer, date, status, target)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            record.get("cluster"),
            record.get("action"),
            record.get("officer"),
            record.get("date"),
            record.get("status"),
            record.get("target"),
        ),
    )
    conn.commit()
    conn.close()


def load_interventions():
    """Load all interventions from SQLite, newest first."""
    conn = get_connection()
    try:
        df = pd.read_sql_query(
            "SELECT * FROM interventions ORDER BY date DESC, id DESC", conn
        )
    except Exception:
        df = pd.DataFrame(
            columns=["id", "cluster", "action", "officer", "date", "status", "target"]
        )
    conn.close()
    return df