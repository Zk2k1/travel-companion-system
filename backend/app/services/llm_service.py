import json
import time
from typing import Any, Dict, Tuple

from openai import OpenAI

from app.core.config import settings


class DeepSeekService:
    """DeepSeek 大语言模型服务封装（支持在线调用与离线 Mock 降级）。"""

    def __init__(self) -> None:
        self.api_key = settings.DEEPSEEK_API_KEY
        self.base_url = settings.DEEPSEEK_BASE_URL
        self.model = settings.DEEPSEEK_MODEL
        self.timeout = settings.DEEPSEEK_TIMEOUT_SECONDS
        self._client = (
            OpenAI(
                api_key=self.api_key,
                base_url=self.base_url,
                timeout=self.timeout,
            )
            if self.api_key
            else None
        )

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key)

    def chat_json(self, system_prompt: str, user_prompt: str) -> Tuple[Dict[str, Any], int]:
        """调用 DeepSeek 并返回解析后的 JSON 对象与耗时(ms)。"""
        if not self._client:
            raise RuntimeError("DEEPSEEK_API_KEY 未配置，请在 backend/.env 中填入有效密钥")

        start = time.perf_counter()
        response = self._client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            response_format={"type": "json_object"},
            temperature=0.2,
        )
        latency_ms = int((time.perf_counter() - start) * 1000)
        content = response.choices[0].message.content or "{}"
        return json.loads(content), latency_ms


deepseek_service = DeepSeekService()
