"""One-command MySQL database initializer for Futuryn AI.

Creates the database if it does not exist, executes schema.sql and seed.sql,
and prints row counts for each table to verify setup.
"""

from pathlib import Path
import sys

# Ensure project root is importable when executed as `python database/init_db.py`
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import MySQLdb  # noqa: E402
from config import Config  # noqa: E402


def parse_sql_statements(sql_path: Path) -> list[str]:
    """Read a .sql file, drop full-line `--` comments, and split on `;` outside quotes."""
    raw_lines = sql_path.read_text(encoding="utf-8").splitlines()
    cleaned_lines = [line for line in raw_lines if not line.strip().startswith("--")]
    cleaned_sql = "\n".join(cleaned_lines)

    statements: list[str] = []
    buf: list[str] = []
    in_single = False
    in_double = False
    i = 0
    n = len(cleaned_sql)

    while i < n:
        ch = cleaned_sql[i]
        if ch == "\\" and (in_single or in_double) and i + 1 < n:
            buf.append(ch)
            buf.append(cleaned_sql[i + 1])
            i += 2
            continue
        if ch == "'" and not in_double:
            if in_single and i + 1 < n and cleaned_sql[i + 1] == "'":
                buf.append("''")
                i += 2
                continue
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == ";" and not in_single and not in_double:
            stmt = "".join(buf).strip()
            if stmt:
                statements.append(stmt)
            buf = []
            i += 1
            continue
        buf.append(ch)
        i += 1

    trailing = "".join(buf).strip()
    if trailing:
        statements.append(trailing)
    return statements


def run_sql_file(cursor, sql_path: Path) -> int:
    statements = parse_sql_statements(sql_path)
    for stmt in statements:
        cursor.execute(stmt)
    return len(statements)


def main() -> None:
    db_name = Config.DB_NAME
    if not db_name.replace("_", "").isalnum():
        raise ValueError(f"Unsafe database name: {db_name!r}")

    print(
        f"Connecting to MySQL at {Config.DB_HOST}:{Config.DB_PORT} "
        f"as user '{Config.DB_USER}'..."
    )
    conn = MySQLdb.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        user=Config.DB_USER,
        passwd=Config.DB_PASSWORD,
        charset="utf8mb4",
    )
    conn.autocommit(False)
    try:
        cur = conn.cursor()
        cur.execute(
            f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
            "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )
        cur.execute(f"USE `{db_name}`")

        db_dir = Path(__file__).resolve().parent
        schema_count = run_sql_file(cur, db_dir / "schema.sql")
        print(f"Executed {schema_count} statements from schema.sql")

        seed_count = run_sql_file(cur, db_dir / "seed.sql")
        print(f"Executed {seed_count} statements from seed.sql")

        conn.commit()
        print(f"\nDatabase '{db_name}' initialized successfully! Row counts:")

        tables = [
            "users",
            "careers",
            "skills",
            "career_skills",
            "assessment_questions",
            "assessment_options",
            "option_career_weights",
            "roadmaps",
        ]
        for table in tables:
            cur.execute(f"SELECT COUNT(*) FROM `{table}`")
            count = cur.fetchone()[0]
            print(f"  - {table}: {count}")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()
