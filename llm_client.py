from __future__ import annotations
import time, random
from typing import Any, Dict
from openai import OpenAI

RETRYABLE_STATUS = {429, 500, 502, 503, 504}

class LLMClient:
    def __init__(self, model: str = "gpt-4.1-mini", min_interval_s: float = 0.4):
        self.client = OpenAI()
        self.model = model
        self.min_interval_s = min_interval_s
        self._last_call_ts = 0.0

    def _rate_limit(self):
        now = time.time()
        sleep_for = self.min_interval_s - (now - self._last_call_ts)
        if sleep_for > 0:
            time.sleep(sleep_for)
        self._last_call_ts = time.time()

    def chat(self, payload: Dict[str, Any], max_retries: int = 6) -> Any:
        for attempt in range(max_retries + 1):
            self._rate_limit()
            try:
                return self.client.chat.completions.create(**payload)
            except Exception as e:
                status = getattr(e, "status_code", None) or getattr(getattr(e, "response", None), "status_code", None)
                if status in RETRYABLE_STATUS and attempt < max_retries:
                    backoff = (2 ** attempt) * 0.5 + random.uniform(0, 0.2)
                    time.sleep(backoff)
                    continue
                raise