from dataclasses import dataclass
from datetime import date as _date
import json as _json
from pathlib import Path as _Path
import threading as _threading
import uuid as _uuid


_ALLOWED_CATEGORIES = ("Food", "Travel", "Shopping", "Other")
_DATA_FILE = _Path(__file__).resolve().parent.parent / "data" / "expenses.json"
_LOCK = _threading.Lock()


@dataclass
class Expense:
    id: str
    name: str
    amount: float
    category: str
    date: str


@dataclass
class CategorySummary:
    category: str
    total_amount: float
    count: int


def _load_expenses() -> list[Expense]:
    if not _DATA_FILE.exists():
        return []
    raw_text = _DATA_FILE.read_text(encoding="utf-8").strip()
    if not raw_text:
        return []
    items = _json.loads(raw_text)
    return [
        Expense(
            id=str(item["id"]),
            name=str(item["name"]),
            amount=float(item["amount"]),
            category=str(item["category"]),
            date=str(item["date"]),
        )
        for item in items
    ]


def _save_expenses(expenses: list[Expense]) -> None:
    _DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    payload = [
        {
            "id": exp.id,
            "name": exp.name,
            "amount": exp.amount,
            "category": exp.category,
            "date": exp.date,
        }
        for exp in expenses
    ]
    _DATA_FILE.write_text(_json.dumps(payload, indent=2), encoding="utf-8")


def _validate_expense_input(name: str, amount: float, category: str, date: str) -> Expense:
    clean_name = name.strip()
    if not clean_name:
        raise ValueError("Expense name cannot be empty.")

    numeric_amount = round(float(amount), 2)
    if numeric_amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    clean_category = category.strip()
    if clean_category not in _ALLOWED_CATEGORIES:
        raise ValueError(
            f"Invalid category '{clean_category}'. Allowed: {', '.join(_ALLOWED_CATEGORIES)}."
        )

    clean_date = date.strip()
    try:
        _date.fromisoformat(clean_date)
    except ValueError as exc:
        raise ValueError("Date must be a valid ISO date in YYYY-MM-DD format.") from exc

    return Expense(
        id=_uuid.uuid4().hex[:8],
        name=clean_name,
        amount=numeric_amount,
        category=clean_category,
        date=clean_date,
    )


class ExpenseService:
    @staticmethod
    def add_expense(name: str, amount: float, category: str, date: str) -> Expense:
        expense = _validate_expense_input(name, amount, category, date)
        with _LOCK:
            expenses = _load_expenses()
            expenses.append(expense)
            _save_expenses(expenses)
        return expense

    @staticmethod
    def get_expenses(category: str) -> list[Expense]:
        clean_category = category.strip()
        with _LOCK:
            expenses = _load_expenses()

        if clean_category and clean_category != "All":
            if clean_category not in _ALLOWED_CATEGORIES:
                raise ValueError(
                    f"Invalid category filter '{clean_category}'. Allowed: All, {', '.join(_ALLOWED_CATEGORIES)}."
                )
            expenses = [exp for exp in expenses if exp.category == clean_category]

        expenses.sort(key=lambda exp: exp.date, reverse=True)
        return expenses

    @staticmethod
    def delete_expense(expense_id: str) -> bool:
        target_id = expense_id.strip()
        if not target_id:
            raise ValueError("Expense ID cannot be empty.")

        with _LOCK:
            expenses = _load_expenses()
            remaining = [exp for exp in expenses if exp.id != target_id]
            if len(remaining) == len(expenses):
                return False
            _save_expenses(remaining)
        return True

    @staticmethod
    def calculate_total(category: str) -> float:
        expenses = ExpenseService.get_expenses(category)
        return round(sum(exp.amount for exp in expenses), 2)

    @staticmethod
    def get_category_summary() -> list[CategorySummary]:
        with _LOCK:
            expenses = _load_expenses()

        summaries: list[CategorySummary] = []
        for cat in _ALLOWED_CATEGORIES:
            matching = [exp for exp in expenses if exp.category == cat]
            summaries.append(
                CategorySummary(
                    category=cat,
                    total_amount=round(sum(exp.amount for exp in matching), 2),
                    count=len(matching),
                )
            )
        return summaries
