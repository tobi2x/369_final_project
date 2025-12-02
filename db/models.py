import uuid
from sqlalchemy import (
    Column, String, Text, Integer, Boolean,
    ForeignKey, DateTime
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .database import Base

# ------------------------
# User
# ------------------------
class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

# ------------------------
# Expense Input (raw text)
# ------------------------
class ExpenseInput(Base):
    __tablename__ = "expense_inputs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    raw_text = Column(Text, nullable=False)
    parsed_ok = Column(Boolean, default=False)
    llm_response = Column(JSONB, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", backref="expense_inputs")
    expenses = relationship("Expense", back_populates="input")

# ------------------------
# Expenses (parsed items)
# ------------------------
class Expense(Base):
    __tablename__ = "expenses"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    input_id = Column(UUID(as_uuid=True), ForeignKey("expense_inputs.id"), nullable=False)

    amount_cents = Column(Integer, nullable=False)
    currency = Column(String, default="USD")
    category = Column(String, nullable=False)
    merchant = Column(String, nullable=True)
    description = Column(Text, nullable=False)

    expense_date = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", backref="expenses")
    input = relationship("ExpenseInput", back_populates="expenses")
