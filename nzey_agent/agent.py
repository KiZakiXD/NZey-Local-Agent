from __future__ import annotations

import importlib.util
import json
import re
from pathlib import Path
from typing import Callable

from .client import ChatClient
from .config import Config
from .tools import Tool, ToolRegistry, WorkspaceTools, clip

TOOL_CALL_RE = re.compile(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", re.DOTALL)
THINK_RE = re.compile(r"<think>.*?</think>", re.DOTALL | re.IGNORECASE)


def strip_think(content: str) -> str:
    """Remove DeepSeek-style reasoning blocks from visible content.

    Reasoning models emit <think>...</think> before the answer or tool
    call. Keeping it would bloat the session and show raw reasoning as
    the final answer, so only the part after it is kept.
    """
    cleaned = THINK_RE.sub("", content or "")
    # Unclosed think block: the model ran out of output while reasoning.
    if "<think>" in cleaned.lower():
        cleaned = re.split(r"<think>", cleaned, flags=re.IGNORECASE)[0]
    return cleaned.strip()


def parse_text_tool_calls(content: str) -> list[dict]:
    """Fallback for templates that emit Qwen-style text tool calls."""
    calls = []
    for index, match in enumerate(TOOL_CALL_RE.finditer(content or "")):
        try:
            payload = json.loads(match.group(1))
        except json.JSONDecodeError:
            continue
        name = payload.get("name")
        arguments = payload.get("arguments", {})
        if not name:
            continue
        if not isinstance(arguments, str):
            arguments = json.dumps(arguments, ensure_ascii=False)
        calls.append({
            "id": f"call_text_{index}",
            "type": "function",
            "function": {"name": name, "arguments": arguments},
        })
    return calls


def trim_messages(messages: list[dict], budget_chars: int) -> list[dict]:
    """Drop the oldest turns while keeping tool call/result pairs valid."""
    def size(items: list[dict]) -> int:
        return sum(len(json.dumps(item, ensure_ascii=False)) for item in items)

    trimmed = list(messages)
    while len(trimmed) > 2 and size(trimmed) > budget_chars:
        # Index 0 is the system prompt; remove the oldest message after it.
        removed = trimmed.pop(1)
        if removed.get("role") == "assistant" and removed.get("tool_calls"):
            while len(trimmed) > 1 and trimmed[1].get("role") == "tool":
                trimmed.pop(1)
        while len(trimmed) > 1 and trimmed[1].get("role") == "tool":
            trimmed.pop(1)
    return trimmed


def load_plugin(path: str, registry: ToolRegistry) -> None:
    """Load an explicitly named local plugin file.

    The module must define register(registry). Plugin code runs with the
    same privileges as this process, so only load files you trust.
    """
    plugin_path = Path(path).expanduser().resolve()
    if not plugin_path.is_file():
        raise FileNotFoundError(f"Plugin not found: {path}")
    spec = importlib.util.spec_from_file_location(
        f"nzey_plugin_{plugin_path.stem}", plugin_path
    )
    if spec is None or spec.loader is None:
        raise ValueError(f"Cannot load plugin: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    register = getattr(module, "register", None)
    if not callable(register):
        raise ValueError(f"Plugin {path} must define register(registry)")
    register(registry)


class Agent:
    def __init__(
        self,
        config: Config,
        client: ChatClient | None = None,
        registry: ToolRegistry | None = None,
        approve: Callable[[Tool, dict], bool] | None = None,
        log: Callable[[str], None] | None = None,
    ):
        self.config = config
        self.client = client or ChatClient(
            config.base_url, config.model, timeout=config.timeout
        )
        self.workspace = WorkspaceTools(config.workspace)
        self.registry = registry or self.workspace.registry()
        for plugin in config.plugins:
            load_plugin(plugin, self.registry)
        self.approve = approve or self._ask_approval
        self.log = log or (lambda _message: None)
        self.messages: list[dict] = [
            {"role": "system", "content": config.system_prompt}
        ]

    # -- session ---------------------------------------------------------

    @property
    def session_path(self) -> Path:
        return self.workspace.root / ".nzey-agent" / "session.json"

    def save_session(self) -> None:
        if not self.config.save_session:
            return
        self.session_path.parent.mkdir(parents=True, exist_ok=True)
        self.session_path.write_text(
            json.dumps(self.messages, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def load_session(self) -> bool:
        if not self.session_path.is_file():
            return False
        data = json.loads(self.session_path.read_text(encoding="utf-8"))
        if isinstance(data, list) and data:
            self.messages = data
            return True
        return False

    def reset(self) -> None:
        self.messages = [
            {"role": "system", "content": self.config.system_prompt}
        ]

    # -- approval --------------------------------------------------------

    def _ask_approval(self, tool: Tool, args: dict) -> bool:
        print(f"\nTool request: {tool.name}")
        print(clip(json.dumps(args, ensure_ascii=False, indent=2), 2000))
        try:
            answer = input("Allow this tool call? [y/N] ").strip().lower()
        except EOFError:
            return False
        return answer in {"y", "yes"}

    def _allowed(self, tool: Tool, args: dict) -> tuple[bool, str]:
        if self.config.approval == "readonly" and tool.mutating:
            return False, "ERROR: Blocked by read-only mode."
        if tool.requires_approval and self.config.approval == "ask":
            if not self.approve(tool, args):
                return False, "ERROR: The user declined this tool call."
        return True, ""

    # -- main loop ---------------------------------------------------------

    def run(self, task: str) -> str:
        self.messages.append({"role": "user", "content": task})

        for step in range(1, self.config.max_steps + 1):
            self.messages = trim_messages(
                self.messages, self.config.context_chars
            )
            message = self.client.chat(
                self.messages,
                self.registry.schemas(),
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens,
            )
            raw_content = message.get("content") or ""
            content = strip_think(raw_content)
            tool_calls = message.get("tool_calls") or parse_text_tool_calls(content)

            assistant_message: dict = {"role": "assistant", "content": content}
            if tool_calls:
                assistant_message["tool_calls"] = tool_calls
            self.messages.append(assistant_message)

            if not tool_calls:
                self.save_session()
                if content:
                    return content
                return (
                    "The model stopped while reasoning and gave no final "
                    "answer. Try again, or raise --max-tokens."
                )

            for call in tool_calls:
                result = self._execute(call, step)
                function = call.get("function", {}) if isinstance(call, dict) else {}
                self.messages.append({
                    "role": "tool",
                    "tool_call_id": call.get("id", "call_0") if isinstance(call, dict) else "call_0",
                    "name": function.get("name", "unknown"),
                    "content": result,
                })

        self.save_session()
        return (
            f"Stopped after {self.config.max_steps} tool steps. "
            "Ask me to continue, or raise --max-steps."
        )

    def _execute(self, call: dict, step: int) -> str:
        if not isinstance(call, dict):
            return "ERROR: Malformed tool call."
        function = call.get("function", {})
        name = function.get("name", "")
        raw_args = function.get("arguments", {})
        if isinstance(raw_args, str):
            try:
                args = json.loads(raw_args) if raw_args.strip() else {}
            except json.JSONDecodeError as exc:
                return f"ERROR: Tool arguments are not valid JSON: {exc}"
        elif isinstance(raw_args, dict):
            args = raw_args
        else:
            return "ERROR: Tool arguments must be a JSON object."

        tool = self.registry.get(name)
        if tool is None:
            return (
                f"ERROR: Unknown tool {name!r}. "
                f"Available tools: {', '.join(self.registry.names())}"
            )

        self.log(f"[{step}] {name} {clip(json.dumps(args, ensure_ascii=False), 300)}")
        allowed, reason = self._allowed(tool, args)
        if not allowed:
            self.log(f"[{step}] {name} blocked")
            return reason
        try:
            result = tool.handler(args)
        except Exception as exc:  # returned to the model so it can recover
            result = f"ERROR: {type(exc).__name__}: {exc}"
        return clip(str(result))
