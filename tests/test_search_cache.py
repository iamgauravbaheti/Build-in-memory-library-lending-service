

from library.library_service import LibraryService
from library.models import Book
from library.store import BookRepository, LoanRepository


class CountingBookRepository(BookRepository):
    """Book repository that counts how many times list() is called."""

    def __init__(self):
        super().__init__()
        self.list_calls = 0

    def list(self):
        self.list_calls += 1
        return super().list()


def test_repeated_search_uses_cache():
    books = CountingBookRepository()
    loans = LoanRepository()

    books.add(Book(
        title="Python Programming",
        author="John Smith",
        isbn="12345"
    ))

    service = LibraryService(books, loans)

    # First search: repository should be queried
    first_result = service.search_books("Python")

    # Second search: cached result should be returned
    second_result = service.search_books("Python")

    assert first_result == second_result

    # Repository should only be queried once
    assert books.list_calls == 1

    # Verify cache statistics
    assert service.cache_hits == 1
    assert service.cache_misses == 1

def test_search_cache_has_maximum_size():
    books = CountingBookRepository()
    loans = LoanRepository()

    service = LibraryService(books, loans)

    # Perform 101 different searches
    for i in range(101):
        service.search_books(f"query-{i}")

    # Cache should contain only 100 entries
    assert len(service._search_cache) == 100

    # The oldest query should have been removed
    assert "query-0" not in service._search_cache

    # The newest query should still exist
    assert "query-100" in service._search_cache

from datetime import date, timedelta

from library.models import Copy


def test_checkout_invalidates_search_cache():
    books = CountingBookRepository()
    loans = LoanRepository()

    book = Book("Python Programming", "John Smith", "12345")
    books.add(book)
    books.add_copy(Copy("copy-1", book))

    service = LibraryService(books, loans)

    service.search_books("Python")
    service.search_books("Python")

    assert service.cache_hits == 1

    service.checkout("12345", "Gaurav")

    assert len(service._search_cache) == 0

    service.search_books("Python")

    assert service.cache_misses == 2


def test_return_invalidates_search_cache():
    books = CountingBookRepository()
    loans = LoanRepository()

    book = Book("Python Programming", "John Smith", "12345")
    books.add(book)
    books.add_copy(Copy("copy-1", book))

    service = LibraryService(books, loans)

    loan = service.checkout("12345", "Gaurav")

    service.search_books("Python")
    service.search_books("Python")

    assert service.cache_hits == 1

    service.return_copy(loan.loan_id)

    assert len(service._search_cache) == 0

    service.search_books("Python")

    assert service.cache_misses == 2