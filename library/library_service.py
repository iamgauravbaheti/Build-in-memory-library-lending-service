from datetime import date, timedelta
from uuid import uuid4

from .models import Book, Loan


class NoCopyAvailableError(Exception):
    """Raised when a book has no copies available to borrow."""


class LoanNotFoundError(Exception):
    """Raised when a requested loan ID cannot be found."""


class LoanAlreadyReturnedError(Exception):
    """Raised when someone tries to return a loan that is already closed."""


class BookNotFoundError(Exception):
    """Raised when the requested ISBN is not in the catalog."""


class LibraryService:
    """Apply borrowing and search rules using supplied repository objects."""
    def __init__(self, book_repository, loan_repository) -> None:
        self.book_repository = book_repository
        self.loan_repository = loan_repository

    def checkout(self, isbn: str, borrower_name: str) -> Loan:
        book = self.book_repository.get(isbn)
        if book is None:
            raise BookNotFoundError(f"No book found for ISBN {isbn!r}")
        copy = next(
            (candidate for candidate in self.book_repository.copies_for(isbn) if candidate.is_available),
            None,
        )
        if copy is None:
            raise NoCopyAvailableError(f"No available copies for ISBN {isbn!r}")
        copy.is_available = False
        loan = Loan(
            loan_id=str(uuid4()), copy=copy, borrower_name=borrower_name,
            due_date=date.today() + timedelta(days=14),
        )
        self.loan_repository.add(loan)
        return loan

    def return_copy(self, loan_id: str) -> Loan:
        loan = self.loan_repository.get(loan_id)
        if loan is None:
            raise LoanNotFoundError(f"No loan found for ID {loan_id!r}")
        if loan.returned:
            raise LoanAlreadyReturnedError(f"Loan {loan_id!r} has already been returned")
        loan.returned = True
        loan.copy.is_available = True
        return loan

    def list_overdue(self, today: date) -> list[Loan]:
        return [
            loan for loan in self.loan_repository.list()
            if not loan.returned and loan.due_date < today
        ]

    @staticmethod
    def _search_score(book: Book, query: str) -> int:
        """Score a book using case-insensitive substring matching."""
        normalized_query = query.strip().casefold()
        if not normalized_query:
            return 0
        title = book.title.casefold()
        author = book.author.casefold()
        score = 10 if title == normalized_query else 0
        if title != normalized_query and normalized_query in title:
            score += 5
        if normalized_query in author:
            score += 3
        return score

    def search_books(self, query: str) -> list[Book]:
        """Return matching books ordered by relevance, highest score first."""
        if not query or not query.strip():
            return []
        scored_books = [
            (book, self._search_score(book, query))
            for book in self.book_repository.list()
        ]
        matches = [(book, score) for book, score in scored_books if score > 0]
        ranked = sorted(matches, key=lambda item: item[1], reverse=True)
        return [book for book, _score in ranked[:10]]
