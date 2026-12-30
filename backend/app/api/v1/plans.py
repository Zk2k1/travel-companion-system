from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, selectinload

from app.core.database import get_db
from app.core.deps import get_current_user, ok
from app.models.destination import Destination
from app.models.travel_plan import TravelPlan
from app.models.user import User
from app.schemas.travel_plan import TravelPlanCreate, TravelPlanOut, TravelPlanUpdate

router = APIRouter(prefix="/plans", tags=["4. 旅行计划发布"])


@router.get("")
def list_plans(
    destination: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default="open", alias="status"),
    mine: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    stmt = (
        select(TravelPlan)
        .options(selectinload(TravelPlan.author))
        .order_by(TravelPlan.created_at.desc())
    )
    if destination:
        like_kw = f"%{destination}%"
        stmt = stmt.where(
            or_(TravelPlan.destination_name.like(like_kw), TravelPlan.title.like(like_kw))
        )
    if status_filter and status_filter != "all":
        stmt = stmt.where(TravelPlan.status == status_filter)
    plans = db.execute(stmt).scalars().all()
    return ok([TravelPlanOut.model_validate(p).model_dump() for p in plans])


@router.get("/mine")
def list_my_plans(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    plans = (
        db.execute(
            select(TravelPlan)
            .options(selectinload(TravelPlan.author))
            .where(TravelPlan.user_id == current_user.id)
            .order_by(TravelPlan.created_at.desc())
        )
        .scalars()
        .all()
    )
    return ok([TravelPlanOut.model_validate(p).model_dump() for p in plans])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_plan(
    payload: TravelPlanCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    data = payload.model_dump()
    # 自动关联已存在的目的地
    if not data.get("destination_id"):
        dest = db.execute(
            select(Destination).where(Destination.name == data["destination_name"])
        ).scalar_one_or_none()
        if dest:
            data["destination_id"] = dest.id

    plan = TravelPlan(user_id=current_user.id, status="open", **data)
    db.add(plan)
    db.commit()
    db.refresh(plan)
    plan_with_author = db.execute(
        select(TravelPlan)
        .options(selectinload(TravelPlan.author))
        .where(TravelPlan.id == plan.id)
    ).scalar_one()
    return ok(TravelPlanOut.model_validate(plan_with_author).model_dump(), message="旅行计划发布成功")


@router.get("/{plan_id}")
def get_plan_detail(plan_id: int, db: Session = Depends(get_db)):
    plan = db.execute(
        select(TravelPlan)
        .options(selectinload(TravelPlan.author))
        .where(TravelPlan.id == plan_id)
    ).scalar_one_or_none()
    if not plan:
        raise HTTPException(status_code=404, detail="旅行计划不存在")
    return ok(TravelPlanOut.model_validate(plan).model_dump())


@router.put("/{plan_id}")
def update_plan(
    plan_id: int,
    payload: TravelPlanUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    plan = db.get(TravelPlan, plan_id)
    if not plan:
        raise HTTPException(status_code=404, detail="旅行计划不存在")
    if plan.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="无权修改他人发布的旅行计划")

    update_data = payload.model_dump(exclude_unset=True)
    new_start = update_data.get("start_date", plan.start_date)
    new_end = update_data.get("end_date", plan.end_date)
    if new_end < new_start:
        raise HTTPException(status_code=400, detail="返程日期不能早于出发日期")
    new_bmin = update_data.get("budget_min", plan.budget_min)
    new_bmax = update_data.get("budget_max", plan.budget_max)
    if new_bmax < new_bmin:
        raise HTTPException(status_code=400, detail="预算上限不能小于预算下限")

    for field, value in update_data.items():
        setattr(plan, field, value)
    db.commit()
    db.refresh(plan)
    plan_with_author = db.execute(
        select(TravelPlan)
        .options(selectinload(TravelPlan.author))
        .where(TravelPlan.id == plan.id)
    ).scalar_one()
    return ok(TravelPlanOut.model_validate(plan_with_author).model_dump(), message="计划更新成功")


@router.delete("/{plan_id}")
def delete_plan(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    plan = db.get(TravelPlan, plan_id)
    if not plan:
        raise HTTPException(status_code=404, detail="旅行计划不存在")
    if plan.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="无权删除他人发布的旅行计划")
    db.delete(plan)
    db.commit()
    return ok(None, message="旅行计划已删除")
