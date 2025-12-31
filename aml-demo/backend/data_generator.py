import argparse
import sqlite3
import random
import uuid
from datetime import datetime, timedelta

def setup_db(db_path="aml.db"):
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (user_id TEXT PRIMARY KEY, name TEXT, risk_score INTEGER, joined_date TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS transactions
                 (tx_id TEXT PRIMARY KEY, user_id TEXT, amount REAL, currency TEXT,
                  timestamp TEXT, merchant TEXT, type TEXT, is_laundering INTEGER)''')
    c.execute('''CREATE TABLE IF NOT EXISTS alerts
                 (alert_id TEXT PRIMARY KEY, tx_id TEXT, alert_type TEXT,
                  severity TEXT, status TEXT, created_at TEXT)''')
    conn.commit()
    return conn

def generate_data(count, db_path="aml.db"):
    conn = setup_db(db_path)
    c = conn.cursor()

    print(f"Generating {count} records...")

    users = []
    user_ids = []
    # Generate ~1 user for every 10 transactions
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

    c.executemany("INSERT OR REPLACE INTO users VALUES (?, ?, ?, ?)", users)

    transactions = []
    alerts = []

    print("Generating transactions and alerts...")
    for i in range(count):
        tx_id = str(uuid.uuid4())
        uid = random.choice(user_ids)
        amount = round(random.uniform(10.0, 50000.0), 2)
        is_laundering = 1 if random.random() < 0.02 else 0 # 2% money laundering

        # If laundering, high amount and round numbers often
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

        # Generate alert if laundering or high risk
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
            c.executemany("INSERT OR REPLACE INTO transactions VALUES (?, ?, ?, ?, ?, ?, ?, ?)", transactions)
            c.executemany("INSERT OR REPLACE INTO alerts VALUES (?, ?, ?, ?, ?, ?)", alerts)
            transactions = []
            alerts = []
            conn.commit()
            print(f"Processed {i+1} records...")

    if transactions:
        c.executemany("INSERT OR REPLACE INTO transactions VALUES (?, ?, ?, ?, ?, ?, ?, ?)", transactions)
        c.executemany("INSERT OR REPLACE INTO alerts VALUES (?, ?, ?, ?, ?, ?)", alerts)
        conn.commit()

    conn.close()
    print("Data generation complete.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate AML Data")
    parser.add_argument("--count", type=int, default=1000, help="Number of transactions to generate")
    parser.add_argument("--db", type=str, default="aml.db", help="Database path")
    args = parser.parse_args()

    generate_data(args.count, args.db)
