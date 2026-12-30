"""SQLite storage for support tickets, with a few SQL reports."""
import csv
import sqlite3
from pathlib import Path

DEFAULT_DB = Path(__file__).resolve().parent.parent / "data" / "tickets.db"
DEFAULT_CSV = Path(__file__).resolve().parent.parent / "data" / "tickets.csv"

SCHEMA = """
CREATE TABLE IF NOT EXISTS tickets (
    ticket_id        TEXT PRIMARY KEY,
    opened           TEXT NOT NULL,
    department       TEXT NOT NULL,
    category         TEXT NOT NULL,
    issue_type       TEXT NOT NULL,
    priority         TEXT NOT NULL,
    title            TEXT NOT NULL,
    resolution       TEXT NOT NULL,
    hours_to_resolve REAL NOT NULL
);
"""


def connect(path=DEFAULT_DB):
    conn = sqlite3.connect(str(path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute(SCHEMA)
    return conn


def load_csv(conn, csv_path=DEFAULT_CSV):
    """Load (or reload) tickets from a CSV file. Returns the number of rows."""
    with open(csv_path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    conn.execute("DELETE FROM tickets")
    conn.executemany(
        "INSERT INTO tickets VALUES (:ticket_id, :opened, :department, :category, :issue_type,"
        " :priority, :title, :resolution, :hours_to_resolve)",
        rows,
    )
    conn.commit()
    return len(rows)


def all_tickets(conn):
    return [dict(r) for r in conn.execute("SELECT * FROM tickets ORDER BY ticket_id")]


def get_tickets(conn, ticket_ids):
    if not ticket_ids:
        return []
    marks = ",".join("?" * len(ticket_ids))
    rows = {r["ticket_id"]: dict(r) for r in conn.execute(
        f"SELECT * FROM tickets WHERE ticket_id IN ({marks})", list(ticket_ids))}
    return [rows[t] for t in ticket_ids if t in rows]


def stats_by_category(conn):
    sql = """
        SELECT category,
               COUNT(*)                         AS tickets,
               ROUND(AVG(hours_to_resolve), 1)  AS avg_hours,
               SUM(priority = 'High')           AS high_priority
        FROM tickets
        GROUP BY category
        ORDER BY tickets DESC
    """
    return [dict(r) for r in conn.execute(sql)]


def monthly_volume(conn):
    sql = """
        SELECT substr(opened, 1, 7) AS month, COUNT(*) AS tickets
        FROM tickets
        GROUP BY month
        ORDER BY month
    """
    return [dict(r) for r in conn.execute(sql)]
