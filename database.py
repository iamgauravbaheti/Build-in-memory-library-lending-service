import os
import sqlite3

DATABASE_NAME = os.getenv("SHELFSPACE_DB_PATH", "shelfspace.db")


def get_connection(database_path=None):
    connection = sqlite3.connect(
        database_path or DATABASE_NAME,
        timeout=30
    )

    connection.row_factory = sqlite3.Row

    # Enable foreign key constraints
    connection.execute("PRAGMA foreign_keys = ON")

    # Wait if another transaction is using the database
    connection.execute("PRAGMA busy_timeout = 30000")

    return connection


def initialize_database(database_path=None):
    connection = get_connection(database_path)

    try:
        connection.executescript("""

            CREATE TABLE IF NOT EXISTS books (
                isbn TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                author TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS copies (
                copy_id TEXT PRIMARY KEY,
                isbn TEXT NOT NULL,
                is_available INTEGER NOT NULL DEFAULT 1,
                FOREIGN KEY (isbn) REFERENCES books(isbn)
            );

            CREATE TABLE IF NOT EXISTS loans (
                loan_id TEXT PRIMARY KEY,
                copy_id TEXT NOT NULL,
                borrower_name TEXT NOT NULL,
                due_date TEXT NOT NULL,
                returned INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (copy_id) REFERENCES copies(copy_id)
            );

            CREATE UNIQUE INDEX IF NOT EXISTS
            unique_active_loan_per_copy
            ON loans(copy_id)
            WHERE returned = 0;

        """)

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
    print("ShelfSpace database initialized successfully!")