from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import pandas as pd
import os
from pydantic import BaseModel
from db_utils import get_db_connection, get_db_type, get_limit_offset_sql

app = FastAPI(title="AML Demo API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_PATH = "aml.db"

# Check if DB exists, if not generate small dataset (Only for SQLite)
# For Oracle, we assume data exists or user ran generator.
if get_db_type() == "SQLITE" and not os.path.exists(DB_PATH):
    from data_generator import generate_data
    generate_data(1000, DB_PATH)

@app.get("/api/stats")
def get_stats():
    conn = get_db_connection(DB_PATH)
    stats = {}
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT COUNT(*) FROM transactions")
        stats["total_transactions"] = cursor.fetchone()[0]

        cursor.execute("SELECT SUM(amount) FROM transactions")
        res = cursor.fetchone()[0]
        stats["total_volume"] = res if res else 0

        cursor.execute("SELECT COUNT(*) FROM alerts")
        stats["total_alerts"] = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM alerts WHERE severity='HIGH'")
        stats["high_risk_alerts"] = cursor.fetchone()[0]
    finally:
        conn.close()
    return stats

@app.get("/api/transactions")
def get_transactions(limit: int = 50, offset: int = 0):
    conn = get_db_connection(DB_PATH)
    db_type = get_db_type()
    try:
        base_query = "SELECT * FROM transactions ORDER BY timestamp DESC"
        sql = get_limit_offset_sql(base_query, limit, offset, db_type)

        cursor = conn.cursor()

        if db_type == "ORACLE":
            # Oracle 12c+ FETCH logic uses parameters but often cleaner to format for simple demo if not using bind vars for limit/offset in fetch clause
            # Actually with oracledb and OFFSET :offset ... we can bind.
            # But get_limit_offset_sql returned a string with placeholders?
            # Let's check db_utils.
            # db_utils returns "OFFSET :offset ROWS FETCH NEXT :limit ROWS ONLY" for Oracle
            # So we need to bind.
            cursor.execute(sql, offset=offset, limit=limit)

            # Convert Oracle rows (tuples) to dicts
            columns = [col[0].lower() for col in cursor.description]
            rows = cursor.fetchall()
            return [dict(zip(columns, row)) for row in rows]
        else:
            # SQLite
            # db_utils returns "LIMIT ? OFFSET ?"
            cursor.execute(sql, (limit, offset))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
    finally:
        conn.close()

@app.get("/api/alerts")
def get_alerts(limit: int = 50):
    conn = get_db_connection(DB_PATH)
    db_type = get_db_type()
    try:
        base_query = """
            SELECT a.*, t.amount, t.merchant
            FROM alerts a
            JOIN transactions t ON a.tx_id = t.tx_id
            ORDER BY a.created_at DESC
        """
        # Note: Generic limit/offset only handles appending.
        if db_type == "ORACLE":
             sql = f"{base_query} FETCH NEXT :limit ROWS ONLY"
             cursor = conn.cursor()
             cursor.execute(sql, limit=limit)
             columns = [col[0].lower() for col in cursor.description]
             rows = cursor.fetchall()
             return [dict(zip(columns, row)) for row in rows]
        else:
             sql = f"{base_query} LIMIT ?"
             cursor = conn.cursor()
             cursor.execute(sql, (limit,))
             rows = cursor.fetchall()
             return [dict(row) for row in rows]
    finally:
        conn.close()

@app.get("/api/graph-data")
def get_graph_data():
    conn = get_db_connection(DB_PATH)
    try:
        # Pandas read_sql supports oracledb connection directly
        df_tx = pd.read_sql("SELECT timestamp, amount FROM transactions", conn)

        # Parse dates. SQLite stores as string ISO. Oracle as TIMESTAMP usually,
        # but our generator uses ISO string for Oracle text fields?
        # Wait, db_utils said generic type "TEXT" -> "VARCHAR2" or "TIMESTAMP" for Oracle?
        # db_utils: "DATETIME": "TIMESTAMP". But generator uses "TEXT" for timestamp field in definition?
        # Let's check generator... "timestamp {t_text}" -> "VARCHAR2" if t_text maps to it.
        # So it's a string in Oracle too.

        df_tx['date'] = pd.to_datetime(df_tx['timestamp']).dt.date
        volume_by_date = df_tx.groupby('date')['amount'].sum().reset_index().to_dict('records')

        # Alerts by Type
        alerts_by_type = pd.read_sql("SELECT alert_type, COUNT(*) as count FROM alerts GROUP BY alert_type", conn).to_dict('records')

        return {
            "volume_by_date": volume_by_date,
            "alerts_by_type": alerts_by_type
        }
    finally:
        conn.close()

# Mount static files
app.mount("/", StaticFiles(directory="../frontend/dist", html=True), name="static")
