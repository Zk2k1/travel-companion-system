"""初始化 Phase 1 演示数据（幂等执行，可安全重复运行）。"""
from datetime import date
from decimal import Decimal
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import select

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models import Attraction, Destination, TravelPlan, User, UserPreference, UserVacation


def seed():
    db = SessionLocal()
    try:
        # 1. 初始化用户（1 管理员 + 3 普通演示用户）
        demo_users = [
            {
                "username": "admin",
                "email": "admin@travel.local",
                "password": "admin123",
                "nickname": "系统管理员",
                "city": "杭州",
                "role": "admin",
                "gender": "unknown",
                "bio": "负责目的地库维护、安全举报处理与平台数据监控。",
                "pref": {
                    "interest_tags": ["历史人文", "美食探店"],
                    "budget_min": 2000,
                    "budget_max": 6000,
                    "travel_pace": "moderate",
                    "accommodation_pref": "comfort",
                    "transport_pref": "public",
                    "wake_up_habit": "normal",
                    "smoking_ok": False,
                    "personality_tags": ["擅长做攻略", "AA爽快"],
                },
            },
            {
                "username": "alice",
                "email": "alice@travel.local",
                "password": "123456",
                "nickname": "林小鹿",
                "city": "杭州",
                "role": "user",
                "gender": "female",
                "age": 22,
                "bio": "喜欢慢节奏摄影和探店，计划五一去云南看苍山洱海。",
                "pref": {
                    "interest_tags": ["摄影", "美食探店", "自然风光"],
                    "budget_min": 2500,
                    "budget_max": 4500,
                    "travel_pace": "relaxed",
                    "accommodation_pref": "comfort",
                    "transport_pref": "charter",
                    "wake_up_habit": "normal",
                    "smoking_ok": False,
                    "personality_tags": ["随和好沟通", "会拍照", "AA爽快"],
                },
            },
            {
                "username": "bob",
                "email": "bob@travel.local",
                "password": "123456",
                "nickname": "陈行者",
                "city": "上海",
                "role": "user",
                "gender": "male",
                "age": 24,
                "bio": "资深自驾与徒步爱好者，有3年驾龄，爱规划路线。",
                "pref": {
                    "interest_tags": ["徒步露营", "自然风光", "自驾公路", "摄影"],
                    "budget_min": 2000,
                    "budget_max": 5000,
                    "travel_pace": "moderate",
                    "accommodation_pref": "comfort",
                    "transport_pref": "self_drive",
                    "wake_up_habit": "early_bird",
                    "smoking_ok": False,
                    "personality_tags": ["会开车", "擅长做攻略", "AA爽快"],
                },
            },
            {
                "username": "claire",
                "email": "claire@travel.local",
                "password": "123456",
                "nickname": "苏念",
                "city": "南京",
                "role": "user",
                "gender": "female",
                "age": 23,
                "bio": "博物馆与城市漫游控，热爱记录旅行vlog。",
                "pref": {
                    "interest_tags": ["历史人文", "博物馆", "城市漫游", "美食探店"],
                    "budget_min": 1800,
                    "budget_max": 3800,
                    "travel_pace": "moderate",
                    "accommodation_pref": "budget",
                    "transport_pref": "public",
                    "wake_up_habit": "normal",
                    "smoking_ok": False,
                    "personality_tags": ["随和好沟通", "预算敏感"],
                },
            },
        ]

        user_map = {}
        for item in demo_users:
            user = db.execute(select(User).where(User.username == item["username"])).scalar_one_or_none()
            if not user:
                user = User(
                    username=item["username"],
                    email=item["email"],
                    password_hash=hash_password(item["password"]),
                    nickname=item["nickname"],
                    city=item["city"],
                    role=item["role"],
                    gender=item["gender"],
                    age=item.get("age"),
                    bio=item["bio"],
                    status="active",
                )
                db.add(user)
                db.flush()
                db.add(UserPreference(user_id=user.id, **item["pref"]))
            user_map[item["username"]] = user

        # 2. 初始化假期数据
        vacations_seed = [
            ("alice", "2027五一黄金周", date(2027, 5, 1), date(2027, 5, 5), 1, "可提前一天请年假"),
            ("bob", "五一连休", date(2027, 4, 30), date(2027, 5, 5), 2, "弹性较好，可拼假"),
            ("claire", "清明小长假", date(2027, 4, 3), date(2027, 4, 6), 0, "周二必须返校"),
        ]
        for uname, title, sd, ed, flex, note in vacations_seed:
            u = user_map[uname]
            exists = db.execute(
                select(UserVacation).where(UserVacation.user_id == u.id, UserVacation.title == title)
            ).scalar_one_or_none()
            if not exists:
                db.add(
                    UserVacation(
                        user_id=u.id,
                        title=title,
                        start_date=sd,
                        end_date=ed,
                        flexibility_days=flex,
                        constraint_note=note,
                        status="available",
                    )
                )

        # 3. 初始化热门目的地与景点基础库
        destinations_seed = [
            {
                "name": "大理",
                "province": "云南省",
                "category": "nature",
                "avg_daily_budget": 550,
                "best_seasons": ["春", "秋", "冬"],
                "tags": ["苍山洱海", "慢生活", "摄影圣地", "古城"],
                "description": "风花雪月之城，适合环洱海骑行、古镇发呆与慢节奏结伴旅行。",
                "is_hot": True,
                "attractions": [
                    ("洱海生态廊道", "自然风光", 0, 3.5, "全天开放", "大理市洱海西岸", "租电动车或观光车沿湖骑行", ["摄影", "骑行"]),
                    ("大理古城", "历史人文", 0, 3.0, "全天开放", "大理市一塔路42号", "大理站乘崇圣寺三塔专线直达", ["美食", "夜景"]),
                    ("喜洲古镇", "历史人文", 0, 2.5, "全天开放", "大理市喜洲镇", "古城北门乘中巴约35分钟", ["麦田", "白族民居"]),
                ],
            },
            {
                "name": "杭州",
                "province": "浙江省",
                "category": "leisure",
                "avg_daily_budget": 500,
                "best_seasons": ["春", "秋"],
                "tags": ["西湖十景", "江南水乡", "茶文化", "城市漫游"],
                "description": "人间天堂，湖光山色与现代都市交融，交通便利适合周末及小长假结伴。",
                "is_hot": True,
                "attractions": [
                    ("西湖风景名胜区", "自然风光", 0, 4.0, "全天开放", "杭州市西湖区龙井路1号", "地铁1号线龙翔桥站步行可达", ["漫步", "摄影"]),
                    ("灵隐寺与飞来峰", "历史人文", 75, 3.0, "07:00-18:00", "杭州市西湖区法云弄1号", "公交7路或地铁转灵隐专线", ["人文", "祈福"]),
                    ("西溪国家湿地公园", "自然风光", 80, 3.5, "07:30-18:30", "杭州市西湖区天目山路518号", "地铁3号线西溪湿地南站", ["生态", "摇橹船"]),
                ],
            },
            {
                "name": "成都",
                "province": "四川省",
                "category": "city",
                "avg_daily_budget": 480,
                "best_seasons": ["春", "秋"],
                "tags": ["美食之都", "大熊猫", "茶馆文化", "川西门户"],
                "description": "安逸巴适的天府之国，火锅串串与厚重三国文化并存。",
                "is_hot": True,
                "attractions": [
                    ("成都大熊猫繁育研究基地", "自然生态", 55, 3.5, "07:30-18:00", "成都市成华区熊猫大道1375号", "地铁3号线熊猫大道站换乘摆渡车", ["亲子", "打卡"]),
                    ("武侯祠与锦里", "历史人文", 50, 3.0, "09:00-18:00", "成都市武侯区武侯祠大街231号", "地铁3号线高升桥站", ["历史", "美食"]),
                    ("宽窄巷子", "城市漫游", 0, 2.0, "全天开放", "成都市青羊区金河路口", "地铁4号线宽窄巷子站直达", ["茶馆", "文创"]),
                ],
            },
            {
                "name": "西安",
                "province": "陕西省",
                "category": "culture",
                "avg_daily_budget": 450,
                "best_seasons": ["春", "秋"],
                "tags": ["十三朝古都", "博物馆", "碳水天堂", "盛唐夜景"],
                "description": "历史文化爱好者的首选，串联兵马俑、陕历博与大唐不夜城。",
                "is_hot": True,
                "attractions": [
                    ("秦始皇帝陵博物院", "历史人文", 120, 4.0, "08:30-17:00", "西安市临潼区秦陵北路", "地铁9号线华清池站换乘613路", ["世界遗产", "必去"]),
                    ("陕西历史博物馆", "博物馆", 0, 3.0, "09:00-17:30", "西安市雁塔区小寨东路91号", "地铁2/3号线小寨站", ["免费预约", "文物"]),
                    ("大唐不夜城", "夜景打卡", 0, 2.5, "18:00-23:00", "西安市雁塔区慈恩路46号", "地铁4号线大唐芙蓉园站", ["汉服", "夜游"]),
                ],
            },
            {
                "name": "厦门",
                "province": "福建省",
                "category": "island",
                "avg_daily_budget": 520,
                "best_seasons": ["春", "秋", "冬"],
                "tags": ["文艺海岛", "鼓浪屿", "环岛骑行", "海鲜"],
                "description": "清新浪漫的海上花园城市，适合好友结伴环岛漫游与美食打卡。",
                "is_hot": True,
                "attractions": [
                    ("鼓浪屿", "海岛人文", 35, 5.0, "全天(轮渡定时)", "厦门市思明区鼓浪屿", "厦鼓码头乘船约20分钟", ["建筑", "文艺"]),
                    ("环岛路木栈道", "海滨风光", 0, 2.5, "全天开放", "厦门市思明区环岛南路", "公交29路或共享单车骑行", ["日落", "骑行"]),
                    ("沙坡尾艺术西区", "城市漫游", 0, 2.0, "10:00-22:00", "厦门市思明区沙坡尾", "公交至中华儿女美术馆站", ["市集", "探店"]),
                ],
            },
            {
                "name": "三亚",
                "province": "海南省",
                "category": "island",
                "avg_daily_budget": 750,
                "best_seasons": ["冬", "春"],
                "tags": ["热带海滩", "潜水冲浪", "免税购物", "度假"],
                "description": "阳光沙滩与蔚蓝海岸，适合冬季避寒及水上运动结伴拼车拼房。",
                "is_hot": False,
                "attractions": [
                    ("蜈支洲岛", "海岛度假", 140, 5.0, "08:00-17:30", "三亚市海棠区林旺镇", "打车或28路公交至蜈支洲岛码头", ["潜水", "玻璃海"]),
                    ("亚龙湾热带天堂森林公园", "自然风光", 158, 3.5, "07:30-17:30", "三亚市吉阳区亚龙湾路", "公交15/25路可达", ["雨林", "海景"]),
                    ("椰梦长廊", "海滨风光", 0, 2.0, "全天开放", "三亚市天涯区三亚湾路", "公交8路沿线多站下车", ["日落", "免费"]),
                ],
            },
        ]

        dest_map = {}
        for d in destinations_seed:
            dest = db.execute(select(Destination).where(Destination.name == d["name"])).scalar_one_or_none()
            if not dest:
                dest = Destination(
                    name=d["name"],
                    province=d["province"],
                    country="中国",
                    category=d["category"],
                    avg_daily_budget=d["avg_daily_budget"],
                    best_seasons=d["best_seasons"],
                    tags=d["tags"],
                    description=d["description"],
                    is_hot=d["is_hot"],
                )
                db.add(dest)
                db.flush()
                for a_name, a_cat, price, hours, open_t, addr, trans, a_tags in d["attractions"]:
                    db.add(
                        Attraction(
                            destination_id=dest.id,
                            name=a_name,
                            category=a_cat,
                            ticket_price=Decimal(str(price)),
                            suggested_hours=Decimal(str(hours)),
                            open_time=open_t,
                            address=addr,
                            transport_info=trans,
                            tags=a_tags,
                        )
                    )
            dest_map[d["name"]] = dest

        # 4. 初始化示例旅行计划
        plans_seed = [
            (
                "alice",
                "五一大理慢节奏环洱海摄影小队",
                "大理",
                date(2027, 5, 1),
                date(2027, 5, 5),
                2800,
                4200,
                4,
                "想找2-3个喜欢拍照、不抽烟、节奏轻松的小伙伴一起环洱海打卡咖啡馆和喜洲麦田。",
            ),
            (
                "bob",
                "五一云南大理苍山徒步+自驾拼车",
                "大理",
                date(2027, 4, 30),
                date(2027, 5, 4),
                2500,
                4500,
                4,
                "本人会开车，计划租SUV环洱海并走半天苍山轻徒步，欢迎好沟通的伙伴拼车AA。",
            ),
            (
                "claire",
                "清明西安博物馆与盛唐夜景深度游",
                "西安",
                date(2027, 4, 3),
                date(2027, 4, 6),
                1800,
                3200,
                3,
                "重点逛陕历博、兵马俑和大唐不夜城，晚上一起吃碳水美食，预算友好。",
            ),
            (
                "alice",
                "周末杭州西湖灵隐寺轻漫游",
                "杭州",
                date(2027, 3, 20),
                date(2027, 3, 22),
                1000,
                1800,
                3,
                "趁春茶上市去西湖和龙井村逛逛，边走边拍。",
            ),
        ]
        for uname, title, dest_name, sd, ed, bmin, bmax, size, notes in plans_seed:
            u = user_map[uname]
            exists = db.execute(
                select(TravelPlan).where(TravelPlan.user_id == u.id, TravelPlan.title == title)
            ).scalar_one_or_none()
            if not exists:
                db.add(
                    TravelPlan(
                        user_id=u.id,
                        title=title,
                        destination_id=dest_map[dest_name].id if dest_name in dest_map else None,
                        destination_name=dest_name,
                        start_date=sd,
                        end_date=ed,
                        budget_min=bmin,
                        budget_max=bmax,
                        target_size=size,
                        notes=notes,
                        status="open",
                    )
                )

        db.commit()
        print("Seed Phase 1 completed successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
