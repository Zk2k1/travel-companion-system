import uuid

from fastapi.testclient import TestClient

from app.core.database import SessionLocal
from app.main import app
from app.models.user import User

client = TestClient(app)


def test_phase1_full_flow():
    suffix = uuid.uuid4().hex[:8]
    username = f"testuser_{suffix}"
    email = f"{username}@example.com"
    created_user_id = None

    try:
        # 1. 注册新用户
        reg_res = client.post(
            "/api/v1/auth/register",
            json={
                "username": username,
                "email": email,
                "password": "password123",
                "nickname": "测试旅伴",
                "city": "杭州",
            },
        )
        assert reg_res.status_code == 201, reg_res.text
        token = reg_res.json()["data"]["access_token"]
        created_user_id = reg_res.json()["data"]["user"]["id"]
        headers = {"Authorization": f"Bearer {token}"}

        # 2. 登录与获取个人资料
        login_res = client.post(
            "/api/v1/auth/login",
            json={"username": username, "password": "password123"},
        )
        assert login_res.status_code == 200
        me_res = client.get("/api/v1/users/me", headers=headers)
        assert me_res.status_code == 200
        assert me_res.json()["data"]["username"] == username

        # 3. RBAC 校验：普通用户禁止访问管理员接口
        forbidden_res = client.get("/api/v1/admin/users", headers=headers)
        assert forbidden_res.status_code == 403

        # 4. 偏好画像保存与读取
        pref_put = client.put(
            "/api/v1/preferences/me",
            headers=headers,
            json={
                "interest_tags": ["摄影", "美食探店"],
                "budget_min": 2000,
                "budget_max": 4500,
                "travel_pace": "relaxed",
                "accommodation_pref": "comfort",
                "transport_pref": "public",
                "wake_up_habit": "normal",
                "smoking_ok": False,
                "personality_tags": ["随和好沟通"],
            },
        )
        assert pref_put.status_code == 200
        assert "摄影" in pref_put.json()["data"]["interest_tags"]

        # 5. 假期时间增查删
        vac_post = client.post(
            "/api/v1/vacations",
            headers=headers,
            json={
                "title": "测试假期",
                "start_date": "2027-05-01",
                "end_date": "2027-05-05",
                "flexibility_days": 1,
                "constraint_note": "可拼假一天",
            },
        )
        assert vac_post.status_code == 201
        vac_id = vac_post.json()["data"]["id"]
        vac_list = client.get("/api/v1/vacations", headers=headers)
        assert vac_list.status_code == 200
        assert any(v["id"] == vac_id for v in vac_list.json()["data"])
        assert client.delete(f"/api/v1/vacations/{vac_id}", headers=headers).status_code == 200

        # 6. 旅游目的地库查询（验证种子数据）
        dest_list = client.get("/api/v1/destinations", params={"hot_only": True})
        assert dest_list.status_code == 200
        assert len(dest_list.json()["data"]) >= 1
        first_dest_id = dest_list.json()["data"][0]["id"]
        dest_detail = client.get(f"/api/v1/destinations/{first_dest_id}")
        assert dest_detail.status_code == 200
        assert len(dest_detail.json()["data"]["attractions"]) >= 1

        # 7. 旅行计划发布、更新与删除
        plan_post = client.post(
            "/api/v1/plans",
            headers=headers,
            json={
                "title": "测试大理结伴计划",
                "destination_name": "大理",
                "start_date": "2027-05-01",
                "end_date": "2027-05-04",
                "budget_min": 2200,
                "budget_max": 3800,
                "target_size": 4,
                "notes": "欢迎摄影同好",
            },
        )
        assert plan_post.status_code == 201
        plan_id = plan_post.json()["data"]["id"]
        assert plan_post.json()["data"]["destination_id"] is not None

        plan_upd = client.put(
            f"/api/v1/plans/{plan_id}",
            headers=headers,
            json={"status": "cancelled"},
        )
        assert plan_upd.status_code == 200
        assert plan_upd.json()["data"]["status"] == "cancelled"
        assert client.delete(f"/api/v1/plans/{plan_id}", headers=headers).status_code == 200
    finally:
        if created_user_id is not None:
            db = SessionLocal()
            try:
                user = db.get(User, created_user_id)
                if user:
                    db.delete(user)
                    db.commit()
            finally:
                db.close()
