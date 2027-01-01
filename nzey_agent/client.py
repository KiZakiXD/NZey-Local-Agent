from __future__ import annotations

import json
import urllib.error
import urllib.request


class ModelServerError(RuntimeError):
    pass


class ChatClient:
    """Small client for a local chat-completions endpoint.

    Works with llama-server and with other local servers that expose
    POST /v1/chat/completions and GET /v1/models.
    """

    def __init__(self, base_url: str, model: str, timeout: int = 600):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def _request(self, method: str, path: str, payload: dict | None = None):
        data = None
        headers = {"Accept": "application/json"}
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"
        request = urllib.request.Request(
            self.base_url + path, data=data, headers=headers, method=method
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                body = response.read().decode("utf-8", errors="replace")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:1000]
            raise ModelServerError(
                f"Model server returned HTTP {exc.code}: {detail.strip()}"
            ) from exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise ModelServerError(
                f"Cannot reach the model server at {self.base_url}. "
                "Start it first with: python -m nzey_agent serve\n"
                f"Details: {exc}"
            ) from exc
        try:
            return json.loads(body)
        except json.JSONDecodeError as exc:
            raise ModelServerError(
                f"Model server returned invalid JSON: {body[:500]}"
            ) from exc

    def list_models(self) -> list[str]:
        data = self._request("GET", "/models")
        items = data.get("data", []) if isinstance(data, dict) else []
        return [str(item.get("id")) for item in items if isinstance(item, dict)]

    def chat(self, messages: list[dict], tools: list[dict],
             temperature: float, max_tokens: int) -> dict:
        payload = {
            "model": self.model,
            "messages": messages,
            "tools": tools,
            "tool_choice": "auto",
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False,
        }
        data = self._request("POST", "/chat/completions", payload)
        try:
            message = data["choices"][0]["message"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ModelServerError(
                f"Unexpected model server response: {json.dumps(data)[:1000]}"
            ) from exc
        if not isinstance(message, dict):
            raise ModelServerError("Model server returned a non-object message")
        return message
