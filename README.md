# Inventory and Sales Tracker

## Introduction

Inventory and Sales Tracker is a private, full-stack application for managing a product catalog, tracking stock changes, recording sales, and reviewing business performance. Each account's data is isolated. Stock is adjusted through recorded stock movements or sales, so inventory changes retain a history.

The backend is built with FastAPI, SQLAlchemy, and Pydantic. The Streamlit frontend communicates with the API and uses Plotly and Pandas for interactive reporting. PostgreSQL is the recommended database; SQLite can also be used by configuring a SQLite `DATABASE_URL`.

## Modules

### Backend

- `backend/main.py` creates the FastAPI application, registers API routes, and creates database tables at startup.
- `backend/config/` loads environment settings and configures the SQLAlchemy database connection.
- `backend/auth/` handles account registration, login, JWT authentication, profile access, and password changes.
- `backend/categories/` manages product categories.
- `backend/suppliers/` manages supplier records.
- `backend/products/` manages product details and catalog queries. New products start with zero stock.
- `backend/stock_movement/` records incoming, outgoing, and adjustment movements that change inventory.
- `backend/sales/` records sales and updates product stock.
- `backend/reports/` provides dashboard metrics and chart data.
- `backend/tests/` contains API and business-rule tests.

Each backend domain module contains its related models, schemas, routes, and service logic where applicable.

### Frontend

- `frontend/app.py` configures the Streamlit app, authentication flow, and page routing.
- `frontend/pages/` contains the dashboard, login, registration, profile, category, supplier, product, stock movement, and sales pages.
- `frontend/components/` contains shared navigation, headers, styling, reusable tables, authentication-session handling, and service feedback helpers.
- `frontend/services/` contains API client functions for authentication, categories, suppliers, products, stock movements, sales, and reports.

## Setup

### Requirements

- Python 3.10 or newer
- PostgreSQL (recommended), or SQLite

### Create a virtual environment and install dependencies

Run these commands from the project root in PowerShell:

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Configure the database and backend

For PostgreSQL, start the database server and create a database, for example:

```sql
CREATE DATABASE inventory_db;
```

Create `backend/.env` with the database connection and a private JWT signing key:

```dotenv
DATABASE_URL=postgresql://<username>:<password>@localhost:5432/DATABASE_NAME
SECRET_KEY=<replace-with-a-long-random-secret>
ALGORITHM=YOUR_ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES=YOUR_EXPIRING_TIME
```

The database itself must exist before startup. The backend creates its tables automatically when it starts.

To use SQLite instead, set `DATABASE_URL` in `backend/.env` to a SQLite URL, for example:

```dotenv
DATABASE_URL=sqlite:///./DATABASE_NAME
```

### Database migrations

Alembic uses the same `DATABASE_URL` as the backend through `backend/config/database.py`. Migration scripts are stored in `backend/migrations/`.

For a new database, apply the initial schema before starting the backend:

```powershell
python -m alembic upgrade head
```

If the database already has the application's tables from before Alembic was added, mark the existing schema as the initial migration baseline once:

```powershell
python -m alembic stamp head
```

`stamp` only records the current migration version; it does not alter tables or data. Use it only when the existing schema matches the initial migration.

When models change, create and review a migration, then apply it before restarting the backend:

```powershell
python -m alembic revision --autogenerate -m "Describe the schema change"
python -m alembic upgrade head
```

The backend's existing startup table-creation behavior is unchanged.

### Configure the frontend (optional)

The frontend connects to `http://127.0.0.1:8000` by default. To use a different backend address, set `BACKEND_CONNECTION` in `frontend/.env`:

```dotenv
BACKEND_CONNECTION=http://127.0.0.1:8000
```

### Run the application

Open two PowerShell terminals in the project root. Start the backend in the first:

```powershell
python -m uvicorn backend.main:app --reload
```

The API is available at `http://127.0.0.1:8000` and its interactive documentation at `http://127.0.0.1:8000/docs`.

Start the Streamlit frontend in the second terminal:

```powershell
streamlit run frontend/app.py
```

Open the frontend at `http://localhost:8501`.

## Tests

Install pytest if it is not already available:

```powershell
python -m pip install pytest
```

Run the backend tests from the project root:

```powershell
python -m pytest backend/tests -q
```
