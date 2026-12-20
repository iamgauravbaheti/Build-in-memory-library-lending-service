import os
from math import ceil

from database import initialize_database
from sqlite_store import SqliteBookRepository, SqliteLoanRepository

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from library.library_service import (
    BookNotFoundError,
    LibraryService,
    LoanAlreadyReturnedError,
    LoanNotFoundError,
    NoCopyAvailableError,
)
from library.models import Loan
from library.seed import seed_catalog
from library.store import BookRepository, LoanRepository


class CheckoutRequest(BaseModel):
    isbn: str = Field(min_length=1)
    borrower_name: str = Field(min_length=1, max_length=100)


def book_to_dict(book):
    return {
        "isbn": book.isbn,
        "title": book.title,
        "author": book.author,
    }


def loan_to_dict(loan: Loan):
    return {
        "loan_id": loan.loan_id,
        "isbn": loan.copy.book.isbn,
        "book_title": loan.copy.book.title,
        "copy_id": loan.copy.copy_id,
        "borrower_name": loan.borrower_name,
        "due_date": loan.due_date.isoformat(),
        "returned": loan.returned,
    }


def create_app(seed: bool = True, storage: str | None = None) -> FastAPI:

    storage = storage or os.getenv("SHELFSPACE_STORAGE", "memory")

    app = FastAPI(
        title="ShelfSpace Library API",
        description="A library lending service with ranked search.",
        version="3.0.0",
    )

    if storage == "sqlite":
        initialize_database()
        books = SqliteBookRepository()
        loans = SqliteLoanRepository()

    elif storage == "memory":
        books = BookRepository()
        loans = LoanRepository()

    else:
        raise ValueError(f"Unsupported storage type: {storage}")

    service = LibraryService(books, loans)

    if seed:
        seed_catalog(books)

    app.state.book_repository = books
    app.state.loan_repository = loans
    app.state.library_service = service

    @app.post("/checkout", status_code=201)
    def checkout_book(request: CheckoutRequest):
        try:
            return loan_to_dict(
                service.checkout(request.isbn, request.borrower_name)
            )
        except NoCopyAvailableError as error:
            raise HTTPException(status_code=409, detail=str(error)) from error
        except BookNotFoundError as error:
            raise HTTPException(status_code=404, detail=str(error)) from error

    @app.post("/return/{loan_id}")
    def return_book(loan_id: str):
        try:
            return loan_to_dict(service.return_copy(loan_id))
        except LoanNotFoundError as error:
            raise HTTPException(status_code=404, detail=str(error)) from error
        except LoanAlreadyReturnedError as error:
            raise HTTPException(status_code=409, detail=str(error)) from error

    @app.get("/books")
    def get_books(
        page: int = Query(default=1, ge=1),
        page_size: int = Query(default=10, ge=1, le=100),
    ):
        all_books = books.list()
        total = len(all_books)
        start = (page - 1) * page_size
        page_items = all_books[start:start + page_size]

        return {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": ceil(total / page_size) if total else 0,
            "items": [book_to_dict(book) for book in page_items],
        }

    @app.get("/books/search")
    def search_books(
        q: str = Query(
            min_length=1,
            description="Title or author search term"
        )
    ):
        results = service.search_books(q)

        return {
            "query": q,
            "count": len(results),
            "items": [book_to_dict(book) for book in results],
        }

    @app.get("/loans/{loan_id}")
    def get_loan(loan_id: str):
        loan = loans.get(loan_id)

        if loan is None:
            raise HTTPException(
                status_code=404,
                detail=f"No loan found for ID {loan_id!r}"
            )

        return loan_to_dict(loan)

    return app


app = create_app()