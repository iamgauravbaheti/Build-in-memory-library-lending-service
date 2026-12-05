# Library Lending Project

This is my Week 1 project. I made a small library lending program in Python. It can keep track of books, copies, and loans while the program is running.

When someone borrows a copy, the program marks it as unavailable and gives the loan a due date 14 days later. When it is returned, the copy becomes available again. I also added a way to find loans that are overdue for a date I choose.

The code is split into a few files:

- `models.py` has the book, copy, and loan data.
- `store.py` keeps the data in Python dictionaries.
- `library_service.py` handles borrowing, returns, and overdue loans.
- `tests/test_library_service.py` has the tests I wrote for these cases.

To run the tests, open a terminal in this folder and use:

```powershell
python -m pytest -v
```

If pytest is not installed, install it first with `python -m pip install pytest`.
