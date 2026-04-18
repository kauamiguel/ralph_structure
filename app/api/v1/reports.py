"""Spend-by-label reporting for the authenticated user."""

from datetime import date, datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database import get_db
from app.models import Expense, Label, User
from app.schemas import ReportByLabelRow

router = APIRouter(prefix="/reports", tags=["reports"])


def _utc_day_start(d: date) -> datetime:
    return datetime(d.year, d.month, d.day, tzinfo=timezone.utc)


def _utc_day_end_exclusive(d: date) -> datetime:
    return _utc_day_start(d) + timedelta(days=1)


@router.get("/by-label", response_model=list[ReportByLabelRow])
async def report_by_label(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    from_date: date = Query(..., alias="from"),
    to_date: date = Query(..., alias="to"),
) -> list[ReportByLabelRow]:
    if from_date > to_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="'from' must be on or before 'to'",
        )

    window_start = _utc_day_start(from_date)
    window_end = _utc_day_end_exclusive(to_date)

    stmt = (
        select(
            Expense.label_id,
            Expense.currency,
            func.sum(Expense.amount_minor).label("total_minor"),
        )
        .where(
            Expense.user_id == current_user.id,
            Expense.occurred_at >= window_start,
            Expense.occurred_at < window_end,
        )
        .group_by(Expense.label_id, Expense.currency)
    )
    result = await db.execute(stmt)
    aggregates = result.all()

    if not aggregates:
        return []

    # Denominator per currency (sum of all expenses in window for that currency).
    totals_by_currency: dict[str, int] = {}
    for row in aggregates:
        cur = row.currency
        totals_by_currency[cur] = totals_by_currency.get(cur, 0) + int(row.total_minor)

    label_ids = {row.label_id for row in aggregates if row.label_id is not None}
    label_meta: dict[int, tuple[str, str | None]] = {}
    if label_ids:
        lr = await db.execute(
            select(Label.id, Label.name, Label.color).where(
                Label.user_id == current_user.id,
                Label.id.in_(label_ids),
            )
        )
        for lid, name, color in lr.all():
            label_meta[int(lid)] = (name, color)

    out: list[ReportByLabelRow] = []
    for row in aggregates:
        label_id = row.label_id
        currency = row.currency
        total_minor = int(row.total_minor)
        denom = totals_by_currency[currency]
        percent = (100.0 * total_minor / denom) if denom else 0.0
        if label_id is None:
            name, color = None, None
        else:
            meta = label_meta.get(label_id)
            name = meta[0] if meta else None
            color = meta[1] if meta else None
        out.append(
            ReportByLabelRow(
                label_id=label_id,
                label_name=name,
                color=color,
                currency=currency,
                total_minor=total_minor,
                percent_of_period=percent,
            )
        )

    out.sort(key=lambda r: (r.currency, -r.total_minor, r.label_id or 0))
    return out
