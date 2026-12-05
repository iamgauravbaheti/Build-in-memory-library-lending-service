from datetime import date, timedelta
from uuid import uuid4

from .models import Loan


class NoCopyAvailableError(Exception):
    """Raised when a book has no copies available to borrow."""


class LoanNotFoundError(Exception):
    """Raised when a requested loan ID cannot be found."""


class LoanAlreadyReturnedError(Exception):
    """Raised when someone tries to return a loan that is already closed."""


class BookNotFoundError(Exception):
    """Raised when the requested ISBN is not in the catalog."""


class LibraryService:
    """Apply the borrowing rules using the supplied repository objects."""

    def __init__(self, book_repository, loan_repository) -> None:
        self.book_repository = book_repository
        self.loan_repository = loan_repository

    def checkout(self, isbn: str, borrower_name: str) -> Loan:
        """Borrow an available copy and create a loan due in 14 days."""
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
            loan_id=str(uuid4()),
            copy=copy,
            borrower_name=borrower_name,
            due_date=date.today() + timedelta(days=14),
        )
        self.loan_repository.add(loan)
        return loan

    def return_copy(self, loan_id: str) -> Loan:
        """Close an active loan and make its copy available again."""
        loan = self.loan_repository.get(loan_id)
        if loan is None:
            raise LoanNotFoundError(f"No loan found for ID {loan_id!r}")
        if loan.returned:
            raise LoanAlreadyReturnedError(f"Loan {loan_id!r} has already been returned")

        loan.returned = True
        loan.copy.is_available = True
        return loan

    def list_overdue(self, today: date) -> list[Loan]:
        """List unreturned loans whose due date is before the supplied date."""
        return [
            loan
            for loan in self.loan_repository.list()
            if not loan.returned and loan.due_date < today
        ]
