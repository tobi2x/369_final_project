from collections import defaultdict
from uuid import UUID
from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone

from app.llm_client import parse_expenses_from_text, LLMParseError
from app.expense_parser import normalize_expense
from app.auth_utils import get_current_user
from db.database import get_db
from db.models import Expense, ExpenseInput


router = APIRouter(prefix="/expenses", tags=["Expenses"])


# ----- Request Schema -----
class UserExpenseStr(BaseModel):
    text: str


# ----- Response Schema (DB-backed) -----
class ExpenseResult(BaseModel):
    id: UUID
    amount_cents: int
    currency: str
    category: str
    merchant: str | None
    description: str
    expense_date: datetime

    model_config = {"from_attributes": True}



class NLResponse(BaseModel):
    input_id: str
    items: list[ExpenseResult]

class ExpenseInputResult(BaseModel):
    id: UUID
    raw_text: str
    parsed_ok: bool
    llm_response: dict | None
    created_at: datetime

    model_config = {"from_attributes": True}

# --------------------------------------------------------------
# PATCH /expenses/{expense_id}
# --------------------------------------------------------------

class ExpenseUpdate(BaseModel):
    amount_cents: int | None = None
    currency: str | None = None
    category: str | None = None
    merchant: str | None = None
    description: str | None = None
    expense_date: datetime | None = None






# ------------------------------------------------------------------
# POST /expenses/nl    → Parse natural language, save to DB
# ------------------------------------------------------------------

@router.post("/nl", response_model=NLResponse)
def add_expense(
    payload: UserExpenseStr,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):
    # --------------------------
    # 1. Create an expense_input row
    # --------------------------
    input_row = ExpenseInput(
        user_id=user.id,
        raw_text=payload.text,
        parsed_ok=False,
        created_at=datetime.now(timezone.utc)
    )

    db.add(input_row)
    db.commit()
    db.refresh(input_row)

    # --------------------------
    # 2. Call LLM
    # --------------------------
    try:
        llm_data = parse_expenses_from_text(payload.text)
    except LLMParseError as e:
        input_row.llm_response = {"error": str(e)}
        db.commit()
        raise HTTPException(status_code=500, detail=str(e))

    items = llm_data.get("items", [])
    expense_date = datetime.now(timezone.utc)

    created_items = []

    # --------------------------
    # 3. Normalize and save expenses
    # --------------------------
    for raw_item in items:
        parsed = normalize_expense(raw_item, expense_date)

        expense = Expense(
            user_id=user.id,
            input_id=input_row.id,
            **parsed
        )

        db.add(expense)
        created_items.append(expense)

    # --------------------------
    # 4. Finalize stored input
    # --------------------------
    input_row.parsed_ok = True
    input_row.llm_response = llm_data

    db.commit()

    return NLResponse(
        input_id=str(input_row.id),
        items=created_items,
    )

@router.get("", response_model=list[ExpenseResult])
def list_expenses(
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
    from_date: datetime | None = Query(None),
    to_date: datetime | None = Query(None),
):
    """
    Return all expenses for the authenticated user.
    Defaults to the last 4 weeks unless date filters are provided.
    """

    # Default date range = last 4 weeks
    if to_date is None:
        to_date = datetime.now(timezone.utc)

    if from_date is None:
        from_date = to_date - timedelta(weeks=4)

    # Query database
    expenses = (
        db.query(Expense)
        .filter(Expense.user_id == user.id)
        .filter(Expense.expense_date >= from_date)
        .filter(Expense.expense_date <= to_date)
        .order_by(Expense.expense_date.desc())
        .all()
    )

    return expenses

@router.get("/categories", response_model=list[str])
def get_categories(
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):
    categories = (
        db.query(Expense.category)
        .filter(Expense.user_id == user.id)
        .distinct()
        .all()
    )

    return [row[0] for row in categories]

@router.get("/summary")
def expense_summary(
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
    from_date: datetime | None = Query(None),
    to_date: datetime | None = Query(None)
):
    # Default range = last 4 weeks
    if to_date is None:
        to_date = datetime.now(timezone.utc)

    if from_date is None:
        from_date = to_date - timedelta(weeks=4)

    # Fetch expenses in date range
    expenses = (
        db.query(Expense)
        .filter(Expense.user_id == user.id)
        .filter(Expense.expense_date >= from_date)
        .filter(Expense.expense_date <= to_date)
        .all()
    )

    total_spent = sum(e.amount_cents for e in expenses)
    by_category = defaultdict(int)

    for e in expenses:
        by_category[e.category] += e.amount_cents

    return {
        "total_spent": total_spent,
        "by_category": dict(by_category),
        "count": len(expenses),
        "from_date": from_date,
        "to_date": to_date,
    }


@router.get("/inputs", response_model=list[ExpenseInputResult])
def list_expense_inputs(
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    inputs = (
        db.query(ExpenseInput)
        .filter(ExpenseInput.user_id == user.id)
        .order_by(ExpenseInput.created_at.desc())
        .all()
    )
    return inputs

@router.get("/monthly")
def expenses_monthly(
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):
    rows = (
        db.query(Expense)
        .filter(Expense.user_id == user.id)
        .all()
    )

    monthly_totals = {}

    for e in rows:
        key = e.expense_date.strftime("%Y-%m")  # e.g. 2025-12
        monthly_totals[key] = monthly_totals.get(key, 0) + e.amount_cents

    # Sort by month descending
    monthly_totals = dict(sorted(monthly_totals.items(), reverse=True))

    return monthly_totals

@router.patch("/{expense_id}", response_model=ExpenseResult)
def update_expense(
    expense_id: UUID,
    payload: ExpenseUpdate,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    expense = (
        db.query(Expense)
        .filter(Expense.id == expense_id, Expense.user_id == user.id)
        .first()
    )

    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found")

    # Apply partial updates
    for key, value in payload.dict(exclude_unset=True).items():
        setattr(expense, key, value)

    db.commit()
    db.refresh(expense)

    return expense


# --------------------------------------------------------------
# GET /expenses/{expense_id}
# --------------------------------------------------------------

@router.get("/{expense_id}", response_model=ExpenseResult)
def get_expense(
    expense_id: UUID,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):
    expense = (
        db.query(Expense)
        .filter(Expense.id == expense_id, Expense.user_id == user.id)
        .first()
    )

    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found")

    return expense



# --------------------------------------------------------------
# DELETE /expenses/{expense_id}
# --------------------------------------------------------------

@router.delete("/{expense_id}")
def delete_expense(
    expense_id: UUID,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    expense = (
        db.query(Expense)
        .filter(Expense.id == expense_id, Expense.user_id == user.id)
        .first()
    )

    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found")

    db.delete(expense)
    db.commit()

    return {"status": "deleted", "id": str(expense_id)}
