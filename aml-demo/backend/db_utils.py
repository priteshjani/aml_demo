import os
import sqlite3
import oracledb

def get_db_type():
    if os.getenv("DB_CONNECTION_STRING") or os.getenv("DB_CONNECT"):
        return "ORACLE"
    return "SQLITE"

def get_db_connection(db_path="aml.db"):
    db_type = get_db_type()
    if db_type == "ORACLE":
        user = os.getenv("DB_USER")
        password = os.getenv("DB_PASSWORD")
        dsn = os.getenv("DB_CONNECTION_STRING") or os.getenv("DB_CONNECT")

        if not all([user, password, dsn]):
            raise ValueError("DB_USER, DB_PASSWORD, and DB_CONNECTION_STRING (or DB_CONNECT) must be set for Oracle connection")
        return oracledb.connect(user=user, password=password, dsn=dsn)
    else:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        return conn

def get_placeholder(db_type, index=None):
    """
    Returns the parameter placeholder for the specific DB.
    SQLite: ?
    Oracle: :n
    """
    if db_type == "ORACLE":
        return f":{index}"
    return "?"

def get_insert_sql(table, columns, db_type):
    """
    Generates INSERT SQL with correct placeholders.
    """
    placeholders = []
    for i in range(len(columns)):
        placeholders.append(get_placeholder(db_type, i+1))

    return f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({', '.join(placeholders)})"

def get_limit_offset_sql(base_query, limit, offset, db_type):
    if db_type == "ORACLE":
        return f"{base_query} OFFSET {offset} ROWS FETCH NEXT {limit} ROWS ONLY"
    else:
        return f"{base_query} LIMIT {limit} OFFSET {offset}"

def get_column_type(generic_type):
    db_type = get_db_type()
    if db_type == "ORACLE":
        mapping = {
            "TEXT": "VARCHAR2(4000)", # Oracle doesn't have TEXT, use VARCHAR2
            "INTEGER": "NUMBER",
            "REAL": "NUMBER",
            "DATETIME": "TIMESTAMP"
        }
        return mapping.get(generic_type, generic_type)
    return generic_type
