
import time

from fastapi.testclient import TestClient
from api.main import create_app


def test_import_600_books_with_duplicates():
    app = create_app(seed=False, storage="memory")
    client = TestClient(app)

    books = []

    # Generate 500 unique books
    for i in range(500):
        books.append({
            "title": f"Book {i}",
            "author": f"Author {i}",
            "isbn": f"PERF{i:04d}"
        })

    # Add 100 duplicate ISBNs
    for i in range(100):
        books.append({
            "title": f"Duplicate Book {i}",
            "author": f"Duplicate Author {i}",
            "isbn": f"PERF{i:04d}"
        })

    start_time = time.perf_counter()

    response = client.post(
        "/books/import",
        json={"books": books}
    )

    duration = time.perf_counter() - start_time

    assert response.status_code == 200
    
    assert response.json()["added"] == 500
    assert response.json()["skipped_duplicates"] == 100
    assert duration < 2.0
