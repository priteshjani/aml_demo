from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import sqlite3
import pandas as pd
import os
from pydantic import BaseModel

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

# Check if DB exists, if not generate small dataset
if not os.path.exists(DB_PATH):
    from data_generator import generate_data
    generate_data(1000, DB_PATH)

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.get("/api/stats")
def get_stats():
    conn = get_db_connection()
    stats = {}
    try:
        stats["total_transactions"] = conn.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
        stats["total_volume"] = conn.execute("SELECT SUM(amount) FROM transactions").fetchone()[0] or 0
        stats["total_alerts"] = conn.execute("SELECT COUNT(*) FROM alerts").fetchone()[0]
        stats["high_risk_alerts"] = conn.execute("SELECT COUNT(*) FROM alerts WHERE severity='HIGH'").fetchone()[0]
    finally:
        conn.close()
    return stats

@app.get("/api/transactions")
def get_transactions(limit: int = 50, offset: int = 0):
    conn = get_db_connection()
    try:
        rows = conn.execute("SELECT * FROM transactions ORDER BY timestamp DESC LIMIT ? OFFSET ?", (limit, offset)).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()

@app.get("/api/alerts")
def get_alerts(limit: int = 50):
    conn = get_db_connection()
    try:
        rows = conn.execute("""
            SELECT a.*, t.amount, t.merchant
            FROM alerts a
            JOIN transactions t ON a.tx_id = t.tx_id
            ORDER BY a.created_at DESC LIMIT ?
        """, (limit,)).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()

@app.get("/api/graph-data")
def get_graph_data():
    conn = get_db_connection()
    try:
        # Transaction Volume by Day
        df_tx = pd.read_sql("SELECT timestamp, amount FROM transactions", conn)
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
