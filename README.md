# ShelfSpace – Library Lending Service

A Python-based library lending service built with **FastAPI, SQLite, and an in-memory LRU cache**.

The project provides a REST API for managing books, physical copies, and loans. It supports persistent storage, relevance-ranked book search, caching, and concurrency-safe checkout operations.

## Features

### Core Library Operations
- Checkout available book copies.
- Return borrowed books.
- Track loan details and due dates.
- Identify overdue loans.
- Seed the catalog with 25 books and two physical copies of each.

### REST API
- Built using FastAPI.
- HTTP error handling for invalid requests and unavailable copies.
- Search books by title and author.
- Relevance-ranked search results.
- Pagination for book listings.
- Interactive API documentation through Swagger UI.

### SQLite Persistence
- Stores books, copies, and loans in SQLite.
- Automatically creates database tables during initialization.
- Preserves book availability and loan records across application restarts.
- Supports switching between in-memory and SQLite storage using an environment variable.

### LRU Search Cache
- Uses Python's `OrderedDict` to implement an LRU cache.
- Maximum cache capacity: 100 search queries.
- Repeated identical searches use cached results.
- Least recently used entries are removed when the cache reaches capacity.
- Cache is invalidated after successful checkout and return operations.
- Tracks cache hits and misses internally.

### Concurrency Safety
- Uses SQLite `BEGIN IMMEDIATE` transactions to serialize checkout operations.
- Uses database locking and a busy timeout.
- A partial unique index prevents multiple active loans for the same physical copy.
- Ensures that concurrent checkout requests cannot borrow the same copy simultaneously.

## Technology Stack

- Python
- FastAPI
- SQLite
- Pytest
- OrderedDict
- Uvicorn

## Setup

Python 3.10+ is recommended.

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the API

From the repository root:

```bash
python -m uvicorn api.main:app --reload
```

Open Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

## Configure Storage

The application supports two storage options.

### 1. In-memory storage (default)

```powershell
$env:SHELFSPACE_STORAGE="memory"
python -m uvicorn api.main:app --reload
```

Data is stored in memory and resets when the application restarts.

### 2. SQLite storage

```powershell
$env:SHELFSPACE_STORAGE="sqlite"
python -m uvicorn api.main:app --reload
```

SQLite stores the library data persistently in `shelfspace.db`.

To use a custom database file:

```powershell
$env:SHELFSPACE_DB_PATH="my_library.db"
$env:SHELFSPACE_STORAGE="sqlite"
python -m uvicorn api.main:app --reload
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/checkout` | Borrow an available book copy |
| `POST` | `/return/{loan_id}` | Return a borrowed book |
| `GET` | `/books` | List books with pagination |
| `GET` | `/books/search?q=python` | Search books by title or author |
| `GET` | `/loans/{loan_id}` | Retrieve loan details |

### Example Requests

Checkout a book:

```bash
curl -X POST http://127.0.0.1:8000/checkout \
  -H "Content-Type: application/json" \
  -d '{"isbn":"9780000000001","borrower_name":"Avery"}'
```

Search for books:

```bash
curl "http://127.0.0.1:8000/books/search?q=python"
```

List books with pagination:

```bash
curl "http://127.0.0.1:8000/books?page=1&page_size=10"
```

Return a book:

```bash
curl -X POST http://127.0.0.1:8000/return/YOUR_LOAN_ID
```

Retrieve a loan:

```bash
curl "http://127.0.0.1:8000/loans/YOUR_LOAN_ID"
```

## Search Ranking

Search results are ranked based on relevance:

- Exact title match: **+10 points**
- Partial title match: **+5 points**
- Author match: **+3 points**

Searches are case-insensitive, and the top 10 matching books are returned.

The LRU cache stores search results to reduce repeated repository/database queries.

## Testing

Run the complete test suite:

```bash
python -m pytest -v
```

The test suite covers:

- Library service functionality.
- REST API endpoints.
- Search ranking and pagination.
- LRU cache hits, misses, and eviction.
- Cache invalidation after checkout and return.
- SQLite persistence and integration.
- Concurrent checkout safety.
- Sold-out book scenarios.

**Latest test result: 20 passed.**

## Project Structure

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
│   ├── test_library_service.py
│   ├── test_search_cache.py
│   └── test_sqlite_integration.py
├── database.py
├── sqlite_store.py
├── requirements.txt
└── README.md
```

## Learning Outcomes

Through this project, I worked with:

- Designing a layered Python application.
- Building REST APIs using FastAPI.
- Implementing repository patterns.
- Integrating SQLite for persistent storage.
- Implementing an LRU caching mechanism.
- Managing database transactions.
- Handling concurrent operations safely.
- Writing unit, API, and integration tests.