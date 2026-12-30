"""
模块 9: 团队招募管理 (创建团队、入队申请、定向邀请、成员审核及入队)
"""
from datetime import datetime
from decimal import Decimal
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.database import get_db
from app.core.deps import get_current_user, ok
from app.models.team import Team, TeamApplication, TeamMember
from app.models.user import User
from app.schemas.phase2 import (
    TeamApplicationCreate,
    TeamApplicationReview,
    TeamCreateRequest,
)

router = APIRouter(prefix="/teams", tags=["9. 团队招募管理"])


def _serialize_team(team: Team):
    active_members = [m for m in team.members if m.join_status == "active"]
    return {
        "id": team.id,
        "plan_id": team.plan_id,
        "leader_id": team.leader_id,
        "leader_nickname": team.leader.nickname if team.leader else "",
        "name": team.name,
        "destination_name": team.destination_name,
        "start_date": str(team.start_date),
        "end_date": str(team.end_date),
        "budget_per_person": team.budget_per_person,
        "max_members": team.max_members,
        "current_members": len(active_members),
        "compatibility_score": float(team.compatibility_score) if team.compatibility_score is not None else None,
        "description": team.description,
        "status": team.status,
        "created_at": team.created_at,
        "members": [
            {
                "id": m.id,
                "user_id": m.user_id,
                "role": m.role,
                "join_status": m.join_status,
                "joined_at": m.joined_at,
                "nickname": m.user.nickname if m.user else "",
                "city": m.user.city if m.user else None,
                "credit_score": float(m.user.credit_score) if m.user else 100.0,
            }
            for m in active_members
        ],
    }


@router.get("")
def list_teams(
    mine: bool = Query(default=False),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    stmt = (
        select(Team)
        .options(
            selectinload(Team.leader),
            selectinload(Team.members).selectinload(TeamMember.user),
        )
        .order_by(Team.created_at.desc())
    )
    if status_filter and status_filter != "all":
        stmt = stmt.where(Team.status == status_filter)
    teams = db.execute(stmt).scalars().all()

    if mine:
        teams = [
            t
            for t in teams
            if t.leader_id == current_user.id
            or any(m.user_id == current_user.id and m.join_status == "active" for m in t.members)
        ]

    return ok([_serialize_team(t) for t in teams])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_team(
    payload: TeamCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if payload.end_date < payload.start_date:
        raise HTTPException(status_code=400, detail="返程日期不能早于出发日期")

    team = Team(
        plan_id=payload.plan_id,
        leader_id=current_user.id,
        name=payload.name,
        destination_name=payload.destination_name,
        start_date=payload.start_date,
        end_date=payload.end_date,
        budget_per_person=payload.budget_per_person,
        max_members=payload.max_members,
        compatibility_score=(
            Decimal(str(payload.compatibility_score))
            if payload.compatibility_score is not None
            else None
        ),
        description=payload.description,
        status="recruiting",
    )
    db.add(team)
    db.flush()

    # 队长自动入队
    db.add(
        TeamMember(
            team_id=team.id,
            user_id=current_user.id,
            role="leader",
            join_status="active",
        )
    )

    # 若携带了智能组队推荐成员 ID，自动发送定向邀请
    for uid in set(payload.invite_user_ids):
        if uid != current_user.id and db.get(User, uid):
            db.add(
                TeamApplication(
                    team_id=team.id,
                    user_id=uid,
                    type="invite",
                    message=f"系统智能组队推荐你加入「{payload.name}」，期待同行！",
                    status="pending",
                )
            )

    db.commit()

    created = db.execute(
        select(Team)
        .options(
            selectinload(Team.leader),
            selectinload(Team.members).selectinload(TeamMember.user),
        )
        .where(Team.id == team.id)
    ).scalar_one()
    return ok(_serialize_team(created), message="团队创建成功")


@router.get("/my-applications")
def list_my_applications(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    apps = (
        db.execute(
            select(TeamApplication)
            .options(selectinload(TeamApplication.team), selectinload(TeamApplication.user))
            .where(TeamApplication.user_id == current_user.id)
            .order_by(TeamApplication.created_at.desc())
        )
        .scalars()
        .all()
    )
    return ok(
        [
            {
                "id": a.id,
                "team_id": a.team_id,
                "team_name": a.team.name if a.team else "",
                "destination_name": a.team.destination_name if a.team else "",
                "user_id": a.user_id,
                "type": a.type,
                "message": a.message,
                "status": a.status,
                "created_at": a.created_at,
            }
            for a in apps
        ]
    )


@router.get("/{team_id}/applications")
def list_team_applications(
    team_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    team = db.get(Team, team_id)
    if not team:
        raise HTTPException(status_code=404, detail="团队不存在")
    if team.leader_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="仅队长可查看团队招募申请列表")

    apps = (
        db.execute(
            select(TeamApplication)
            .options(selectinload(TeamApplication.user))
            .where(TeamApplication.team_id == team_id)
            .order_by(TeamApplication.created_at.desc())
        )
        .scalars()
        .all()
    )
    return ok(
        [
            {
                "id": a.id,
                "team_id": a.team_id,
                "user_id": a.user_id,
                "nickname": a.user.nickname if a.user else "",
                "credit_score": float(a.user.credit_score) if a.user else 100.0,
                "type": a.type,
                "message": a.message,
                "status": a.status,
                "created_at": a.created_at,
                "reviewed_at": a.reviewed_at,
            }
            for a in apps
        ]
    )


@router.post("/{team_id}/applications", status_code=status.HTTP_201_CREATED)
def submit_or_invite_application(
    team_id: int,
    payload: TeamApplicationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    team = db.execute(
        select(Team).options(selectinload(Team.members)).where(Team.id == team_id)
    ).scalar_one_or_none()
    if not team:
        raise HTTPException(status_code=404, detail="团队不存在")
    if team.status not in ("recruiting",):
        raise HTTPException(status_code=400, detail="该团队当前不在招募状态")

    if payload.type == "invite":
        if team.leader_id != current_user.id:
            raise HTTPException(status_code=403, detail="仅队长可发送定向邀请")
        if not payload.target_user_id:
            raise HTTPException(status_code=400, detail="请指定被邀请用户 ID")
        target_uid = payload.target_user_id
    else:
        target_uid = current_user.id

    if any(m.user_id == target_uid and m.join_status == "active" for m in team.members):
        raise HTTPException(status_code=400, detail="该用户已是团队成员")

    existing_pending = db.execute(
        select(TeamApplication).where(
            TeamApplication.team_id == team_id,
            TeamApplication.user_id == target_uid,
            TeamApplication.status == "pending",
        )
    ).scalar_one_or_none()
    if existing_pending:
        raise HTTPException(status_code=400, detail="已存在待处理的申请或邀请")

    app_record = TeamApplication(
        team_id=team_id,
        user_id=target_uid,
        type=payload.type,
        message=payload.message,
        status="pending",
    )
    db.add(app_record)
    db.commit()
    db.refresh(app_record)
    return ok(
        {"id": app_record.id, "status": app_record.status, "type": app_record.type},
        message="邀请已发送" if payload.type == "invite" else "入队申请已提交",
    )


@router.put("/{team_id}/applications/{app_id}")
def review_application(
    team_id: int,
    app_id: int,
    payload: TeamApplicationReview,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    team = db.execute(
        select(Team).options(selectinload(Team.members)).where(Team.id == team_id)
    ).scalar_one_or_none()
    if not team:
        raise HTTPException(status_code=404, detail="团队不存在")

    app_record = db.get(TeamApplication, app_id)
    if not app_record or app_record.team_id != team_id:
        raise HTTPException(status_code=404, detail="申请记录不存在")
    if app_record.status != "pending":
        raise HTTPException(status_code=400, detail="该申请已被处理")

    # 权限校验：apply 由队长审核，invite 由被邀请用户本人接受/拒绝
    if app_record.type == "apply" and team.leader_id != current_user.id:
        raise HTTPException(status_code=403, detail="仅队长可审核入队申请")
    if app_record.type == "invite" and app_record.user_id != current_user.id and team.leader_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权处理该邀请")

    if payload.status == "approved":
        active_count = sum(1 for m in team.members if m.join_status == "active")
        if active_count >= team.max_members:
            raise HTTPException(status_code=400, detail="团队人数已满")
        existing_member = next((m for m in team.members if m.user_id == app_record.user_id), None)
        if existing_member:
            existing_member.join_status = "active"
        else:
            db.add(
                TeamMember(
                    team_id=team_id,
                    user_id=app_record.user_id,
                    role="member",
                    join_status="active",
                )
            )
        if active_count + 1 >= team.max_members:
            team.status = "formed"

    app_record.status = payload.status
    app_record.reviewed_by = current_user.id
    app_record.reviewed_at = datetime.now()
    db.commit()
    return ok({"id": app_record.id, "status": app_record.status}, message="审核处理完成")
