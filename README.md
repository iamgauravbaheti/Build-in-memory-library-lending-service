# Library lending service

A small Python library lending domain with dataclass models, in-memory repositories, and a service layer for checkout and returns.

## Module layout

- `library/models.py` — `Book`, `Copy`, and `Loan` dataclasses
- `library/store.py` — in-memory book/copy and loan repositories
- `library/library_service.py` — checkout and return rules and domain errors
- `tests/test_library_service.py` — service behavior tests

## Run the tests

Install pytest if needed, then run from this directory:

```powershell
python -m pip install pytest
python -m pytest -v
```
