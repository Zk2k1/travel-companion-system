from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, ok
from app.models.user import User, UserVacation
from app.schemas.user import VacationCreate, VacationOut, VacationUpdate

router = APIRouter(prefix="/vacations", tags=["3. 假期时间管理"])


@router.get("")
def list_my_vacations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    vacations = (
        db.execute(
            select(UserVacation)
            .where(UserVacation.user_id == current_user.id)
            .order_by(UserVacation.start_date.asc())
        )
        .scalars()
        .all()
    )
    return ok([VacationOut.model_validate(v).model_dump() for v in vacations])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_vacation(
    payload: VacationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    vacation = UserVacation(user_id=current_user.id, **payload.model_dump())
    db.add(vacation)
    db.commit()
    db.refresh(vacation)
    return ok(VacationOut.model_validate(vacation).model_dump(), message="假期时间添加成功")


@router.put("/{vacation_id}")
def update_vacation(
    vacation_id: int,
    payload: VacationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    vacation = db.get(UserVacation, vacation_id)
    if not vacation or vacation.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="假期记录不存在")

    update_data = payload.model_dump(exclude_unset=True)
    new_start = update_data.get("start_date", vacation.start_date)
    new_end = update_data.get("end_date", vacation.end_date)
    if new_end < new_start:
        raise HTTPException(status_code=400, detail="结束日期不能早于开始日期")

    for field, value in update_data.items():
        setattr(vacation, field, value)
    db.commit()
    db.refresh(vacation)
    return ok(VacationOut.model_validate(vacation).model_dump(), message="假期时间已更新")


@router.delete("/{vacation_id}")
def delete_vacation(
    vacation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    vacation = db.get(UserVacation, vacation_id)
    if not vacation or vacation.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="假期记录不存在")
    db.delete(vacation)
    db.commit()
    return ok(None, message="假期记录已删除")
