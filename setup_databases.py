import sqlite3
import pandas as pd
from pathlib import Path

DB_DIR = Path("db")
DB_DIR.mkdir(exist_ok=True)


def csv_to_sqlite(csv_path: str, db_path: str, table_name: str) -> None:
    df = pd.read_csv(csv_path)

    dtype_map = {}
    for col in df.columns:
        if pd.api.types.is_integer_dtype(df[col]):
            dtype_map[col] = "INTEGER"
        elif pd.api.types.is_float_dtype(df[col]):
            dtype_map[col] = "REAL"
        else:
            dtype_map[col] = "TEXT"

    conn = sqlite3.connect(db_path)
    df.to_sql(table_name, conn, if_exists="replace", index=False,
              dtype=dtype_map)

    row_count = conn.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
    cols = [row[1] for row in conn.execute(f"PRAGMA table_info({table_name})").fetchall()]
    conn.close()

    print(f"✅ {db_path}  →  table '{table_name}'  |  {row_count} rows  |  cols: {cols}")


if __name__ == "__main__":
    csv_to_sqlite("data/institutions.csv", "db/institutions.db", "institutions")
    csv_to_sqlite("data/hospitals.csv",    "db/hospitals.db",    "hospitals")
    csv_to_sqlite("data/restaurants.csv",  "db/restaurants.db",  "restaurants")
    print("\n✅ All SQLite databases created in db/")
