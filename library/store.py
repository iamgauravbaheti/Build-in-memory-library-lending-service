from typing import Dict, List, Optional

from .models import Book, Copy, Loan


class BookRepository:
    """Keep books and their physical copies in simple in-memory dictionaries."""

    def __init__(self) -> None:
        self._books: Dict[str, Book] = {}
        self._copies: Dict[str, Copy] = {}

    def add(self, book: Book) -> None:
        """Save a book, using its ISBN as the catalog key."""
        self._books[book.isbn] = book

    def get(self, isbn: str) -> Optional[Book]:
        """Find a book by ISBN, or return None when it is not in the catalog."""
        return self._books.get(isbn)

    def list(self) -> List[Book]:
        """Return all books currently in the catalog."""
        return list(self._books.values())

    def add_copy(self, copy: Copy) -> None:
        """Save one physical copy, using its copy ID as the key."""
        self._copies[copy.copy_id] = copy

    def copies_for(self, isbn: str) -> List[Copy]:
        """Return every physical copy that belongs to the given ISBN."""
        return [copy for copy in self._copies.values() if copy.book.isbn == isbn]


class LoanRepository:
    """Keep the library's loan records in memory, keyed by loan ID."""

    def __init__(self) -> None:
        self._loans: Dict[str, Loan] = {}

    def add(self, loan: Loan) -> None:
        """Save a loan record."""
        self._loans[loan.loan_id] = loan

    def get(self, loan_id: str) -> Optional[Loan]:
        """Find a loan by ID, or return None if it is not stored."""
        return self._loans.get(loan_id)

    def list(self) -> List[Loan]:
        """Return all loan records currently stored."""
        return list(self._loans.values())
