from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, ok, require_admin
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User, UserPreference
from app.schemas.user import (
    UserAdminUpdate,
    UserLoginRequest,
    UserOut,
    UserProfileUpdate,
    UserRegisterRequest,
)

router = APIRouter(tags=["1. 用户与权限管理"])


@router.post("/auth/register", status_code=status.HTTP_201_CREATED)
def register(payload: UserRegisterRequest, db: Session = Depends(get_db)):
    exists = db.execute(
        select(User).where(or_(User.username == payload.username, User.email == payload.email))
    ).scalar_one_or_none()
    if exists:
        raise HTTPException(status_code=400, detail="用户名或邮箱已被注册")

    user = User(
        username=payload.username,
        email=payload.email,
        password_hash=hash_password(payload.password),
        nickname=payload.nickname,
        city=payload.city,
        role="user",
        status="active",
    )
    db.add(user)
    db.flush()

    # 初始化默认旅行偏好画像
    default_pref = UserPreference(
        user_id=user.id,
        interest_tags=["美食", "自然风光"],
        budget_min=1500,
        budget_max=5000,
        travel_pace="moderate",
        accommodation_pref="comfort",
        transport_pref="public",
        wake_up_habit="normal",
        smoking_ok=False,
        personality_tags=["随和"],
    )
    db.add(default_pref)
    db.commit()
    db.refresh(user)

    token = create_access_token(subject=str(user.id), role=user.role)
    return ok(
        {
            "access_token": token,
            "token_type": "bearer",
            "user": UserOut.model_validate(user).model_dump(),
        },
        message="注册成功",
    )


@router.post("/auth/login")
def login(payload: UserLoginRequest, db: Session = Depends(get_db)):
    user = db.execute(
        select(User).where(
            or_(User.username == payload.username, User.email == payload.username)
        )
    ).scalar_one_or_none()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    if user.status != "active":
        raise HTTPException(status_code=403, detail="该账号已被封禁")

    token = create_access_token(subject=str(user.id), role=user.role)
    return ok(
        {
            "access_token": token,
            "token_type": "bearer",
            "user": UserOut.model_validate(user).model_dump(),
        },
        message="登录成功",
    )


@router.get("/users/me")
def get_me(current_user: User = Depends(get_current_user)):
    return ok(UserOut.model_validate(current_user).model_dump())


@router.put("/users/me")
def update_me(
    payload: UserProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(current_user, field, value)
    db.commit()
    db.refresh(current_user)
    return ok(UserOut.model_validate(current_user).model_dump(), message="资料更新成功")


@router.get("/admin/users")
def admin_list_users(
    keyword: Optional[str] = Query(default=None),
    role: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    stmt = select(User).order_by(User.id.desc())
    if keyword:
        like_kw = f"%{keyword}%"
        stmt = stmt.where(
            or_(User.username.like(like_kw), User.nickname.like(like_kw), User.email.like(like_kw))
        )
    if role:
        stmt = stmt.where(User.role == role)
    users = db.execute(stmt).scalars().all()
    return ok([UserOut.model_validate(u).model_dump() for u in users])


@router.put("/admin/users/{user_id}")
def admin_update_user(
    user_id: int,
    payload: UserAdminUpdate,
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_admin),
):
    target = db.get(User, user_id)
    if not target:
        raise HTTPException(status_code=404, detail="用户不存在")
    if target.id == admin_user.id and payload.status == "banned":
        raise HTTPException(status_code=400, detail="不能禁用当前管理员自身")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(target, field, value)
    db.commit()
    db.refresh(target)
    return ok(UserOut.model_validate(target).model_dump(), message="用户状态更新成功")
