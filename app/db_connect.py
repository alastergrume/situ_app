import sqlite3


def create_connection(db_name: str) -> sqlite3.Connection:
    return sqlite3.connect(db_name)
