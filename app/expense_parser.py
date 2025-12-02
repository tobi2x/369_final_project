from datetime import datetime, timezone

VALID_CATEGORIES = {
    "Food & Dining",
    "Transport",
    "Utilities",
    "Shopping",
    "Entertainment",
    "Health",
    "Other"
}

def normalize_expense(item: dict, default_date: datetime):
    """Take one LLM item and return normalized values for DB insertion."""

    # Convert amount
    amount_raw = item.get("amount")
    if amount_raw is None:
        raise ValueError("Missing amount field")

    amount_cents = int(round(float(amount_raw) * 100))

    # Validate category
    category = item.get("category", "Other")
    if category not in VALID_CATEGORIES:
        category = "Other"

    merchant = item.get("merchant")
    description = item.get("description") or "Expense"

    return {
        "amount_cents": amount_cents,
        "currency": item.get("currency", "USD"),
        "category": category,
        "merchant": merchant,
        "description": description,
        "expense_date": default_date,
    }
