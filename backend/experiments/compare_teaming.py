"""
论文第四/五章 核心算法离线对比实验脚本
对比方法:
  1. Random (随机组队基线)
  2. Greedy-Avg (单维均值贪心基线)
  3. Hybrid-AGA (本课题核心: Masthoff 混合公平聚合 + 多约束自适应遗传局部搜索)

输出指标:
  - Objective (含约束惩罚的综合目标得分)
  - Compatibility (Masthoff 混合群体兼容性)
  - Avg Pair Score (组内平均两两匹配度)
  - Least Misery (组内最差两两匹配度下界)
  - Overlap Days (全队共同时间交集天数)
  - Feasible Rate (硬约束满足率 %)
  - Avg Time (平均计算耗时 ms)
"""
from datetime import date, timedelta
import json
import os
import random
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.algorithms.partner_matcher import CandidateProfile
from app.algorithms.team_optimizer import (
    TeamingConstraints,
    build_similarity_matrix,
    optimize_team_greedy,
    optimize_team_hybrid_aga,
    optimize_team_random,
)

INTEREST_POOL = ["摄影", "美食探店", "自然风光", "历史人文", "徒步露营", "海岛度假", "城市漫游", "博物馆", "自驾公路"]
PERSONALITY_POOL = ["随和好沟通", "擅长做攻略", "会开车", "会拍照", "早起星人", "夜猫子", "AA爽快", "预算敏感"]
PACES = ["relaxed", "moderate", "intensive"]
ACCOMS = ["hostel", "budget", "comfort", "luxury"]
TRANSPORTS = ["public", "self_drive", "charter", "mixed"]
WAKES = ["early_bird", "normal", "night_owl"]


def generate_synthetic_candidates(n: int, seed: int) -> list[CandidateProfile]:
    rng = random.Random(seed)
    base_day = date(2027, 5, 1)
    profiles = []
    for i in range(n):
        offset = rng.randint(-3, 4)
        duration = rng.randint(3, 6)
        start_dt = base_day + timedelta(days=offset)
        end_dt = start_dt + timedelta(days=duration - 1)
        b_min = rng.choice([1500, 2000, 2500, 3000, 3500, 4500])
        b_max = b_min + rng.choice([1000, 1500, 2000, 2500])
        dest = "大理" if rng.random() < 0.8 else rng.choice(["丽江", "西安", "杭州"])
        profiles.append(
            CandidateProfile(
                plan_id=i + 1,
                user_id=i + 1,
                nickname=f"User_{i+1}",
                city=rng.choice(["杭州", "上海", "北京", "成都", "南京"]),
                credit_score=round(rng.uniform(68.0, 100.0), 1),
                destination_name=dest,
                start_date=start_dt,
                end_date=end_dt,
                budget_min=b_min,
                budget_max=b_max,
                target_size=4,
                flexibility_days=rng.randint(0, 2),
                interest_tags=rng.sample(INTEREST_POOL, rng.randint(2, 4)),
                personality_tags=rng.sample(PERSONALITY_POOL, rng.randint(2, 3)),
                travel_pace=rng.choice(PACES),
                accommodation_pref=rng.choice(ACCOMS),
                transport_pref=rng.choice(TRANSPORTS),
                wake_up_habit=rng.choice(WAKES),
                smoking_ok=rng.random() < 0.25,
            )
        )
    return profiles


def run_benchmark(scales=(15, 30, 50), trials=15, team_size=4):
    constraints = TeamingConstraints(
        team_size=team_size,
        min_overlap_days=2,
        min_credit_score=75.0,
        alpha_fairness=0.65,
    )
    summary = []

    for n in scales:
        buckets = {
            "Random": [],
            "Greedy-Avg": [],
            "Hybrid-AGA": [],
        }
        for t in range(trials):
            candidates = generate_synthetic_candidates(n, seed=1000 * n + t)
            sim_matrix = build_similarity_matrix(candidates)
            buckets["Random"].append(
                optimize_team_random(0, candidates, sim_matrix, constraints, seed=t)
            )
            buckets["Greedy-Avg"].append(
                optimize_team_greedy(0, candidates, sim_matrix, constraints)
            )
            buckets["Hybrid-AGA"].append(
                optimize_team_hybrid_aga(0, candidates, sim_matrix, constraints, seed=t)
            )

        for alg_name, rows in buckets.items():
            summary.append(
                {
                    "scale_n": n,
                    "algorithm": alg_name,
                    "objective": round(statistics.mean(r["objective"] for r in rows), 2),
                    "compatibility": round(statistics.mean(r["compatibility_score"] for r in rows), 2),
                    "avg_pair": round(statistics.mean(r["avg_score"] for r in rows), 2),
                    "least_misery": round(statistics.mean(r["min_pair_score"] for r in rows), 2),
                    "overlap_days": round(statistics.mean(r["common_overlap_days"] for r in rows), 2),
                    "feasible_rate_pct": round(
                        100.0 * sum(1 for r in rows if r["feasible"]) / len(rows), 1
                    ),
                    "elapsed_ms": round(statistics.mean(r["elapsed_ms"] for r in rows), 2),
                }
            )

    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
    os.makedirs(out_dir, exist_ok=True)

    with open(os.path.join(out_dir, "teaming_benchmark.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    md_lines = [
        "# 多约束智能组队算法对比实验结果",
        "",
        f"实验设置：团队人数 `k={team_size}`，最小共同重合天数 `>=2`，最低信用分 `>=75`，混合公平系数 `alpha=0.65`，每个规模重复 `{trials}` 次取均值。",
        "",
        "| 候选池规模 N | 算法 | 综合目标分 | 混合兼容性 | 平均匹配度 | 短板下界(LM) | 共同重合天数 | 硬约束满足率 | 平均耗时(ms) |",
        "| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for r in summary:
        md_lines.append(
            f"| {r['scale_n']} | {r['algorithm']} | {r['objective']} | {r['compatibility']} "
            f"| {r['avg_pair']} | {r['least_misery']} | {r['overlap_days']} "
            f"| {r['feasible_rate_pct']}% | {r['elapsed_ms']} |"
        )

    md_path = os.path.join(out_dir, "teaming_benchmark.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines) + "\n")

    print("\n".join(md_lines))


if __name__ == "__main__":
    run_benchmark()
