import sqlite3
from pathlib import Path
import pandas as pd
from guard import validate

DB = Path(__file__).resolve().parents[1] / "data" / "sales.db"


def run_query(sql: str) -> pd.DataFrame:
    safe = validate(sql)
    # Read-only connection + timeout is the second line of defence after SQL parsing
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=5)
    try:
        return pd.read_sql_query(safe, con)
    finally:
        con.close()
