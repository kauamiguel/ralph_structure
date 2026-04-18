"""Sanity checks that domain models map to expected tables and constraints."""

from app.models import Base, Expense, Label, User


def test_models_register_expected_tables() -> None:
    tables = Base.metadata.tables
    assert set(tables) == {"users", "labels", "expenses"}


def test_user_email_is_unique() -> None:
    assert User.__table__.c.email.unique is True


def test_label_has_per_user_name_uniqueness() -> None:
    names = {c.name for c in Label.__table__.constraints}
    assert "uq_labels_user_name" in names


def test_expense_has_user_occurred_composite_index() -> None:
    names = {idx.name for idx in Expense.__table__.indexes}
    assert "ix_expenses_user_occurred" in names
