# Expense Tracker

A small expense tracking dashboard with a browser based frontend and a Python service. The interface is designed to add expenses, browse and filter them by category, and view totals and category summaries.

## Features

- Record an expense name, amount, category, and date.
- Use the Food, Travel, Shopping, and Other categories.
- Filter expenses by category or view all expenses.
- Calculate overall and per category totals and counts.
- Delete an expense by its ID through the Python service.
- Store expense data in `data/expenses.json` when the service writes data.

## Project layout

- `frontend/` — Vite based browser interface and styles.
- `backend/expense_service.py` — Python expense validation, storage, filtering, deletion, and summary logic.
- `backend/pyproject.toml` — Python project metadata.

## Requirements

- Node.js and npm for the frontend.
- Python 3.10 or newer for the backend.
- The Graftcode runtime/integration used by this project to connect the browser interface to its Python backend.

## Start the frontend

```bash
cd frontend
npm install
npm run dev
```

Vite is configured to use port `5173`. The browser interface expects the Graftcode integration to be available for its backend connection.

## Backend data

The Python service has no third party package dependencies. Its `ExpenseService` class provides methods to add, list, delete, and summarize expenses. Expense records are saved to `data/expenses.json` in the project root when the service is invoked in a configured runtime. The data file is generated locally and is not included in this repository.

## Current project status

The HTML page references `frontend/src/main.js` as its JavaScript entry point, but that file is not present in this repository yet. The frontend needs that entry point and its Graftcode connection code before the dashboard can run end to end.
