from typing import List, Optional
from datetime import date

from database import get_connection
from library.models import Book, Copy, Loan


class SqliteBookRepository:
    """Store and retrieve books and copies using SQLite."""

    def __init__(self, database_path=None):
        self.database_path = database_path

    def add(self, book: Book) -> None:
        connection = get_connection(self.database_path)

        connection.execute(
            """
            INSERT OR IGNORE INTO books (isbn, title, author)
            VALUES (?, ?, ?)
            """,
            (book.isbn, book.title, book.author)
        )

        connection.commit()
        connection.close()

    def get(self, isbn: str) -> Optional[Book]:
        connection = get_connection(self.database_path)

        row = connection.execute(
            "SELECT * FROM books WHERE isbn = ?",
            (isbn,)
        ).fetchone()

        connection.close()

        if row is None:
            return None

        return Book(
            title=row["title"],
            author=row["author"],
            isbn=row["isbn"]
        )

    def list(self) -> List[Book]:
        connection = get_connection(self.database_path)

        rows = connection.execute(
            "SELECT * FROM books"
        ).fetchall()

        connection.close()

        return [
            Book(
                title=row["title"],
                author=row["author"],
                isbn=row["isbn"]
            )
            for row in rows
        ]

    def add_copy(self, copy: Copy) -> None:
        connection = get_connection(self.database_path)

        connection.execute(
            """
            INSERT OR IGNORE INTO copies
            (copy_id, isbn, is_available)
            VALUES (?, ?, ?)
            """,
            (
                copy.copy_id,
                copy.book.isbn,
                int(copy.is_available)
            )
        )

        connection.commit()
        connection.close()

    def update_copy(self, copy: Copy) -> None:
        connection = get_connection(self.database_path)

        try:
            connection.execute(
                """
                UPDATE copies
                SET is_available = ?
                WHERE copy_id = ?
                """,
                (int(copy.is_available), copy.copy_id)
            )

            connection.commit()
        finally:
            connection.close()

    def copies_for(self, isbn: str) -> List[Copy]:
        connection = get_connection(self.database_path)

        rows = connection.execute(
            """
            SELECT copies.copy_id, copies.is_available,
                   books.isbn, books.title, books.author
            FROM copies
            JOIN books ON copies.isbn = books.isbn
            WHERE copies.isbn = ?
            """,
            (isbn,)
        ).fetchall()

        connection.close()

        return [
            Copy(
                copy_id=row["copy_id"],
                book=Book(
                    title=row["title"],
                    author=row["author"],
                    isbn=row["isbn"]
                ),
                is_available=bool(row["is_available"])
            )
            for row in rows
        ]


class SqliteLoanRepository:
    """Store and retrieve loan records using SQLite."""

    def __init__(self, database_path=None):
        self.database_path = database_path

    def add(self, loan: Loan) -> None:
        connection = get_connection(self.database_path)

        connection.execute(
            """
            INSERT INTO loans
            (loan_id, copy_id, borrower_name, due_date, returned)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                loan.loan_id,
                loan.copy.copy_id,
                loan.borrower_name,
                loan.due_date.isoformat(),
                int(loan.returned)
            )
        )

        connection.commit()
        connection.close()
    def update(self, loan: Loan) -> None:
        connection = get_connection(self.database_path)

        try:
            connection.execute(
                """
                UPDATE loans
                SET returned = ?
                WHERE loan_id = ?
                """,
                (int(loan.returned), loan.loan_id)
            )

            connection.commit()
        finally:
            connection.close()

    def get(self, loan_id: str) -> Optional[Loan]:
        connection = get_connection(self.database_path)

        row = connection.execute(
            """
            SELECT
                loans.loan_id,
                loans.borrower_name,
                loans.due_date,
                loans.returned,
                copies.copy_id,
                copies.is_available,
                books.isbn,
                books.title,
                books.author
            FROM loans
            JOIN copies ON loans.copy_id = copies.copy_id
            JOIN books ON copies.isbn = books.isbn
            WHERE loans.loan_id = ?
            """,
            (loan_id,)
        ).fetchone()

        connection.close()

        if row is None:
            return None

        book = Book(
            title=row["title"],
            author=row["author"],
            isbn=row["isbn"]
        )

        copy = Copy(
            copy_id=row["copy_id"],
            book=book,
            is_available=bool(row["is_available"])
        )

        return Loan(
            loan_id=row["loan_id"],
            copy=copy,
            borrower_name=row["borrower_name"],
            due_date=date.fromisoformat(row["due_date"]),
            returned=bool(row["returned"])
        )

    def list(self) -> List[Loan]:
        connection = get_connection(self.database_path)

        rows = connection.execute(
            "SELECT loan_id FROM loans"
        ).fetchall()

        connection.close()

        return [
            loan
            for row in rows
            if (loan := self.get(row["loan_id"])) is not None
        ]


    def checkout_available_copy(
        self,
        isbn: str,
        borrower_name: str,
        due_date: date,
        loan_id: str
    ) -> Optional[Loan]:

        connection = get_connection(self.database_path)

        try:
            # Acquire write lock before checking availability
            connection.execute("BEGIN IMMEDIATE")

            row = connection.execute(
                """
                SELECT
                    copies.copy_id,
                    books.isbn,
                    books.title,
                    books.author
                FROM copies
                JOIN books ON copies.isbn = books.isbn
                WHERE copies.isbn = ?
                AND copies.is_available = 1
                LIMIT 1
                """,
                (isbn,)
            ).fetchone()

            if row is None:
                connection.rollback()
                return None

            # Mark the selected copy unavailable
            connection.execute(
                """
                UPDATE copies
                SET is_available = 0
                WHERE copy_id = ?
                """,
                (row["copy_id"],)
            )

            # Create the loan record
            connection.execute(
                """
                INSERT INTO loans
                (loan_id, copy_id, borrower_name, due_date, returned)
                VALUES (?, ?, ?, ?, 0)
                """,
                (
                    loan_id,
                    row["copy_id"],
                    borrower_name,
                    due_date.isoformat()
                )
            )

            connection.commit()

            book = Book(
                title=row["title"],
                author=row["author"],
                isbn=row["isbn"]
            )

            copy = Copy(
                copy_id=row["copy_id"],
                book=book,
                is_available=False
            )

            return Loan(
                loan_id=loan_id,
                copy=copy,
                borrower_name=borrower_name,
                due_date=due_date
            )

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()


    def return_loan(self, loan_id: str) -> Optional[Loan]:

        connection = get_connection(self.database_path)

        try:
            connection.execute("BEGIN IMMEDIATE")

            row = connection.execute(
                """
                SELECT
                    loans.loan_id,
                    loans.borrower_name,
                    loans.due_date,
                    loans.returned,
                    copies.copy_id,
                    books.isbn,
                    books.title,
                    books.author
                FROM loans
                JOIN copies ON loans.copy_id = copies.copy_id
                JOIN books ON copies.isbn = books.isbn
                WHERE loans.loan_id = ?
                """,
                (loan_id,)
            ).fetchone()

            if row is None:
                connection.rollback()
                return None

            if not row["returned"]:
                connection.execute(
                    "UPDATE loans SET returned = 1 WHERE loan_id = ?",
                    (loan_id,)
                )

                connection.execute(
                    "UPDATE copies SET is_available = 1 WHERE copy_id = ?",
                    (row["copy_id"],)
                )

            connection.commit()

            book = Book(
                title=row["title"],
                author=row["author"],
                isbn=row["isbn"]
            )

            copy = Copy(
                copy_id=row["copy_id"],
                book=book,
                is_available=True
            )

            return Loan(
                loan_id=row["loan_id"],
                copy=copy,
                borrower_name=row["borrower_name"],
                due_date=date.fromisoformat(row["due_date"]),
                returned=True
            )

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()


            