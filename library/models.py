from dataclasses import dataclass
from datetime import date


@dataclass
class Book:
    """Basic details used to identify a book in the catalog."""

    title: str
    author: str
    isbn: str


@dataclass
class Copy:
    """One physical copy of a book and whether it can be borrowed."""

    copy_id: str
    book: Book
    is_available: bool = True


@dataclass
class Loan:
    """A record of a copy borrowed by someone."""

    loan_id: str
    copy: Copy
    borrower_name: str
    due_date: date
    returned: bool = False
