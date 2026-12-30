from fastapi.testclient import TestClient

from app.core.database import SessionLocal
from app.main import app
from app.models.team import Team

client = TestClient(app)


def _login(username: str, password: str) -> dict:
    res = client.post("/api/v1/auth/login", json={"username": username, "password": password})
    assert res.status_code == 200, res.text
    token = res.json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_phase2_ai_matching_teaming_and_recruitment():
    alice_headers = _login("alice", "123456")
    bob_headers = _login("bob", "123456")
    created_team_id = None

    try:
        # 1. 模块 5: AI 需求解析 (支持 DeepSeek 或规则兜底)
        ai_res = client.post(
            "/api/v1/ai/parse-demand",
            headers=alice_headers,
            json={
                "raw_text": "五一想去云南大理玩5天，预算3000-4500元，喜欢摄影、美食探店和慢节奏环洱海，找3个不抽烟的搭子。"
            },
        )
        assert ai_res.status_code == 200, ai_res.text
        parsed = ai_res.json()["data"]["parsed"]
        assert parsed["destination_name"] == "大理"
        assert parsed["budget_max"] >= parsed["budget_min"]

        # 获取 alice 的公开大理计划
        plans_res = client.get("/api/v1/plans/mine", headers=alice_headers)
        assert plans_res.status_code == 200
        dali_plan = next(p for p in plans_res.json()["data"] if p["destination_name"] == "大理")

        # 2. 模块 7: 智能伙伴推荐
        match_res = client.post(
            "/api/v1/matching/partners",
            headers=alice_headers,
            json={"plan_id": dali_plan["id"], "top_k": 5, "same_destination_only": True},
        )
        assert match_res.status_code == 200, match_res.text
        recs = match_res.json()["data"]["recommendations"]
        assert len(recs) >= 1
        assert "explanation" in recs[0]
        assert 0 <= recs[0]["total_score"] <= 100

        # 3. 模块 8: 多约束智能组队 (Hybrid-AGA + 基线对比)
        team_opt_res = client.post(
            "/api/v1/matching/teams",
            headers=alice_headers,
            json={
                "plan_id": dali_plan["id"],
                "team_size": 4,
                "min_overlap_days": 2,
                "min_credit_score": 70,
                "alpha_fairness": 0.65,
            },
        )
        assert team_opt_res.status_code == 200, team_opt_res.text
        opt_data = team_opt_res.json()["data"]
        assert len(opt_data["optimal_team"]["members"]) == 4
        assert len(opt_data["algorithm_comparison"]) == 3

        # 4. 模块 9: 团队创建、入队申请与队长审核
        create_team_res = client.post(
            "/api/v1/teams",
            headers=alice_headers,
            json={
                "plan_id": dali_plan["id"],
                "name": "Phase2自动化测试小队",
                "destination_name": "大理",
                "start_date": "2027-05-01",
                "end_date": "2027-05-05",
                "budget_per_person": 3500,
                "max_members": 4,
                "compatibility_score": opt_data["optimal_team"]["compatibility_score"],
                "description": "自动化集成测试团队",
            },
        )
        assert create_team_res.status_code == 201, create_team_res.text
        created_team_id = create_team_res.json()["data"]["id"]

        # bob 申请加入
        apply_res = client.post(
            f"/api/v1/teams/{created_team_id}/applications",
            headers=bob_headers,
            json={"type": "apply", "message": "我会开车，期待一起拼车"},
        )
        assert apply_res.status_code == 201, apply_res.text
        app_id = apply_res.json()["data"]["id"]

        # alice 审核通过
        review_res = client.put(
            f"/api/v1/teams/{created_team_id}/applications/{app_id}",
            headers=alice_headers,
            json={"status": "approved"},
        )
        assert review_res.status_code == 200, review_res.text
        assert review_res.json()["data"]["status"] == "approved"
    finally:
        if created_team_id is not None:
            db = SessionLocal()
            try:
                t = db.get(Team, created_team_id)
                if t:
                    db.delete(t)
                    db.commit()
            finally:
                db.close()
