import sqlite3
from pathlib import Path
from textwrap import dedent

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "ecom_data.db"
QUERY_PATH = BASE_DIR / "top_customers_query.sql"


def load_query(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def fetch_top_customers(db_path: Path, query: str):
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(query)
        return cursor.fetchall()


def print_results(rows):
    if not rows:
        print("No results returned.")
        return

    headers = rows[0].keys()
    col_widths = [max(len(str(row[h])) for row in rows + [dict(zip(headers, headers))]) for h in headers]

    def format_row(row):
        return " | ".join(f"{str(row[h]):<{col_widths[idx]}}" for idx, h in enumerate(headers))

    header_row = " | ".join(f"{h:<{col_widths[idx]}}" for idx, h in enumerate(headers))
    separator = "-+-".join("-" * col_widths[idx] for idx in range(len(headers)))

    print(header_row)
    print(separator)
    for row in rows:
        print(format_row(row))


def ensure_resources():
    missing = []
    if not DB_PATH.exists():
        missing.append(f"Database file not found at {DB_PATH}")
    if not QUERY_PATH.exists():
        missing.append(f"SQL file not found at {QUERY_PATH}")
    if missing:
        raise FileNotFoundError(" | ".join(missing))


def main():
    ensure_resources()
    query = load_query(QUERY_PATH).strip()
    rows = fetch_top_customers(DB_PATH, query)
    print_results(rows)


if __name__ == "__main__":
    main()
