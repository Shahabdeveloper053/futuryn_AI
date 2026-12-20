"""MySQL database helper using mysqlclient (MySQLdb) with parameterized queries."""

from contextlib import contextmanager
from typing import Any, Iterator, Optional

import pymysql

pymysql.install_as_MySQLdb()

import MySQLdb
from MySQLdb.cursors import DictCursor


class DatabaseManager:
    """Thin database wrapper providing safe connections, queries, and transactions."""

    def __init__(self, config: dict[str, Any]) -> None:
        self._config = dict(config)

    def get_connection(self):
        return MySQLdb.connect(**self._config, cursorclass=DictCursor)

    @contextmanager
    def transaction(self) -> Iterator[Any]:
        """Yield a cursor inside an atomic transaction; rollback on any error."""
        conn = self.get_connection()
        conn.autocommit(False)
        cursor = conn.cursor()
        try:
            yield cursor
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
            conn.close()

    def fetch_all(self, query: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(query, params)
                return list(cursor.fetchall())
        finally:
            conn.close()

    def fetch_one(self, query: str, params: tuple[Any, ...] = ()) -> Optional[dict[str, Any]]:
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(query, params)
                return cursor.fetchone()
        finally:
            conn.close()

    def execute(self, query: str, params: tuple[Any, ...] = ()) -> int:
        """Execute INSERT/UPDATE/DELETE and return lastrowid (for INSERT)."""
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(query, params)
                conn.commit()
                return cursor.lastrowid
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def ping(self) -> bool:
        """Return True if MySQL responds to a lightweight SELECT 1 check."""
        row = self.fetch_one("SELECT 1 AS ok")
        return bool(row and row.get("ok") == 1)
