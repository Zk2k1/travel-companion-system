"""补充 Phase 2 模拟用户与公开旅行计划，丰富智能匹配与多约束组队候选池（幂等可重复运行）。"""
from datetime import date
from decimal import Decimal
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import select

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models import Destination, TravelPlan, User, UserPreference, UserVacation


def seed_phase2():
    db = SessionLocal()
    try:
        dests = {d.name: d.id for d in db.execute(select(Destination)).scalars().all()}

        extra_users = [
            ("david", "周屿", "苏州", "male", 25, 96.5,
             ["摄影", "自然风光", "城市漫游"], ["会拍照", "随和好沟通", "AA爽快"],
             2600, 4400, "relaxed", "comfort", "charter", "normal", False,
             "五一大理洱海日落与古镇漫步", "大理", date(2027, 5, 1), date(2027, 5, 5), 1),
            ("emma", "顾星晚", "杭州", "female", 23, 98.0,
             ["摄影", "美食探店", "历史人文"], ["擅长做攻略", "随和好沟通"],
             2400, 4000, "relaxed", "comfort", "public", "normal", False,
             "五一苍山洱海咖啡馆与白族扎染体验", "大理", date(2027, 5, 1), date(2027, 5, 4), 1),
            ("frank", "陆远", "北京", "male", 27, 91.0,
             ["徒步露营", "自驾公路", "自然风光"], ["会开车", "早起星人"],
             3000, 5500, "intensive", "budget", "self_drive", "early_bird", True,
             "五一云南高强度徒步与环线自驾", "大理", date(2027, 4, 29), date(2027, 5, 3), 0),
            ("grace", "沈青", "成都", "female", 24, 99.0,
             ["摄影", "自然风光", "美食探店", "城市漫游"], ["会拍照", "AA爽快", "随和好沟通"],
             2800, 4600, "moderate", "comfort", "charter", "normal", False,
             "五一大理慢旅拍+喜洲稻田骑行", "大理", date(2027, 5, 1), date(2027, 5, 5), 2),
            ("henry", "许明轩", "广州", "male", 26, 88.0,
             ["海岛度假", "美食探店", "夜市打卡"], ["夜猫子", "随和好沟通"],
             4500, 7500, "relaxed", "luxury", "charter", "night_owl", True,
             "五一大理高端民宿度假放空游", "大理", date(2027, 5, 2), date(2027, 5, 6), 0),
            ("iris", "江晚", "武汉", "female", 22, 95.0,
             ["历史人文", "博物馆", "美食探店"], ["擅长做攻略", "预算敏感"],
             1600, 3000, "moderate", "budget", "public", "normal", False,
             "清明西安兵马俑与博物馆深度讲解", "西安", date(2027, 4, 3), date(2027, 4, 6), 1),
        ]

        for (
            uname, nick, city, gender, age, credit,
            interests, personality, bmin, bmax, pace, accom, trans, wake, smoke,
            ptitle, pdest, sd, ed, flex
        ) in extra_users:
            user = db.execute(select(User).where(User.username == uname)).scalar_one_or_none()
            if not user:
                user = User(
                    username=uname,
                    email=f"{uname}@travel.local",
                    password_hash=hash_password("123456"),
                    nickname=nick,
                    city=city,
                    gender=gender,
                    age=age,
                    role="user",
                    status="active",
                    credit_score=Decimal(str(credit)),
                    bio=f"来自{city}，热爱{'、'.join(interests[:2])}。",
                )
                db.add(user)
                db.flush()
                db.add(
                    UserPreference(
                        user_id=user.id,
                        interest_tags=interests,
                        personality_tags=personality,
                        budget_min=bmin,
                        budget_max=bmax,
                        travel_pace=pace,
                        accommodation_pref=accom,
                        transport_pref=trans,
                        wake_up_habit=wake,
                        smoking_ok=smoke,
                    )
                )
                db.add(
                    UserVacation(
                        user_id=user.id,
                        title="2027节假日出行窗口",
                        start_date=sd,
                        end_date=ed,
                        flexibility_days=flex,
                        status="available",
                    )
                )

            plan_exists = db.execute(
                select(TravelPlan).where(TravelPlan.user_id == user.id, TravelPlan.title == ptitle)
            ).scalar_one_or_none()
            if not plan_exists:
                db.add(
                    TravelPlan(
                        user_id=user.id,
                        title=ptitle,
                        destination_id=dests.get(pdest),
                        destination_name=pdest,
                        start_date=sd,
                        end_date=ed,
                        budget_min=bmin,
                        budget_max=bmax,
                        target_size=4,
                        notes=f"期望寻找节奏合拍、信用良好的旅伴一起前往{pdest}。",
                        status="open",
                    )
                )

        db.commit()
        print("Seed Phase 2 candidate pool completed successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_phase2()
