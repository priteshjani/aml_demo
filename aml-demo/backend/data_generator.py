import argparse
import random
import uuid
import os
from datetime import datetime, timedelta
from db_utils import get_db_connection, get_db_type, get_column_type, get_insert_sql

def setup_db(db_path="aml.db"):
    conn = get_db_connection(db_path)
    c = conn.cursor()
    db_type = get_db_type()

    # Map types
    t_text = get_column_type("TEXT")
    t_int = get_column_type("INTEGER")
    t_real = get_column_type("REAL")

    # Create tables
    # Oracle doesn't support IF NOT EXISTS in CREATE TABLE easily without PL/SQL or error handling.
    # For simplicity, we wrap in try/except for Oracle or just let it fail if exists.

    tables = [
        f"CREATE TABLE users (user_id {t_text} PRIMARY KEY, name {t_text}, risk_score {t_int}, joined_date {t_text})",
        f"CREATE TABLE transactions (tx_id {t_text} PRIMARY KEY, user_id {t_text}, amount {t_real}, currency {t_text}, timestamp {t_text}, merchant {t_text}, type {t_text}, is_laundering {t_int})",
        f"CREATE TABLE alerts (alert_id {t_text} PRIMARY KEY, tx_id {t_text}, alert_type {t_text}, severity {t_text}, status {t_text}, created_at {t_text})"
    ]

    for sql in tables:
        try:
            c.execute(sql)
        except Exception as e:
            # Oracle error ORA-00955: name is already used by an existing object
            # SQLite error: table ... already exists
            if "already used" in str(e) or "already exists" in str(e):
                pass
            else:
                print(f"Warning creating table: {e}")

    conn.commit()
    return conn

def generate_data(count, db_path="aml.db"):
    conn = setup_db(db_path)
    c = conn.cursor()
    db_type = get_db_type()

    print(f"Generating {count} records for {db_type}...")

    users = []
    user_ids = []
    num_users = max(1, count // 10)

    print(f"Generating {num_users} users...")
    for _ in range(num_users):
        uid = str(uuid.uuid4())
        user_ids.append(uid)
        users.append((
            uid,
            f"User_{uid[:8]}",
            random.randint(0, 100),
            (datetime.now() - timedelta(days=random.randint(0, 1000))).isoformat()
        ))

    user_cols = ["user_id", "name", "risk_score", "joined_date"]
    user_sql = get_insert_sql("users", user_cols, db_type)

    c.executemany(user_sql, users)
    conn.commit() # Commit users first

    transactions = []
    alerts = []

    tx_cols = ["tx_id", "user_id", "amount", "currency", "timestamp", "merchant", "type", "is_laundering"]
    alert_cols = ["alert_id", "tx_id", "alert_type", "severity", "status", "created_at"]

    tx_sql = get_insert_sql("transactions", tx_cols, db_type)
    alert_sql = get_insert_sql("alerts", alert_cols, db_type)

    print("Generating transactions and alerts...")
    for i in range(count):
        tx_id = str(uuid.uuid4())
        uid = random.choice(user_ids)
        amount = round(random.uniform(10.0, 50000.0), 2)
        is_laundering = 1 if random.random() < 0.02 else 0

        if is_laundering:
            amount = float(random.randint(9000, 9900))

        timestamp = (datetime.now() - timedelta(days=random.randint(0, 30))).isoformat()

        transactions.append((
            tx_id,
            uid,
            amount,
            "USD",
            timestamp,
            f"Merchant_{random.randint(1, 100)}",
            random.choice(["PURCHASE", "TRANSFER", "WITHDRAWAL"]),
            is_laundering
        ))

        if is_laundering or amount > 10000:
            alerts.append((
                str(uuid.uuid4()),
                tx_id,
                "Structuring" if amount < 10000 else "High Value",
                "HIGH" if is_laundering else "MEDIUM",
                "OPEN",
                timestamp
            ))

        if len(transactions) >= 10000:
            c.executemany(tx_sql, transactions)
            if alerts:
                c.executemany(alert_sql, alerts)
            transactions = []
            alerts = []
            conn.commit()
            print(f"Processed {i+1} records...")

    if transactions:
        c.executemany(tx_sql, transactions)
    if alerts:
        c.executemany(alert_sql, alerts)
    conn.commit()

    conn.close()
    print("Data generation complete.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate AML Data")
    parser.add_argument("--count", type=int, default=1000, help="Number of transactions to generate")
    parser.add_argument("--db", type=str, default="aml.db", help="Database path (for SQLite)")
    parser.add_argument("--oracle-user", type=str, help="Oracle User")
    parser.add_argument("--oracle-pwd", type=str, help="Oracle Password")
    parser.add_argument("--oracle-dsn", type=str, help="Oracle Connection String")

    args = parser.parse_args()

    # Set env vars if args provided (overrides env)
    if args.oracle_dsn:
        os.environ["DB_CONNECTION_STRING"] = args.oracle_dsn
    if args.oracle_user:
        os.environ["DB_USER"] = args.oracle_user
    if args.oracle_pwd:
        os.environ["DB_PASSWORD"] = args.oracle_pwd

    generate_data(args.count, args.db)
