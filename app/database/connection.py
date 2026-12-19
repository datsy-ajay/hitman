import os
import sqlite3

DEFAULT_DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "expenses.db",
)


def get_connection() -> sqlite3.Connection:
    """Return a new SQLite connection. Path can be overridden with EXPENSE_DB_PATH."""
    return sqlite3.connect(os.environ.get("EXPENSE_DB_PATH", DEFAULT_DB_PATH))
