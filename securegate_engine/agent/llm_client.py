import json
import re
import time
from typing import Any, Dict
import httpx

from securegate_engine.config.settings import get_settings


class LLMClientError(RuntimeError):
    pass


class LLMClient:
    """Gemini API client for SecureGate AI code analysis and repair."""

    def __init__(self):
        self.settings = get_settings()

    def is_configured(self) -> bool:
        return bool(
            self.settings.gemini_api_key
            and self.settings.gemini_api_key != "your_gemini_api_key_here"
        )

    def generate_json(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        raw = self.generate_text(system_prompt, user_prompt)
        return self._extract_json(raw)

    def generate_text(self, system_prompt: str, user_prompt: str) -> str:
        api_key = self.settings.gemini_api_key
        if not api_key:
            raise LLMClientError("GEMINI_API_KEY is not configured.")
        model = self.settings.gemini_model
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        headers = {"x-goog-api-key": api_key, "Content-Type": "application/json"}
        payload = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": {"temperature": 0.1},
        }
        last_exc: Exception | None = None
        for attempt in range(3):
            try:
                resp = httpx.post(url, headers=headers, json=payload, timeout=60.0)
                resp.raise_for_status()
                data = resp.json()
                candidates = data.get("candidates", [])
                if not candidates:
                    raise LLMClientError("Gemini returned no candidates.")
                parts = candidates[0].get("content", {}).get("parts", [])
                return "".join(p.get("text", "") for p in parts)
            except httpx.HTTPStatusError as exc:
                last_exc = exc
                if exc.response.status_code in (429, 500, 502, 503, 504) and attempt < 2:
                    time.sleep(2 * (attempt + 1))
                    continue
                raise LLMClientError(f"Gemini API HTTP {exc.response.status_code} ({model})") from exc
            except Exception as exc:
                last_exc = exc
                if attempt < 2:
                    time.sleep(2 * (attempt + 1))
                    continue
                raise LLMClientError(f"Gemini API request failed ({model}): {type(exc).__name__}") from exc
        raise LLMClientError(f"Gemini API request failed ({model}): {last_exc}")

    @staticmethod
    def _extract_json(text: str) -> Dict[str, Any]:
        cleaned = text.strip()
        fenced = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, re.DOTALL)
        if fenced:
            cleaned = fenced.group(1)
        else:
            start = cleaned.find("{")
            end = cleaned.rfind("}")
            if start != -1 and end != -1 and end > start:
                cleaned = cleaned[start : end + 1]
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as exc:
            raise LLMClientError(f"Model output was not valid JSON: {exc}") from exc
