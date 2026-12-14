from typing import Dict, List, Optional

from .models import Book, Copy, Loan


class BookRepository:
    """Keep books and their physical copies in simple in-memory dictionaries."""
    def __init__(self) -> None:
        self._books: Dict[str, Book] = {}
        self._copies: Dict[str, Copy] = {}

    def add(self, book: Book) -> None:
        self._books[book.isbn] = book

    def get(self, isbn: str) -> Optional[Book]:
        return self._books.get(isbn)

    def list(self) -> List[Book]:
        return list(self._books.values())

    def add_copy(self, copy: Copy) -> None:
        self._copies[copy.copy_id] = copy

    def copies_for(self, isbn: str) -> List[Copy]:
        return [copy for copy in self._copies.values() if copy.book.isbn == isbn]


class LoanRepository:
    """Keep the library's loan records in memory, keyed by loan ID."""
    def __init__(self) -> None:
        self._loans: Dict[str, Loan] = {}

    def add(self, loan: Loan) -> None:
        self._loans[loan.loan_id] = loan

    def get(self, loan_id: str) -> Optional[Loan]:
        return self._loans.get(loan_id)

    def list(self) -> List[Loan]:
        return list(self._loans.values())
