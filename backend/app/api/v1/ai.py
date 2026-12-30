"""
模块 5: AI 需求解析 (基于 DeepSeek 指令遵循结构化 Prompt + 约束校验 + 离线规则兜底)
参考文献: [4] TravelPlanner (ICML 2024), [6] Zhang et al. (TOIS 2025)
"""
from datetime import date, timedelta
import re
import time
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, ok
from app.models.team import AiParseLog
from app.models.user import User
from app.schemas.phase2 import AiDemandParseRequest
from app.services.llm_service import deepseek_service

router = APIRouter(prefix="/ai", tags=["5. AI 需求解析"])

SYSTEM_PROMPT = """你是一个专业的结伴旅行需求结构化解析助手。
请将用户的自然语言旅行描述，严格解析为合法 JSON 对象（不要输出 Markdown 代码块），字段如下：
{
  "title": "简洁有吸引力的计划标题(15-28字)",
  "destination_name": "目的地城市名(如大理、西安、杭州、成都、厦门、三亚等)",
  "start_date": "YYYY-MM-DD 格式出发日期（默认以2027年为参考年份）",
  "end_date": "YYYY-MM-DD 格式返程日期",
  "budget_min": 整数预算下限(元),
  "budget_max": 整数预算上限(元),
  "target_size": 期望团队总人数(整数, 2-12),
  "interest_tags": ["兴趣标签数组，如摄影/美食探店/自然风光/历史人文/徒步露营/海岛度假/城市漫游/博物馆"],
  "travel_pace": "relaxed 或 moderate 或 intensive",
  "smoking_ok": false 或 true,
  "special_constraints": ["提取出的硬性或软性约束条件列表"]
}"""

KNOWN_DESTINATIONS = ["大理", "丽江", "杭州", "成都", "西安", "厦门", "三亚", "桂林", "青岛", "重庆", "川西", "新疆", "拉萨", "北京", "上海"]
INTEREST_KEYWORDS = {
    "摄影": ["摄影", "拍照", "出片", "打卡", "vlog", "旅拍"],
    "美食探店": ["美食", "探店", "吃", "火锅", "小吃", "咖啡"],
    "自然风光": ["自然", "山水", "洱海", "苍山", "看海", "日出", "日落", "风景"],
    "历史人文": ["历史", "古镇", "古城", "人文", "寺", "文化"],
    "徒步露营": ["徒步", "爬山", "露营", "户外"],
    "海岛度假": ["海岛", "潜水", "海滩", "冲浪", "海边"],
    "城市漫游": ["漫游", "citywalk", "闲逛", "慢生活", "慢节奏"],
    "博物馆": ["博物馆", "展览", "文物"],
    "自驾公路": ["自驾", "开车", "拼车", "租车"],
}


def _fallback_parse_chinese(raw_text: str) -> Dict[str, Any]:
    """当 DeepSeek API Key 未配置或网络不可用时，使用确定性中文语义规则兜底解析。"""
    dest = "大理"
    for city in KNOWN_DESTINATIONS:
        if city in raw_text:
            dest = city
            break

    # 日期与天数解析
    days = 4
    day_match = re.search(r"(\d+)\s*天", raw_text)
    if day_match:
        days = max(2, min(15, int(day_match.group(1))))

    if "清明" in raw_text:
        start_dt = date(2027, 4, 3)
    elif "五一" in raw_text or "劳动节" in raw_text:
        start_dt = date(2027, 5, 1)
    elif "端午" in raw_text:
        start_dt = date(2027, 6, 9)
    elif "国庆" in raw_text or "十一" in raw_text:
        start_dt = date(2027, 10, 1)
    elif "周末" in raw_text:
        start_dt = date(2027, 4, 17)
        days = min(days, 3)
    else:
        iso_match = re.search(r"(202\d[-/.]\d{1,2}[-/.]\d{1,2})", raw_text)
        if iso_match:
            parts = [int(p) for p in re.split(r"[-/.]", iso_match.group(1))]
            start_dt = date(parts[0], parts[1], parts[2])
        else:
            start_dt = date(2027, 5, 1)
    end_dt = start_dt + timedelta(days=days - 1)

    # 预算解析
    budget_min, budget_max = 2000, 4000
    range_match = re.search(r"(\d{3,5})\s*[-~到至]\s*(\d{3,5})", raw_text)
    single_match = re.search(r"预算[^\d]{0,4}(\d{3,5})", raw_text)
    if range_match:
        b1, b2 = int(range_match.group(1)), int(range_match.group(2))
        budget_min, budget_max = min(b1, b2), max(b1, b2)
    elif single_match:
        val = int(single_match.group(1))
        if "以内" in raw_text or "以下" in raw_text:
            budget_min, budget_max = max(500, int(val * 0.65)), val
        else:
            budget_min, budget_max = max(500, int(val * 0.8)), int(val * 1.2)

    # 期望人数解析
    target_size = 4
    size_match = re.search(r"(\d+)\s*[-~到至]?\s*(\d+)?\s*[个位名]?(?:人|搭子|伙伴|小伙伴)", raw_text)
    if size_match:
        n1 = int(size_match.group(1))
        n2 = int(size_match.group(2)) if size_match.group(2) else n1
        # 若用户说“找2-3个搭子”，总人数加上自己
        plus_self = 1 if ("找" in raw_text and "总" not in raw_text) else 0
        target_size = max(2, min(12, max(n1, n2) + plus_self))

    # 兴趣标签提取
    interests: List[str] = []
    for tag, kws in INTEREST_KEYWORDS.items():
        if any(kw in raw_text.lower() for kw in kws):
            interests.append(tag)
    if not interests:
        interests = ["自然风光", "美食探店"]

    pace = "relaxed" if any(k in raw_text for k in ["慢", "休闲", "躺平", "轻松"]) else (
        "intensive" if any(k in raw_text for k in ["特种兵", "暴走", "高强度", "紧凑"]) else "moderate"
    )
    smoking_ok = False if any(k in raw_text for k in ["不抽烟", "无烟", "禁烟"]) else False

    constraints: List[str] = []
    if "不抽烟" in raw_text or "无烟" in raw_text:
        constraints.append("同行不抽烟")
    if "AA" in raw_text.upper():
        constraints.append("费用透明 AA 制")
    if "女生" in raw_text:
        constraints.append("优先女生结伴")
    if "拼车" in raw_text or "自驾" in raw_text:
        constraints.append("可拼车/自驾出行")

    return {
        "title": f"{dest}{days}日{'慢节奏' if pace == 'relaxed' else '深度'}结伴游",
        "destination_name": dest,
        "start_date": start_dt.isoformat(),
        "end_date": end_dt.isoformat(),
        "budget_min": budget_min,
        "budget_max": budget_max,
        "target_size": target_size,
        "interest_tags": interests,
        "travel_pace": pace,
        "smoking_ok": smoking_ok,
        "special_constraints": constraints,
    }


@router.post("/parse-demand")
def parse_travel_demand(
    payload: AiDemandParseRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    raw_text = payload.raw_text.strip()
    source = "rule_fallback"
    model_name = "rule-fallback-v1"
    latency_ms = 0
    error_message: Optional[str] = None
    parsed: Dict[str, Any]

    if deepseek_service.is_configured:
        try:
            parsed, latency_ms = deepseek_service.chat_json(SYSTEM_PROMPT, raw_text)
            source = "deepseek"
            model_name = deepseek_service.model
        except Exception as exc:
            error_message = str(exc)[:250]
            t0 = time.perf_counter()
            parsed = _fallback_parse_chinese(raw_text)
            latency_ms = int((time.perf_counter() - t0) * 1000)
    else:
        t0 = time.perf_counter()
        parsed = _fallback_parse_chinese(raw_text)
        latency_ms = max(1, int((time.perf_counter() - t0) * 1000))

    # 写入 ai_parse_logs 表，用于论文延迟与准确率评估
    log = AiParseLog(
        user_id=current_user.id,
        raw_text=raw_text,
        parsed_json=parsed,
        model_name=model_name,
        latency_ms=latency_ms,
        is_success=True,
        error_message=error_message,
    )
    db.add(log)
    db.commit()

    return ok(
        {
            "source": source,
            "model_name": model_name,
            "latency_ms": latency_ms,
            "fallback_reason": error_message,
            "parsed": parsed,
        },
        message="需求解析完成",
    )


@router.get("/parse-logs")
def list_my_parse_logs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    logs = (
        db.execute(
            select(AiParseLog)
            .where(AiParseLog.user_id == current_user.id)
            .order_by(AiParseLog.id.desc())
            .limit(10)
        )
        .scalars()
        .all()
    )
    return ok(
        [
            {
                "id": item.id,
                "raw_text": item.raw_text,
                "parsed_json": item.parsed_json,
                "model_name": item.model_name,
                "latency_ms": item.latency_ms,
                "created_at": item.created_at,
            }
            for item in logs
        ]
    )
