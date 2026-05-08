import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "db", "clients.db")

# Write NEW client record into the database
def write_client_record(record):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    # Gather all appointment metrics
    bookings = record.get("bookings", 0)
    show_ups = record.get("show_ups", 0)
    cancellations = record.get("cancellations", 0)
    returning = record.get("returning_patients", 0)
    show_rate = (show_ups / bookings) if bookings  else None
    cancel_rate = (cancellations / bookings) if bookings else None
    returning_rate = (returning / show_ups) if show_ups else None

    c.execute("""
        INSERT INTO client_records (
            client_name, recorded_date,
            ad_spend, impressions, clicks, ctr, roas,
            bookings, show_ups, cancellations, returning_patients,
            show_rate, cancellation_rate, returning_patient_rate
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        record["client_name"],
        record.get("recorded_date", datetime.today().strftime("%Y-%m-%d")),
        record.get("ad_spend"),
        record.get("impressions"),
        record.get("clicks"),
        record.get("ctr"),
        record.get("roas"),
        bookings, show_ups, cancellations, returning,
        show_rate, cancel_rate, returning_rate,
    ))

    conn.commit()
    conn.close()

# Retrieve all records of ONE client
def read_client_records(client_name, max_records=30):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("""
        SELECT * FROM client_records
        WHERE client_name = ?
        ORDER BY recorded_date DESC
        LIMIT ?
    """, (client_name, max_records))
    rows = [dict(row) for row in c.fetchall()]
    conn.close()
    return rows

# Save a health score for a client
def write_health_score(entry):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("""
        INSERT INTO health_scores (
            client_name, scored_date,
            campaign_health_score, appointment_health_score,
            overall_health_score, alert_sent
        ) VALUES (?, ?, ?, ?, ?, ?)
    """, (
        entry["client_name"],
        entry.get("scored_date", datetime.today().strftime("%Y-%m-%d")),
        entry.get("campaign_health_score"),
        entry.get("appointment_health_score"),
        entry.get("overall_health_score"),
        int(entry.get("alert_sent", False)),
    ))
    conn.commit()
    conn.close()

# Retrieve client health scores over time
def read_health_scores(client_name, limit=10):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("""
        SELECT * FROM health_scores
        WHERE client_name = ?
        ORDER BY scored_date DESC
        LIMIT ?
    """, (client_name, limit))
    rows = [dict(row) for row in c.fetchall()]
    conn.close()
    return rows

# Get all FULL client data
def get_all_clients():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT DISTINCT client_name FROM client_records ORDER BY client_name")
    names = [row[0] for row in c.fetchall()]
    conn.close()
    return names


### Tool Schemas ###

READ_CLIENT_RECORDS_TOOL = {
    "name": "read_client_records",
    "description": "Fetch recent client records from the database including campaign and appointment metrics.",
    "input_schema": {
        "type": "object",
        "properties": {
            "client_name": {"type": "string", "description": "Name of the client to fetch records for"},
            "max_records": {"type": "integer", "description": "Max number of records to return", "default": 30},
        },
        "required": ["client_name"],
    },
}

WRITE_HEALTH_SCORE_TOOL = {
    "name": "write_health_score",
    "description": "Save client's health evaluation to the database.",
    "input_schema": {
        "type": "object",
        "properties": {
            "client_name": {"type": "string"},
            "campaign_health_score": {"type": "number"},
            "appointment_health_score": {"type": "number"},
            "overall_health_score": {"type": "number"},
            "alert_sent": {"type": "boolean"},
        },
        "required": ["client_name", "campaign_health_score", "appointment_health_score", "overall_health_score"],
    },
}
