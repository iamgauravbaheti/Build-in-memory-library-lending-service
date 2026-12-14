import pytest
from fastapi.testclient import TestClient
from api.main import create_app


@pytest.fixture
def client():
    return TestClient(create_app(seed=True))


def test_checkout_success(client):
    response = client.post("/checkout", json={"isbn": "9780000000002", "borrower_name": "Avery"})
    assert response.status_code == 201
    body = response.json()
    assert body["book_title"] == "Python Programming"
    assert body["borrower_name"] == "Avery"
    assert body["returned"] is False


def test_checkout_with_no_available_copies_returns_409(client):
    for borrower in ("Avery", "Sam"):
        response = client.post("/checkout", json={"isbn": "9780000000001", "borrower_name": borrower})
        assert response.status_code == 201
    response = client.post("/checkout", json={"isbn": "9780000000001", "borrower_name": "Riley"})
    assert response.status_code == 409
    assert "No available copies" in response.json()["detail"]


def test_unknown_loan_returns_404(client):
    response = client.get("/loans/not-a-real-loan")
    assert response.status_code == 404
    assert "No loan found" in response.json()["detail"]


def test_search_orders_exact_title_before_partial_title(client):
    response = client.get("/books/search", params={"q": "python"})
    assert response.status_code == 200
    titles = [book["title"] for book in response.json()["items"]]
    assert titles[0] == "Python"
    assert titles.index("Python Programming") > titles.index("Python")
    assert "Learning Python" in titles


def test_common_search_word_returns_multiple_sensible_matches(client):
    response = client.get("/books/search", params={"q": "learning"})
    assert response.status_code == 200
    titles = [book["title"] for book in response.json()["items"]]
    assert len(titles) >= 2
    assert titles[0] == "Learning Python"


def test_books_pagination_has_correct_page_boundaries(client):
    first = client.get("/books", params={"page": 1, "page_size": 10})
    second = client.get("/books", params={"page": 2, "page_size": 10})
    third = client.get("/books", params={"page": 3, "page_size": 10})
    assert first.status_code == second.status_code == third.status_code == 200
    assert len(first.json()["items"]) == 10
    assert len(second.json()["items"]) == 10
    assert len(third.json()["items"]) == 5
    first_isbns = {book["isbn"] for book in first.json()["items"]}
    second_isbns = {book["isbn"] for book in second.json()["items"]}
    assert first_isbns.isdisjoint(second_isbns)
    assert first.json()["total"] == 25


def test_return_endpoint_closes_loan(client):
    checkout = client.post("/checkout", json={"isbn": "9780000000001", "borrower_name": "Avery"})
    loan_id = checkout.json()["loan_id"]
    returned = client.post(f"/return/{loan_id}")
    assert returned.status_code == 200
    assert returned.json()["returned"] is True
