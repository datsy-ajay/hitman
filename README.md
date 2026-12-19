# Personal Expense Tracker Backend

Flask + SQLite (built-in `sqlite3`) REST API for tracking daily expenses.

## Structure

- `app/main.py` - Flask app and error handlers
- `app/routes/` - HTTP endpoints
- `app/services/` - business logic and parameterized SQL
- `app/database/` - SQLite connection (`EXPENSE_DB_PATH` overrides the default `expenses.db`)
- `app/models/` - Expense model
- `app/utils/` - input validation
- `tests/` - pytest suite

## Setup

```
pip install -r requirements.txt
python -m flask --app app.main run
```

## Endpoints

| Method | Path | Description |
| --- | --- | --- |
| POST | `/expenses` | Create (title, amount, category, date `YYYY-MM-DD`, optional description) |
| GET | `/expenses` | List; filters: `title` (search), `category`, `start_date`, `end_date` |
| GET | `/expenses/<id>` | Get one expense |
| PUT | `/expenses/<id>` | Update an expense |
| DELETE | `/expenses/<id>` | Delete an expense |
| GET | `/expenses/total` | Total of expenses (accepts the same filters) |
| GET | `/expenses/summary` | Category-wise totals (accepts the same filters) |

Status codes: 200, 201, 400 (validation/invalid ID), 404 (not found).

## Tests

```
python -m pytest
```
