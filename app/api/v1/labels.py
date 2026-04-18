"""Label CRUD (scoped to current user)."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database import get_db
from app.models import Label, User
from app.schemas import LabelCreate, LabelResponse, LabelUpdate

router = APIRouter(prefix="/labels", tags=["labels"])


async def _get_owned_label(
    label_id: int,
    current_user: User,
    db: AsyncSession,
) -> Label:
    result = await db.execute(select(Label).where(Label.id == label_id))
    label = result.scalar_one_or_none()
    if label is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Label not found")
    if label.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not allowed to access this label",
        )
    return label


@router.post("", response_model=LabelResponse, status_code=status.HTTP_201_CREATED)
async def create_label(
    body: LabelCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Label:
    label = Label(user_id=current_user.id, name=body.name, color=body.color)
    db.add(label)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A label with this name already exists",
        )
    await db.refresh(label)
    return label


@router.get("", response_model=list[LabelResponse])
async def list_labels(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Label]:
    result = await db.execute(
        select(Label).where(Label.user_id == current_user.id).order_by(Label.name)
    )
    return list(result.scalars().all())


@router.get("/{label_id}", response_model=LabelResponse)
async def get_label(
    label_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Label:
    return await _get_owned_label(label_id, current_user, db)


@router.patch("/{label_id}", response_model=LabelResponse)
async def update_label(
    label_id: int,
    body: LabelUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Label:
    label = await _get_owned_label(label_id, current_user, db)
    updates = body.model_dump(exclude_unset=True)
    if "name" in updates:
        label.name = updates["name"]
    if "color" in updates:
        label.color = updates["color"]
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A label with this name already exists",
        )
    await db.refresh(label)
    return label


@router.delete("/{label_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_label(
    label_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    label = await _get_owned_label(label_id, current_user, db)
    await db.delete(label)
    await db.commit()
