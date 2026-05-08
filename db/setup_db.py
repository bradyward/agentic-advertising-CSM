import os
import sys

# Allow imports from project root when running this file directly
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
import sqlite3
import csv
from tools.database import write_client_record

load_dotenv()

DB_PATH = os.path.join(os.path.dirname(__file__), "clients.db")
CSV_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "clients.csv")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS client_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_name TEXT NOT NULL,
            recorded_date TEXT NOT NULL,
            ad_spend REAL,
            impressions INTEGER,
            clicks INTEGER,
            ctr REAL,
            roas REAL,
            bookings INTEGER,
            show_ups INTEGER,
            cancellations INTEGER,
            returning_patients INTEGER,
            show_rate REAL,
            cancellation_rate REAL,
            returning_patient_rate REAL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS health_scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_name TEXT NOT NULL,
            scored_date TEXT NOT NULL,
            campaign_health_score REAL,
            appointment_health_score REAL,
            overall_health_score REAL,
            alert_sent INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()


def load_clients(filepath=None):
    path = filepath or CSV_PATH
    print(f"Loading clients from {path}")

    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    for row in rows:
        record = {
            "client_name": row.get("client_name", "").strip(),
            "recorded_date": row.get("recorded_date", "").strip() or None,
            "ad_spend": float(row["ad_spend"]) if row.get("ad_spend") else None,
            "impressions": int(row["impressions"]) if row.get("impressions") else None,
            "clicks": int(row["clicks"]) if row.get("clicks") else None,
            "ctr": float(row["ctr"]) if row.get("ctr") else None,
            "roas": float(row["roas"]) if row.get("roas") else None,
            "bookings": int(row["bookings"]) if row.get("bookings") else 0,
            "show_ups": int(row["show_ups"]) if row.get("show_ups") else 0,
            "cancellations": int(row["cancellations"]) if row.get("cancellations") else 0,
            "returning_patients": int(row["returning_patients"]) if row.get("returning_patients") else 0,
        }
        write_client_record(record)

    print(f"Loaded {len(rows)} client records into database")


if __name__ == "__main__":
    init_db()
    load_clients()
    print("Database ready")
