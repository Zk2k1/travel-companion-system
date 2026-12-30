"""
基于群体兼容性的多约束智能组队优化算法 (模块 8)

参考文献依据:
- [1] Dara et al. (2020) & [8] Masthoff & Delić (2022):
      群组推荐聚合策略 — Average (平均效用) + Least Misery (最小痛苦/短板抑制) 混合目标函数
- [14] 卫晨等 (2025): 自适应遗传算法 (Adaptive Genetic Algorithm) 在多约束旅游组合优化中的应用

提供三种可对比算法，既用于线上智能组队，也用于论文第四/五章对比实验:
1. Random Baseline (随机组队)
2. Greedy-Avg Baseline (单维均值贪心)
3. Hybrid-AGA (本课题核心: 多约束混合公平聚合 + 自适应遗传与局部搜索优化)
"""
from dataclasses import dataclass
from datetime import timedelta
import random
import time
from typing import Any, Dict, List, Optional, Tuple

from app.algorithms.partner_matcher import CandidateProfile, compute_pair_match


@dataclass
class TeamingConstraints:
    team_size: int = 4
    min_overlap_days: int = 2
    min_credit_score: float = 70.0
    alpha_fairness: float = 0.65  # 0.65 * Average + 0.35 * Least Misery (Masthoff & Delić [8])


def build_similarity_matrix(candidates: List[CandidateProfile]) -> Dict[Tuple[int, int], Dict[str, Any]]:
    matrix: Dict[Tuple[int, int], Dict[str, Any]] = {}
    n = len(candidates)
    for i in range(n):
        for j in range(i + 1, n):
            res = compute_pair_match(candidates[i], candidates[j])
            matrix[(i, j)] = res
            matrix[(j, i)] = res
    return matrix


def evaluate_group(
    indices: List[int],
    candidates: List[CandidateProfile],
    sim_matrix: Dict[Tuple[int, int], Dict[str, Any]],
    constraints: TeamingConstraints,
) -> Dict[str, Any]:
    """评估候选团队的群体兼容性、时间共同交集、预算兼容度与约束惩罚。"""
    k = len(indices)
    if k < 2:
        return {
            "objective": 0.0,
            "avg_score": 0.0,
            "min_pair_score": 0.0,
            "common_overlap_days": 0,
            "budget_overlap": 0,
            "feasible": False,
        }

    pair_scores: List[float] = []
    for i in range(k):
        for j in range(i + 1, k):
            pair_scores.append(sim_matrix[(indices[i], indices[j])]["total_score"])

    avg_score = sum(pair_scores) / len(pair_scores)
    min_pair_score = min(pair_scores)

    # 全体成员的共同可出行时间交集（含弹性天数）
    group = [candidates[idx] for idx in indices]
    common_start = max(c.start_date - timedelta(days=c.flexibility_days) for c in group)
    common_end = min(c.end_date + timedelta(days=c.flexibility_days) for c in group)
    common_overlap_days = max(0, (common_end - common_start).days + 1)

    # 全体成员的共同预算交集
    b_low = max(c.budget_min for c in group)
    b_high = min(c.budget_max for c in group)
    budget_overlap = max(0, b_high - b_low)

    # 信用分约束检查
    min_credit = min(c.credit_score for c in group)

    # Masthoff & Delić [8] 混合聚合基础分: alpha * Average + (1 - alpha) * Least Misery
    base_compatibility = (
        constraints.alpha_fairness * avg_score
        + (1.0 - constraints.alpha_fairness) * min_pair_score
    )

    # 多约束硬/软惩罚项
    penalty = 0.0
    feasible = True
    if common_overlap_days < constraints.min_overlap_days:
        feasible = False
        penalty += (constraints.min_overlap_days - common_overlap_days) * 14.0
    if budget_overlap <= 0:
        feasible = False
        penalty += 12.0
    if min_credit < constraints.min_credit_score:
        feasible = False
        penalty += (constraints.min_credit_score - min_credit) * 0.8

    objective = round(max(0.0, base_compatibility - penalty), 2)
    return {
        "objective": objective,
        "compatibility_score": round(base_compatibility, 2),
        "avg_score": round(avg_score, 2),
        "min_pair_score": round(min_pair_score, 2),
        "common_overlap_days": common_overlap_days,
        "budget_overlap": budget_overlap,
        "feasible": feasible,
        "common_start": str(common_start) if common_overlap_days > 0 else None,
        "common_end": str(common_end) if common_overlap_days > 0 else None,
    }


def optimize_team_random(
    anchor_idx: int,
    candidates: List[CandidateProfile],
    sim_matrix: Dict[Tuple[int, int], Dict[str, Any]],
    constraints: TeamingConstraints,
    seed: Optional[int] = None,
) -> Dict[str, Any]:
    """基线算法 1：随机组队（从候选池中随机挑选 k-1 名旅伴）。"""
    t0 = time.perf_counter()
    rng = random.Random(seed)
    pool = [i for i in range(len(candidates)) if i != anchor_idx]
    k = min(constraints.team_size, len(candidates))
    chosen = [anchor_idx] + rng.sample(pool, max(0, k - 1))
    metrics = evaluate_group(chosen, candidates, sim_matrix, constraints)
    metrics["indices"] = chosen
    metrics["algorithm"] = "random"
    metrics["elapsed_ms"] = round((time.perf_counter() - t0) * 1000, 3)
    return metrics


def optimize_team_greedy(
    anchor_idx: int,
    candidates: List[CandidateProfile],
    sim_matrix: Dict[Tuple[int, int], Dict[str, Any]],
    constraints: TeamingConstraints,
) -> Dict[str, Any]:
    """基线算法 2：单维均值贪心（仅按与发起人的两两匹配度 Top-(k-1) 选取）。"""
    t0 = time.perf_counter()
    pool = [i for i in range(len(candidates)) if i != anchor_idx]
    pool.sort(key=lambda idx: sim_matrix[(anchor_idx, idx)]["total_score"], reverse=True)
    k = min(constraints.team_size, len(candidates))
    chosen = [anchor_idx] + pool[: max(0, k - 1)]
    metrics = evaluate_group(chosen, candidates, sim_matrix, constraints)
    metrics["indices"] = chosen
    metrics["algorithm"] = "greedy_avg"
    metrics["elapsed_ms"] = round((time.perf_counter() - t0) * 1000, 3)
    return metrics


def optimize_team_hybrid_aga(
    anchor_idx: int,
    candidates: List[CandidateProfile],
    sim_matrix: Dict[Tuple[int, int], Dict[str, Any]],
    constraints: TeamingConstraints,
    population_size: int = 36,
    generations: int = 45,
    seed: Optional[int] = 42,
) -> Dict[str, Any]:
    """
    核心算法：多约束混合公平聚合 + 自适应遗传与局部搜索优化 (Hybrid-AGA)
    - 当候选规模较小时可直接结合精英局部搜索收敛至全局最优；
    - 遗传阶段参考卫晨等 [14]，根据种群适应度分布自适应调整交叉/变异概率。
    """
    t0 = time.perf_counter()
    rng = random.Random(seed)
    n = len(candidates)
    k = min(constraints.team_size, n)
    others = [i for i in range(n) if i != anchor_idx]

    if k <= 1 or not others:
        metrics = evaluate_group([anchor_idx], candidates, sim_matrix, constraints)
        metrics["indices"] = [anchor_idx]
        metrics["algorithm"] = "hybrid_aga"
        metrics["elapsed_ms"] = round((time.perf_counter() - t0) * 1000, 3)
        return metrics

    need = k - 1
    if len(others) <= need:
        chosen = [anchor_idx] + others
        metrics = evaluate_group(chosen, candidates, sim_matrix, constraints)
        metrics["indices"] = chosen
        metrics["algorithm"] = "hybrid_aga"
        metrics["elapsed_ms"] = round((time.perf_counter() - t0) * 1000, 3)
        return metrics

    # 初始化种群：注入 1 个贪心精英 + 其余随机可行解
    sorted_others = sorted(others, key=lambda idx: sim_matrix[(anchor_idx, idx)]["total_score"], reverse=True)
    population: List[List[int]] = [sorted_others[:need]]
    while len(population) < population_size:
        population.append(rng.sample(others, need))

    def fitness(gene: List[int]) -> float:
        return evaluate_group([anchor_idx] + gene, candidates, sim_matrix, constraints)["objective"]

    best_gene = population[0]
    best_fit = fitness(best_gene)

    for _ in range(generations):
        scored = [(fitness(g), g) for g in population]
        scored.sort(key=lambda x: x[0], reverse=True)

        if scored[0][0] > best_fit:
            best_fit = scored[0][0]
            best_gene = list(scored[0][1])

        fits = [s[0] for s in scored]
        f_max = fits[0]
        f_avg = sum(fits) / len(fits)

        # 精英保留前 4 个
        next_pop: List[List[int]] = [list(s[1]) for s in scored[:4]]

        while len(next_pop) < population_size:
            # 锦标赛选择
            p1_fit, p1 = max(rng.sample(scored, min(3, len(scored))), key=lambda x: x[0])
            p2_fit, p2 = max(rng.sample(scored, min(3, len(scored))), key=lambda x: x[0])

            # 自适应交叉概率 Pc (卫晨等 [14])
            f_prime = max(p1_fit, p2_fit)
            pc = 0.85 if f_prime < f_avg else 0.85 - 0.30 * ((f_prime - f_avg) / max(1e-6, f_max - f_avg))

            if rng.random() < pc:
                pool_union = list(dict.fromkeys(p1 + p2))
                child = rng.sample(pool_union, need) if len(pool_union) >= need else list(p1)
            else:
                child = list(p1)

            # 自适应变异概率 Pm
            c_fit = fitness(child)
            pm = 0.28 if c_fit < f_avg else 0.28 - 0.18 * ((c_fit - f_avg) / max(1e-6, f_max - f_avg))
            if rng.random() < pm:
                unused = [x for x in others if x not in child]
                if unused:
                    replace_pos = rng.randrange(need)
                    child[replace_pos] = rng.choice(unused)

            next_pop.append(child)

        population = next_pop

    # 1-swap 局部搜索精修，进一步消除局部短板
    improved = True
    while improved:
        improved = False
        unused = [x for x in others if x not in best_gene]
        for pos in range(need):
            for cand in unused:
                trial = list(best_gene)
                trial[pos] = cand
                t_fit = fitness(trial)
                if t_fit > best_fit + 1e-6:
                    best_fit = t_fit
                    best_gene = trial
                    improved = True
                    break
            if improved:
                break

    chosen = [anchor_idx] + best_gene
    metrics = evaluate_group(chosen, candidates, sim_matrix, constraints)
    metrics["indices"] = chosen
    metrics["algorithm"] = "hybrid_aga"
    metrics["elapsed_ms"] = round((time.perf_counter() - t0) * 1000, 3)
    return metrics
