from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, selectinload

from app.core.database import get_db
from app.core.deps import ok, require_admin
from app.models.destination import Attraction, Destination
from app.models.user import User
from app.schemas.destination import (
    AttractionCreate,
    AttractionOut,
    DestinationCreate,
    DestinationDetailOut,
    DestinationOut,
)

router = APIRouter(tags=["6. 旅游目的地管理"])


@router.get("/destinations")
def list_destinations(
    keyword: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    hot_only: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    stmt = select(Destination).order_by(Destination.is_hot.desc(), Destination.id.asc())
    if keyword:
        like_kw = f"%{keyword}%"
        stmt = stmt.where(
            or_(
                Destination.name.like(like_kw),
                Destination.province.like(like_kw),
                Destination.description.like(like_kw),
            )
        )
    if category:
        stmt = stmt.where(Destination.category == category)
    if hot_only:
        stmt = stmt.where(Destination.is_hot.is_(True))
    destinations = db.execute(stmt).scalars().all()
    return ok([DestinationOut.model_validate(d).model_dump() for d in destinations])


@router.get("/destinations/{destination_id}")
def get_destination_detail(destination_id: int, db: Session = Depends(get_db)):
    dest = db.execute(
        select(Destination)
        .options(selectinload(Destination.attractions))
        .where(Destination.id == destination_id)
    ).scalar_one_or_none()
    if not dest:
        raise HTTPException(status_code=404, detail="目的地不存在")
    return ok(DestinationDetailOut.model_validate(dest).model_dump())


@router.post("/admin/destinations", status_code=status.HTTP_201_CREATED)
def admin_create_destination(
    payload: DestinationCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    exists = db.execute(
        select(Destination).where(Destination.name == payload.name)
    ).scalar_one_or_none()
    if exists:
        raise HTTPException(status_code=400, detail="该目的地名称已存在")
    dest = Destination(**payload.model_dump())
    db.add(dest)
    db.commit()
    db.refresh(dest)
    return ok(DestinationOut.model_validate(dest).model_dump(), message="目的地创建成功")


@router.post("/admin/destinations/{destination_id}/attractions", status_code=status.HTTP_201_CREATED)
def admin_create_attraction(
    destination_id: int,
    payload: AttractionCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    dest = db.get(Destination, destination_id)
    if not dest:
        raise HTTPException(status_code=404, detail="目的地不存在")
    attr = Attraction(destination_id=destination_id, **payload.model_dump())
    db.add(attr)
    db.commit()
    db.refresh(attr)
    return ok(AttractionOut.model_validate(attr).model_dump(), message="景点添加成功")


@router.delete("/admin/destinations/{destination_id}")
def admin_delete_destination(
    destination_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    dest = db.get(Destination, destination_id)
    if not dest:
        raise HTTPException(status_code=404, detail="目的地不存在")
    db.delete(dest)
    db.commit()
    return ok(None, message="目的地已删除")
