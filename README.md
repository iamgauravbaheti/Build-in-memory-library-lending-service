# ShelfSpace – Library Lending Service (Week 2)

A small in-memory library lending service built with Python. Week 2 exposes the existing service through a FastAPI REST API and adds relevance-ranked book search and pagination.

## Features

- Checkout and return books through HTTP endpoints.
- Domain exceptions are translated into HTTP status codes at the API layer.
- Search ranks exact title matches (+10), partial title matches (+5), and author matches (+3), using case-insensitive substring matching.
- Search results are sorted by score (highest first) and limited to 10.
- `GET /books` supports pagination.
- Separate service unit tests and API-level tests.
- Demo catalog seeded with 25 books and two physical copies of each.

## Setup

Python 3.10+ is recommended.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run the API

From the repository root:

```bash
uvicorn api.main:app --reload
```

Open the interactive API documentation at `http://127.0.0.1:8000/docs`.

> Storage is intentionally in memory. Restarting the application resets the catalog, copy availability, and loans.

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/checkout` | Borrow an available copy |
| `POST` | `/return/{loan_id}` | Return a borrowed copy |
| `GET` | `/books` | List books with pagination |
| `GET` | `/books/search?q=python` | Search books by title or author |
| `GET` | `/loans/{loan_id}` | Retrieve a loan |

### Example requests

Checkout:

```bash
curl -X POST http://127.0.0.1:8000/checkout \
  -H "Content-Type: application/json" \
  -d '{"isbn":"9780000000001","borrower_name":"Avery"}'
```

Search:

```bash
curl "http://127.0.0.1:8000/books/search?q=python"
```

Paginated books:

```bash
curl "http://127.0.0.1:8000/books?page=1&page_size=10"
```

Return a loan (replace the ID with the `loan_id` returned by checkout):

```bash
curl -X POST http://127.0.0.1:8000/return/YOUR_LOAN_ID
```

Get a loan:

```bash
curl "http://127.0.0.1:8000/loans/YOUR_LOAN_ID"
```

### Error responses

- `404 Not Found`: unknown ISBN or loan ID.
- `409 Conflict`: no available copies, or the loan was already returned.
- `422 Unprocessable Entity`: invalid request body or query parameters.

## Search scoring

For each book, the query is normalized with `casefold()`:

- Exact title match: **+10**.
- Title contains query (but is not an exact match): **+5**.
- Author contains query: **+3**.

The title and author scores are additive. Results with a score above zero are sorted using `sorted(..., key=..., reverse=True)` and the top 10 are returned. Ties preserve the catalog's insertion order.

## Run tests

```bash
python -m pytest -v
```

- `tests/test_library_service.py` contains service-level unit tests.
- `tests/test_api.py` contains HTTP API tests using FastAPI's `TestClient`.

## Project structure

```text
.
├── api/
│   ├── __init__.py
│   └── main.py
├── library/
│   ├── __init__.py
│   ├── library_service.py
│   ├── models.py
│   ├── seed.py
│   └── store.py
├── tests/
│   ├── test_api.py
│   └── test_library_service.py
├── requirements.txt
└── README.md
```
