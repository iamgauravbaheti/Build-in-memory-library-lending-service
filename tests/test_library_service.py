from datetime import date, timedelta

import pytest

from library import (
    Book, BookRepository, Copy, LibraryService, Loan, LoanAlreadyReturnedError,
    LoanNotFoundError, LoanRepository, NoCopyAvailableError,
)


def setup_service(copy_count=1):
    books = BookRepository()
    loans = LoanRepository()
    book = Book("The Left Hand of Darkness", "Ursula K. Le Guin", "9780441478125")
    books.add(book)
    copies = [Copy(f"copy-{n}", book) for n in range(copy_count)]
    for copy in copies:
        books.add_copy(copy)
    return LibraryService(books, loans), loans, copies


def test_checkout_creates_loan_and_marks_copy_unavailable():
    service, loans, copies = setup_service()
    loan = service.checkout("9780441478125", "Avery")

    assert loan.copy is copies[0]
    assert loan.borrower_name == "Avery"
    assert loan.due_date == date.today() + timedelta(days=14)
    assert loan.returned is False
    assert copies[0].is_available is False
    assert loans.get(loan.loan_id) is loan


def test_checkout_when_no_copies_are_available_raises_clear_error():
    service, _, copies = setup_service()
    service.checkout("9780441478125", "Avery")

    with pytest.raises(NoCopyAvailableError, match="No available copies"):
        service.checkout("9780441478125", "Sam")
    assert copies[0].is_available is False


def test_return_marks_loan_returned_and_copy_available():
    service, _, copies = setup_service()
    loan = service.checkout("9780441478125", "Avery")

    returned = service.return_copy(loan.loan_id)

    assert returned.returned is True
    assert copies[0].is_available is True


def test_returning_an_already_returned_loan_raises_clear_error():
    service, _, _ = setup_service()
    loan = service.checkout("9780441478125", "Avery")
    service.return_copy(loan.loan_id)

    with pytest.raises(LoanAlreadyReturnedError, match="already been returned"):
        service.return_copy(loan.loan_id)


def test_return_unknown_loan_raises_not_found_error():
    service, _, _ = setup_service()

    with pytest.raises(LoanNotFoundError, match="No loan found"):
        service.return_copy("missing")


def test_list_overdue_returns_only_unreturned_loans_past_due_date():
    service, loans, copies = setup_service()
    today = date(2026, 12, 6)
    overdue_loan = Loan("overdue", copies[0], "Avery", date(2026, 12, 5))
    due_today_loan = Loan("due-today", copies[0], "Sam", today)
    future_loan = Loan("future", copies[0], "Riley", date(2026, 12, 7))
    returned_overdue_loan = Loan(
        "returned-overdue", copies[0], "Jordan", date(2026, 12, 1), returned=True
    )
    for loan in (overdue_loan, due_today_loan, future_loan, returned_overdue_loan):
        loans.add(loan)

    assert service.list_overdue(today) == [overdue_loan]
