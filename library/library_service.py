from collections import OrderedDict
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

        # LRU search cache
        self._search_cache = OrderedDict()
        self._cache_max_size = 100

        # Cache statistics
        self.cache_hits = 0
        self.cache_misses = 0

    def _invalidate_search_cache(self):
        """Clear cached search results after library data changes."""
        self._search_cache.clear()

    def checkout(self, isbn: str, borrower_name: str) -> Loan:
        book = self.book_repository.get(isbn)

        if book is None:
            raise BookNotFoundError(f"No book found for ISBN {isbn!r}")

        # Use atomic checkout when SQLite repository is configured
        if hasattr(self.loan_repository, "checkout_available_copy"):
            loan = self.loan_repository.checkout_available_copy(
                isbn=isbn,
                borrower_name=borrower_name,
                due_date=date.today() + timedelta(days=14),
                loan_id=str(uuid4())
            )

            if loan is None:
                raise NoCopyAvailableError(
                    f"No available copies for ISBN {isbn!r}"
                )

            self._invalidate_search_cache()
            return loan

        # Original in-memory checkout logic
        copy = next(
            (
                candidate
                for candidate in self.book_repository.copies_for(isbn)
                if candidate.is_available
            ),
            None,
        )

        if copy is None:
            raise NoCopyAvailableError(f"No available copies for ISBN {isbn!r}")

        copy.is_available = False

        loan = Loan(
            loan_id=str(uuid4()),
            copy=copy,
            borrower_name=borrower_name,
            due_date=date.today() + timedelta(days=14),
        )

        self.loan_repository.add(loan)

        self._invalidate_search_cache()
        return loan

    def return_copy(self, loan_id: str) -> Loan:

        # SQLite return
        if hasattr(self.loan_repository, "return_loan"):
            existing_loan = self.loan_repository.get(loan_id)

            if existing_loan is None:
                raise LoanNotFoundError(
                    f"No loan found for ID {loan_id!r}"
                )

            if existing_loan.returned:
                raise LoanAlreadyReturnedError(
                    f"Loan {loan_id!r} has already been returned"
                )

            loan = self.loan_repository.return_loan(loan_id)

            self._invalidate_search_cache()
            return loan

        # Original in-memory return
        loan = self.loan_repository.get(loan_id)

        if loan is None:
            raise LoanNotFoundError(f"No loan found for ID {loan_id!r}")

        if loan.returned:
            raise LoanAlreadyReturnedError(
                f"Loan {loan_id!r} has already been returned"
            )

        loan.returned = True
        loan.copy.is_available = True

        self._invalidate_search_cache()
        return loan

    def list_overdue(self, today: date) -> list[Loan]:
        """Return all active loans whose due date has passed."""
        return [
            loan
            for loan in self.loan_repository.list()
            if not loan.returned and loan.due_date < today
        ]

    @staticmethod
    def _search_score(book: Book, query: str) -> int:
        """Calculate how relevant a book is to the search query."""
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
        """Return matching books using an LRU cache."""

        if not query or not query.strip():
            return []

        normalized_query = query.strip().casefold()

        # Check whether results are already cached
        if normalized_query in self._search_cache:
            self.cache_hits += 1

            # Move recently used query to the end
            self._search_cache.move_to_end(normalized_query)

            return list(self._search_cache[normalized_query])

        # Cache miss: search the repository
        self.cache_misses += 1

        scored_books = [
            (book, self._search_score(book, normalized_query))
            for book in self.book_repository.list()
        ]

        matches = [
            (book, score)
            for book, score in scored_books
            if score > 0
        ]

        ranked = sorted(
            matches,
            key=lambda item: item[1],
            reverse=True
        )

        results = [
            book for book, _score in ranked[:10]
        ]

        # Store results in cache
        self._search_cache[normalized_query] = results
        self._search_cache.move_to_end(normalized_query)

        # Remove least recently used item if cache is full
        if len(self._search_cache) > self._cache_max_size:
            self._search_cache.popitem(last=False)

        return list(results)