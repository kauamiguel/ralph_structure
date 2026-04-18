"""Expense CRUD (scoped to current user)."""

from datetime import date, datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database import get_db
from app.models import Expense, Label, User
from app.schemas import ExpenseCreate, ExpenseResponse, ExpenseUpdate

router = APIRouter(prefix="/expenses", tags=["expenses"])


def _utc_day_start(d: date) -> datetime:
    return datetime(d.year, d.month, d.day, tzinfo=timezone.utc)


def _utc_day_end_exclusive(d: date) -> datetime:
    return _utc_day_start(d) + timedelta(days=1)


async def _assert_label_owned(
    label_id: int,
    current_user: User,
    db: AsyncSession,
) -> None:
    result = await db.execute(
        select(Label).where(Label.id == label_id, Label.user_id == current_user.id)
    )
    if result.scalar_one_or_none() is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid label for this user",
        )


async def _get_owned_expense(
    expense_id: int,
    current_user: User,
    db: AsyncSession,
) -> Expense:
    result = await db.execute(select(Expense).where(Expense.id == expense_id))
    expense = result.scalar_one_or_none()
    if expense is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found")
    if expense.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not allowed to access this expense",
        )
    return expense


@router.post("", response_model=ExpenseResponse, status_code=status.HTTP_201_CREATED)
async def create_expense(
    body: ExpenseCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Expense:
    if body.label_id is not None:
        await _assert_label_owned(body.label_id, current_user, db)
    expense = Expense(
        user_id=current_user.id,
        label_id=body.label_id,
        amount_minor=body.amount_minor,
        currency=body.currency,
        occurred_at=body.occurred_at,
        title=body.title,
        notes=body.notes,
    )
    db.add(expense)
    await db.commit()
    await db.refresh(expense)
    return expense


@router.get("", response_model=list[ExpenseResponse])
async def list_expenses(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    from_date: date | None = Query(None, alias="from"),
    to_date: date | None = Query(None, alias="to"),
    label_id: int | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
) -> list[Expense]:
    conditions = [Expense.user_id == current_user.id]
    if from_date is not None:
        conditions.append(Expense.occurred_at >= _utc_day_start(from_date))
    if to_date is not None:
        conditions.append(Expense.occurred_at < _utc_day_end_exclusive(to_date))
    if label_id is not None:
        conditions.append(Expense.label_id == label_id)
    stmt = (
        select(Expense)
        .where(and_(*conditions))
        .order_by(Expense.occurred_at.desc(), Expense.id.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


@router.get("/{expense_id}", response_model=ExpenseResponse)
async def get_expense(
    expense_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Expense:
    return await _get_owned_expense(expense_id, current_user, db)


@router.patch("/{expense_id}", response_model=ExpenseResponse)
async def update_expense(
    expense_id: int,
    body: ExpenseUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Expense:
    expense = await _get_owned_expense(expense_id, current_user, db)
    updates = body.model_dump(exclude_unset=True)
    if "label_id" in updates:
        new_label = updates["label_id"]
        if new_label is not None:
            await _assert_label_owned(new_label, current_user, db)
        expense.label_id = new_label
    if "amount_minor" in updates:
        expense.amount_minor = updates["amount_minor"]
    if "currency" in updates:
        expense.currency = updates["currency"]
    if "occurred_at" in updates:
        expense.occurred_at = updates["occurred_at"]
    if "title" in updates:
        expense.title = updates["title"]
    if "notes" in updates:
        expense.notes = updates["notes"]
    await db.commit()
    await db.refresh(expense)
    return expense


@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_expense(
    expense_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    expense = await _get_owned_expense(expense_id, current_user, db)
    await db.delete(expense)
    await db.commit()

