
# ShelfSpace Deployment Guide

## 1. Requirements

- Python 3.11 or later
- pip
- Git

## 2. Clone the Repository

```bash
git clone https://github.com/iamgauravbaheti/Build-in-memory-library-lending-service.git
cd Build-in-memory-library-lending-service
```

## 3. Create and Activate Virtual Environment

Windows:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## 4. Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 5. Environment Variables

| Variable | Description | Default |
|---|---|---|
| SHELFSPACE_STORAGE | Storage backend: memory or sqlite | memory |
| SHELFSPACE_DB_PATH | SQLite database file path | shelfspace.db |

Example for PowerShell:

```powershell
$env:SHELFSPACE_STORAGE="sqlite"
$env:SHELFSPACE_DB_PATH="shelfspace.db"
```

## 6. Database Initialization

For SQLite storage, initialize the database:

```bash
python database.py
```

This creates the required tables and indexes.

## 7. Run the Application

```bash
python -m uvicorn api.main:app --host 0.0.0.0 --port 8000
```

API documentation:

http://127.0.0.1:8000/docs

Health check:

http://127.0.0.1:8000/health

## 8. Run Tests

```bash
python -m pytest -v
```

## 9. Continuous Integration

GitHub Actions automatically:

1. Checks out the repository.
2. Sets up Python 3.11.
3. Installs dependencies.
4. Runs the complete pytest suite.

The workflow runs on every push and pull request.
