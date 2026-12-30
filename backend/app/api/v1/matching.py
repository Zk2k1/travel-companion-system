"""
模块 7 (智能伙伴推荐) & 模块 8 (多约束智能组队) 后端接口
"""
from decimal import Decimal
from typing import Dict, List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.algorithms.partner_matcher import CandidateProfile, compute_pair_match
from app.algorithms.team_optimizer import (
    TeamingConstraints,
    build_similarity_matrix,
    optimize_team_greedy,
    optimize_team_hybrid_aga,
    optimize_team_random,
)
from app.core.database import get_db
from app.core.deps import get_current_user, ok
from app.models.team import MatchRecommendation
from app.models.travel_plan import TravelPlan
from app.models.user import User, UserPreference, UserVacation
from app.schemas.phase2 import PartnerMatchRequest, TeamOptimizeRequest

router = APIRouter(prefix="/matching", tags=["7&8. 智能伙伴推荐与多约束组队"])


def _build_candidate_profile(
    plan: TravelPlan,
    pref_map: Dict[int, UserPreference],
    flex_map: Dict[int, int],
) -> CandidateProfile:
    author = plan.author
    pref = pref_map.get(plan.user_id)
    return CandidateProfile(
        plan_id=plan.id,
        user_id=plan.user_id,
        nickname=author.nickname if author else f"用户{plan.user_id}",
        city=author.city if author else None,
        credit_score=float(author.credit_score) if author else 100.0,
        destination_name=plan.destination_name,
        start_date=plan.start_date,
        end_date=plan.end_date,
        budget_min=plan.budget_min,
        budget_max=plan.budget_max,
        target_size=plan.target_size,
        flexibility_days=flex_map.get(plan.user_id, 0),
        interest_tags=(pref.interest_tags or []) if pref else [],
        personality_tags=(pref.personality_tags or []) if pref else [],
        travel_pace=pref.travel_pace if pref else "moderate",
        accommodation_pref=pref.accommodation_pref if pref else "comfort",
        transport_pref=pref.transport_pref if pref else "public",
        wake_up_habit=pref.wake_up_habit if pref else "normal",
        smoking_ok=bool(pref.smoking_ok) if pref else False,
    )


def _load_candidates_context(db: Session, source_plan_id: int, same_dest_only: bool = False):
    source_plan = db.execute(
        select(TravelPlan)
        .options(selectinload(TravelPlan.author))
        .where(TravelPlan.id == source_plan_id)
    ).scalar_one_or_none()
    if not source_plan:
        raise HTTPException(status_code=404, detail="指定的旅行计划不存在")

    stmt = (
        select(TravelPlan)
        .options(selectinload(TravelPlan.author))
        .where(TravelPlan.status == "open", TravelPlan.user_id != source_plan.user_id)
    )
    if same_dest_only:
        stmt = stmt.where(TravelPlan.destination_name == source_plan.destination_name)

    other_plans = db.execute(stmt).scalars().all()

    # 同一用户仅保留一条最相关候选计划，避免同一人重复入队
    dedup_others: Dict[int, TravelPlan] = {}
    for p in other_plans:
        if p.user_id not in dedup_others:
            dedup_others[p.user_id] = p
        elif p.destination_name == source_plan.destination_name:
            dedup_others[p.user_id] = p

    all_plans = [source_plan] + list(dedup_others.values())
    user_ids = [p.user_id for p in all_plans]

    prefs = db.execute(
        select(UserPreference).where(UserPreference.user_id.in_(user_ids))
    ).scalars().all()
    pref_map = {pr.user_id: pr for pr in prefs}

    vacations = db.execute(
        select(UserVacation).where(UserVacation.user_id.in_(user_ids))
    ).scalars().all()
    flex_map: Dict[int, int] = {}
    for v in vacations:
        flex_map[v.user_id] = max(flex_map.get(v.user_id, 0), int(v.flexibility_days or 0))

    profiles = [_build_candidate_profile(p, pref_map, flex_map) for p in all_plans]
    return source_plan, profiles


@router.post("/partners")
def recommend_partners(
    payload: PartnerMatchRequest,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    source_plan, profiles = _load_candidates_context(
        db, payload.plan_id, same_dest_only=payload.same_destination_only
    )
    source_profile = profiles[0]
    other_profiles = profiles[1:]

    results = [compute_pair_match(source_profile, cand) for cand in other_profiles]
    results.sort(key=lambda x: x["total_score"], reverse=True)
    top_results = results[: payload.top_k]

    # 刷新并持久化推荐记录到 match_recommendations
    db.query(MatchRecommendation).filter(
        MatchRecommendation.source_plan_id == source_plan.id
    ).delete()
    for item in top_results:
        db.add(
            MatchRecommendation(
                source_plan_id=source_plan.id,
                target_plan_id=item["target_plan_id"],
                target_user_id=item["target_user_id"],
                total_score=Decimal(str(item["total_score"])),
                time_score=Decimal(str(item["time_score"])),
                budget_score=Decimal(str(item["budget_score"])),
                interest_score=Decimal(str(item["interest_score"])),
                habit_score=Decimal(str(item["habit_score"])),
                explanation=item["explanation"],
            )
        )
    db.commit()

    return ok(
        {
            "source_plan": {
                "id": source_plan.id,
                "title": source_plan.title,
                "destination_name": source_plan.destination_name,
                "start_date": str(source_plan.start_date),
                "end_date": str(source_plan.end_date),
            },
            "recommendations": top_results,
        }
    )


@router.post("/teams")
def optimize_smart_team(
    payload: TeamOptimizeRequest,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    source_plan, profiles = _load_candidates_context(db, payload.plan_id, same_dest_only=False)
    if len(profiles) < 2:
        raise HTTPException(status_code=400, detail="当前候选池人数不足，至少需要 2 位公开计划用户")

    constraints = TeamingConstraints(
        team_size=min(payload.team_size, len(profiles)),
        min_overlap_days=payload.min_overlap_days,
        min_credit_score=payload.min_credit_score,
        alpha_fairness=payload.alpha_fairness,
    )
    sim_matrix = build_similarity_matrix(profiles)

    best_res = optimize_team_hybrid_aga(0, profiles, sim_matrix, constraints)
    greedy_res = optimize_team_greedy(0, profiles, sim_matrix, constraints)
    random_res = optimize_team_random(0, profiles, sim_matrix, constraints, seed=2027)

    def format_members(indices: List[int]):
        members = []
        for idx in indices:
            c = profiles[idx]
            pair_with_anchor = (
                100.0 if idx == 0 else sim_matrix[(0, idx)]["total_score"]
            )
            members.append(
                {
                    "user_id": c.user_id,
                    "plan_id": c.plan_id,
                    "nickname": c.nickname,
                    "city": c.city,
                    "credit_score": c.credit_score,
                    "destination_name": c.destination_name,
                    "dates": f"{c.start_date} 至 {c.end_date}",
                    "budget": f"¥{c.budget_min}–{c.budget_max}",
                    "interest_tags": c.interest_tags,
                    "is_anchor": idx == 0,
                    "match_with_anchor": pair_with_anchor,
                }
            )
        return members

    return ok(
        {
            "source_plan": {
                "id": source_plan.id,
                "title": source_plan.title,
                "destination_name": source_plan.destination_name,
                "start_date": str(source_plan.start_date),
                "end_date": str(source_plan.end_date),
                "budget_per_person": int((source_plan.budget_min + source_plan.budget_max) / 2),
            },
            "optimal_team": {
                **{k: v for k, v in best_res.items() if k != "indices"},
                "members": format_members(best_res["indices"]),
            },
            "algorithm_comparison": [
                {
                    "algorithm": "Hybrid-AGA (本系统核心)",
                    "objective": best_res["objective"],
                    "compatibility_score": best_res["compatibility_score"],
                    "avg_score": best_res["avg_score"],
                    "min_pair_score": best_res["min_pair_score"],
                    "common_overlap_days": best_res["common_overlap_days"],
                    "feasible": best_res["feasible"],
                    "elapsed_ms": best_res["elapsed_ms"],
                },
                {
                    "algorithm": "Greedy-Avg (均值贪心基线)",
                    "objective": greedy_res["objective"],
                    "compatibility_score": greedy_res["compatibility_score"],
                    "avg_score": greedy_res["avg_score"],
                    "min_pair_score": greedy_res["min_pair_score"],
                    "common_overlap_days": greedy_res["common_overlap_days"],
                    "feasible": greedy_res["feasible"],
                    "elapsed_ms": greedy_res["elapsed_ms"],
                },
                {
                    "algorithm": "Random (随机组队基线)",
                    "objective": random_res["objective"],
                    "compatibility_score": random_res["compatibility_score"],
                    "avg_score": random_res["avg_score"],
                    "min_pair_score": random_res["min_pair_score"],
                    "common_overlap_days": random_res["common_overlap_days"],
                    "feasible": random_res["feasible"],
                    "elapsed_ms": random_res["elapsed_ms"],
                },
            ],
        }
    )
