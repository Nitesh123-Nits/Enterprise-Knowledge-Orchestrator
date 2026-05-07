import sqlite3
from langchain_community.utilities.sql_database import SQLDatabase
from langchain_community.agent_toolkits.sql.toolkit import SQLDatabaseToolkit
from core.config import DB_PATH


def get_sql_toolkit(llm) -> tuple[SQLDatabase, list]:
    """Return (db, tools) for the SQL specialist agent."""
    db = SQLDatabase.from_uri(f"sqlite:///{DB_PATH}")
    toolkit = SQLDatabaseToolkit(db=db, llm=llm)
    return db, toolkit.get_tools()


def get_db_stats() -> dict:
    """Return high-level stats about the SQLite database."""
    db = SQLDatabase.from_uri(f"sqlite:///{DB_PATH}")
    tables = db.get_usable_table_names()
    return {"table_count": len(tables), "tables": tables}


def get_table_data(table_name: str) -> list[dict]:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute(f"SELECT * FROM {table_name}")
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows


def add_table_row(table_name: str, data: dict):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    columns = ", ".join(data.keys())
    placeholders = ", ".join(["?" for _ in data])
    query = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
    cursor.execute(query, list(data.values()))
    conn.commit()
    conn.close()


def update_table_row(table_name: str, row_id: int, data: dict):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    set_clause = ", ".join([f"{k} = ?" for k in data.keys()])
    query = f"UPDATE {table_name} SET {set_clause} WHERE id = ?"
    cursor.execute(query, list(data.values()) + [row_id])
    conn.commit()
    conn.close()


def delete_table_row(table_name: str, row_id: int):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    query = f"DELETE FROM {table_name} WHERE id = ?"
    cursor.execute(query, (row_id,))
    conn.commit()
    conn.close()
