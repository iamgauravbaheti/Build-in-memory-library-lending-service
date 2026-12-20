from concurrent.futures import ThreadPoolExecutor
import pytest

from database import initialize_database
from library.library_service import LibraryService, NoCopyAvailableError
from library.models import Book, Copy
from sqlite_store import SqliteBookRepository, SqliteLoanRepository


def create_test_service(database_path):
    initialize_database(database_path)

    books = SqliteBookRepository(database_path)
    loans = SqliteLoanRepository(database_path)

    book = Book(
        title="Python Programming",
        author="John Smith",
        isbn="12345"
    )

    books.add(book)
    books.add_copy(Copy("copy-1", book))

    return LibraryService(books, loans)


def test_sqlite_sold_out_integration(tmp_path):
    database_path = tmp_path / "library.db"

    service = create_test_service(database_path)

    # First borrower successfully checks out the only copy
    loan = service.checkout("12345", "Avery")

    assert loan is not None

    # Second borrower should receive a clear failure
    with pytest.raises(NoCopyAvailableError):
        service.checkout("12345", "Sam")

def test_concurrent_checkout_only_one_user_succeeds(tmp_path):
    database_path = tmp_path / "concurrent.db"

    service1 = create_test_service(database_path)

    # Create a second independent service using the same database
    books2 = SqliteBookRepository(database_path)
    loans2 = SqliteLoanRepository(database_path)
    service2 = LibraryService(books2, loans2)

    def checkout(service, borrower):
        try:
            return service.checkout("12345", borrower)
        except NoCopyAvailableError:
            return None

    # Two users attempt checkout simultaneously
    with ThreadPoolExecutor(max_workers=2) as executor:
        future1 = executor.submit(checkout, service1, "Avery")
        future2 = executor.submit(checkout, service2, "Sam")

        results = [future1.result(), future2.result()]

    successful_checkouts = [
        result for result in results if result is not None
    ]

    failed_checkouts = [
        result for result in results if result is None
    ]

    assert len(successful_checkouts) == 1
    assert len(failed_checkouts) == 1