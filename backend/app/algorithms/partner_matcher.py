"""
多维偏好与情境感知的智能伙伴匹配模型 (模块 7)

参考文献依据:
- [11] 杨浩, 史艳翠等 (2026): 融合用户人格/习惯与项目吸引力特征优化群组匹配
- [12] 谭磊等 (2026): 融合出行情境相似性(时间窗/预算/目的地)与用户偏好特征
"""
from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Any, Dict, List, Optional, Tuple


PACE_ORDER = {"relaxed": 0, "moderate": 1, "intensive": 2}
ACCOM_ORDER = {"hostel": 0, "budget": 1, "comfort": 2, "luxury": 3}
WAKE_ORDER = {"early_bird": 0, "normal": 1, "night_owl": 2}


@dataclass
class CandidateProfile:
    plan_id: int
    user_id: int
    nickname: str
    city: Optional[str]
    credit_score: float
    destination_name: str
    start_date: date
    end_date: date
    budget_min: int
    budget_max: int
    target_size: int
    flexibility_days: int = 0
    interest_tags: List[str] = field(default_factory=list)
    personality_tags: List[str] = field(default_factory=list)
    travel_pace: str = "moderate"
    accommodation_pref: str = "comfort"
    transport_pref: str = "public"
    wake_up_habit: str = "normal"
    smoking_ok: bool = False


def compute_time_overlap(a: CandidateProfile, b: CandidateProfile) -> Tuple[float, int]:
    """计算考虑弹性天数后的时间窗重合度 (0-100) 与实际重合天数。"""
    a_start = a.start_date - timedelta(days=a.flexibility_days)
    a_end = a.end_date + timedelta(days=a.flexibility_days)
    b_start = b.start_date - timedelta(days=b.flexibility_days)
    b_end = b.end_date + timedelta(days=b.flexibility_days)

    overlap_start = max(a_start, b_start)
    overlap_end = min(a_end, b_end)
    overlap_days = max(0, (overlap_end - overlap_start).days + 1)

    if overlap_days <= 0:
        # 若无交集，按间隔天数平滑衰减，方便识别接近但未重叠的候选
        gap_days = (overlap_start - overlap_end).days - 1
        return round(max(0.0, 25.0 * (0.7 ** max(0, gap_days))), 2), 0

    union_start = min(a.start_date, b.start_date)
    union_end = max(a.end_date, b.end_date)
    union_days = max(1, (union_end - union_start).days + 1)
    core_overlap = max(0, (min(a.end_date, b.end_date) - max(a.start_date, b.start_date)).days + 1)

    # 核心重合占 75% + 弹性扩展重合占 25%
    core_iou = min(1.0, core_overlap / union_days)
    flex_iou = min(1.0, overlap_days / max(1, (max(a_end, b_end) - min(a_start, b_start)).days + 1))
    score = (0.75 * core_iou + 0.25 * flex_iou) * 100.0
    return round(min(100.0, score), 2), overlap_days


def compute_budget_compatibility(a: CandidateProfile, b: CandidateProfile) -> float:
    """计算预算区间兼容度 (0-100)：结合区间重叠率与均值相对偏差。"""
    low = max(a.budget_min, b.budget_min)
    high = min(a.budget_max, b.budget_max)
    overlap = max(0, high - low)

    union_low = min(a.budget_min, b.budget_min)
    union_high = max(a.budget_max, b.budget_max)
    union_span = max(1, union_high - union_low)

    mean_a = (a.budget_min + a.budget_max) / 2.0
    mean_b = (b.budget_min + b.budget_max) / 2.0
    rel_diff = abs(mean_a - mean_b) / max(500.0, max(mean_a, mean_b))
    mean_sim = max(0.0, 1.0 - rel_diff)

    if overlap > 0:
        iou = overlap / union_span
        score = (0.65 * iou + 0.35 * mean_sim) * 100.0
    else:
        score = 0.45 * mean_sim * 100.0
    return round(min(100.0, max(0.0, score)), 2)


def compute_interest_similarity(a: CandidateProfile, b: CandidateProfile) -> Tuple[float, List[str]]:
    """计算兴趣标签相似度 (Jaccard + 重合加权) 并返回共同兴趣。"""
    set_a = set(a.interest_tags or [])
    set_b = set(b.interest_tags or [])
    if not set_a and not set_b:
        return 60.0, []
    common = sorted(set_a & set_b)
    union = set_a | set_b
    if not union:
        return 60.0, []
    jaccard = len(common) / len(union)
    # 若存在共同标签，平滑提升区分度
    dice = (2 * len(common)) / (len(set_a) + len(set_b)) if (len(set_a) + len(set_b)) > 0 else 0.0
    score = (0.5 * jaccard + 0.5 * dice) * 100.0
    return round(min(100.0, score), 2), common


def compute_habit_personality_score(a: CandidateProfile, b: CandidateProfile) -> Tuple[float, List[str]]:
    """
    计算出行习惯与人格契合度 (0-100)，呼应文献 [11]：
    综合旅行节奏、住宿偏好、作息习惯、交通方式、抽烟硬性容忍度及性格互补性。
    """
    highlights: List[str] = []

    pace_diff = abs(PACE_ORDER.get(a.travel_pace, 1) - PACE_ORDER.get(b.travel_pace, 1))
    pace_s = [100.0, 68.0, 28.0][min(pace_diff, 2)]
    if pace_diff == 0:
        highlights.append("旅行节奏高度一致")

    accom_diff = abs(ACCOM_ORDER.get(a.accommodation_pref, 2) - ACCOM_ORDER.get(b.accommodation_pref, 2))
    accom_s = [100.0, 75.0, 42.0, 15.0][min(accom_diff, 3)]

    wake_diff = abs(WAKE_ORDER.get(a.wake_up_habit, 1) - WAKE_ORDER.get(b.wake_up_habit, 1))
    wake_s = [100.0, 70.0, 30.0][min(wake_diff, 2)]
    if wake_diff == 0:
        highlights.append("作息习惯同步")

    transport_s = 100.0 if a.transport_pref == b.transport_pref or "mixed" in (a.transport_pref, b.transport_pref) else 65.0

    # 抽烟偏好一致性（硬性敏感项）
    smoking_s = 100.0 if a.smoking_ok == b.smoking_ok else 35.0
    if not a.smoking_ok and not b.smoking_ok:
        highlights.append("均偏好无烟同行")

    # 性格/技能互补加分（如一方擅长做攻略/会开车/会拍照）
    skills_a = set(a.personality_tags or [])
    skills_b = set(b.personality_tags or [])
    complementary_skills = {"擅长做攻略", "会开车", "会拍照"}
    complement_bonus = 0.0
    if (skills_a | skills_b) & complementary_skills:
        unique_cover = len((skills_a | skills_b) & complementary_skills)
        complement_bonus = min(12.0, unique_cover * 4.0)
        if skills_b & complementary_skills:
            highlights.append(f"对方具备技能：{'、'.join(sorted(skills_b & complementary_skills))}")

    raw_score = (
        0.28 * pace_s
        + 0.22 * accom_s
        + 0.20 * wake_s
        + 0.12 * transport_s
        + 0.18 * smoking_s
        + complement_bonus
    )
    return round(min(100.0, raw_score), 2), highlights


def compute_pair_match(
    source: CandidateProfile,
    target: CandidateProfile,
    weights: Optional[Dict[str, float]] = None,
) -> Dict[str, Any]:
    """计算两个旅行计划/用户间的综合匹配度与可解释推荐依据。"""
    w = weights or {
        "time": 0.30,
        "budget": 0.25,
        "interest": 0.25,
        "habit": 0.20,
    }

    time_score, overlap_days = compute_time_overlap(source, target)
    budget_score = compute_budget_compatibility(source, target)
    interest_score, common_interests = compute_interest_similarity(source, target)
    habit_score, habit_highlights = compute_habit_personality_score(source, target)

    # 目的地一致性调节因子 & 信用分吸引力微调 (呼应文献 [11])
    dest_same = source.destination_name.strip() == target.destination_name.strip()
    dest_factor = 1.0 if dest_same else 0.72
    credit_factor = 0.90 + 0.10 * min(1.0, max(0.0, target.credit_score / 100.0))

    weighted = (
        w["time"] * time_score
        + w["budget"] * budget_score
        + w["interest"] * interest_score
        + w["habit"] * habit_score
    )
    total_score = round(min(100.0, weighted * dest_factor * credit_factor), 2)

    reasons: List[str] = []
    if dest_same:
        reasons.append(f"目的地完全一致（均计划前往{source.destination_name}）")
    else:
        reasons.append(f"目的地不同（对方计划前往{target.destination_name}），可协商调整")

    if overlap_days > 0:
        reasons.append(f"出行时间重合 {overlap_days} 天（时间契合度 {time_score:.0f} 分）")
    else:
        reasons.append("当前日期暂未直接重合，可结合弹性假期协调")

    if budget_score >= 75:
        reasons.append(f"预算区间高度兼容（对方 ¥{target.budget_min}–{target.budget_max}）")
    elif budget_score >= 50:
        reasons.append(f"预算区间基本接近（对方 ¥{target.budget_min}–{target.budget_max}）")
    else:
        reasons.append("预算区间差异较大，建议提前明确住宿与交通标准")

    if common_interests:
        reasons.append(f"共同兴趣标签：{'、'.join(common_interests)}")

    reasons.extend(habit_highlights[:2])

    return {
        "target_plan_id": target.plan_id,
        "target_user_id": target.user_id,
        "target_nickname": target.nickname,
        "target_city": target.city,
        "target_credit_score": target.credit_score,
        "target_destination": target.destination_name,
        "target_dates": f"{target.start_date} 至 {target.end_date}",
        "target_budget": f"¥{target.budget_min}–{target.budget_max}",
        "total_score": total_score,
        "time_score": time_score,
        "budget_score": budget_score,
        "interest_score": interest_score,
        "habit_score": habit_score,
        "overlap_days": overlap_days,
        "explanation": {
            "summary": f"综合匹配度 {total_score:.1f} 分，{'强烈推荐结伴' if total_score >= 80 else '较适合结伴' if total_score >= 65 else '可作为备选'}",
            "reasons": reasons,
            "common_interests": common_interests,
        },
    }
