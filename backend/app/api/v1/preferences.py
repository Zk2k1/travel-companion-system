from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, ok
from app.models.user import User, UserPreference
from app.schemas.user import PreferenceOut, PreferenceUpsert

router = APIRouter(prefix="/preferences", tags=["2. 旅行偏好画像"])

INTEREST_TAG_OPTIONS = [
    "摄影",
    "美食探店",
    "自然风光",
    "历史人文",
    "徒步露营",
    "海岛度假",
    "城市漫游",
    "博物馆",
    "夜市打卡",
    "自驾公路",
    "滑雪冲浪",
    "亲子休闲",
]

PERSONALITY_TAG_OPTIONS = [
    "随和好沟通",
    "擅长做攻略",
    "会开车",
    "会拍照",
    "早起星人",
    "夜猫子",
    "AA爽快",
    "预算敏感",
]


@router.get("/options")
def get_preference_options():
    return ok(
        {
            "interest_tags": INTEREST_TAG_OPTIONS,
            "personality_tags": PERSONALITY_TAG_OPTIONS,
        }
    )


@router.get("/me")
def get_my_preference(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    pref = db.execute(
        select(UserPreference).where(UserPreference.user_id == current_user.id)
    ).scalar_one_or_none()
    if not pref:
        pref = UserPreference(
            user_id=current_user.id,
            interest_tags=[],
            personality_tags=[],
        )
        db.add(pref)
        db.commit()
        db.refresh(pref)
    return ok(PreferenceOut.model_validate(pref).model_dump())


@router.put("/me")
def upsert_my_preference(
    payload: PreferenceUpsert,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    pref = db.execute(
        select(UserPreference).where(UserPreference.user_id == current_user.id)
    ).scalar_one_or_none()
    if not pref:
        pref = UserPreference(user_id=current_user.id, **payload.model_dump())
        db.add(pref)
    else:
        for field, value in payload.model_dump().items():
            setattr(pref, field, value)
    db.commit()
    db.refresh(pref)
    return ok(PreferenceOut.model_validate(pref).model_dump(), message="旅行偏好画像已保存")
