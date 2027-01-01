from __future__ import annotations

import ast
import html
import math
import operator
import os
import re
import subprocess
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from typing import Callable

MAX_RESULT_CHARS = 12000
MAX_READ_BYTES = 512 * 1024
SKIP_DIRS = {".git", ".nzey-agent", "__pycache__", "node_modules", ".venv", "venv"}


def clip(text: str, limit: int = MAX_RESULT_CHARS) -> str:
    if len(text) <= limit:
        return text
    return text[:limit] + f"\n... [truncated, {len(text) - limit} more characters]"


@dataclass
class Tool:
    name: str
    description: str
    parameters: dict
    handler: Callable[[dict], str]
    mutating: bool = False
    requires_approval: bool = False

    def schema(self) -> dict:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            },
        }


class ToolRegistry:
    def __init__(self):
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        if tool.name in self._tools:
            raise ValueError(f"Duplicate tool name: {tool.name}")
        self._tools[tool.name] = tool

    def get(self, name: str) -> Tool | None:
        return self._tools.get(name)

    def names(self) -> list[str]:
        return sorted(self._tools)

    def schemas(self) -> list[dict]:
        return [self._tools[name].schema() for name in self.names()]


def _params(properties: dict, required: list[str]) -> dict:
    return {
        "type": "object",
        "properties": properties,
        "required": required,
        "additionalProperties": False,
    }


class WorkspaceTools:
    """Built-in tools, confined to one workspace directory."""

    def __init__(self, workspace: str | Path):
        self.root = Path(workspace).expanduser().resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def resolve(self, relative: str) -> Path:
        if not relative:
            raise ValueError("Path must not be empty")
        candidate = Path(relative).expanduser()
        if not candidate.is_absolute():
            candidate = self.root / candidate
        resolved = candidate.resolve()
        if resolved != self.root and self.root not in resolved.parents:
            raise ValueError(f"Path escapes the workspace: {relative}")
        return resolved

    def relative(self, path: Path) -> str:
        return str(path.relative_to(self.root)) if path != self.root else "."

    # -- file tools -----------------------------------------------------

    def list_files(self, args: dict) -> str:
        target = self.resolve(args.get("path", "."))
        if not target.exists():
            return f"ERROR: Not found: {args.get('path', '.')}"
        if target.is_file():
            return f"{self.relative(target)} ({target.stat().st_size} bytes)"
        rows = []
        for child in sorted(target.iterdir(), key=lambda p: (p.is_file(), p.name.lower())):
            if child.name in SKIP_DIRS:
                continue
            suffix = "/" if child.is_dir() else f" ({child.stat().st_size} bytes)"
            rows.append(child.name + suffix)
            if len(rows) >= 300:
                rows.append("... [listing truncated at 300 entries]")
                break
        return "\n".join(rows) if rows else "(empty directory)"

    def read_file(self, args: dict) -> str:
        target = self.resolve(args["path"])
        if not target.is_file():
            return f"ERROR: Not a file: {args['path']}"
        data = target.read_bytes()[:MAX_READ_BYTES]
        if b"\x00" in data:
            return f"ERROR: Binary file, not shown: {args['path']}"
        text = data.decode("utf-8", errors="replace")
        start = max(1, int(args.get("start_line", 1)))
        lines = text.splitlines()
        selected = lines[start - 1:start - 1 + int(args.get("max_lines", 400))]
        numbered = "\n".join(
            f"{start + i}: {line}" for i, line in enumerate(selected)
        )
        return clip(numbered or "(empty file)")

    def write_file(self, args: dict) -> str:
        target = self.resolve(args["path"])
        content = str(args.get("content", ""))
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return f"Wrote {len(content.encode('utf-8'))} bytes to {self.relative(target)}"

    def edit_file(self, args: dict) -> str:
        target = self.resolve(args["path"])
        if not target.is_file():
            return f"ERROR: Not a file: {args['path']}"
        text = target.read_text(encoding="utf-8", errors="replace")
        old = str(args["old_text"])
        new = str(args.get("new_text", ""))
        count = text.count(old)
        if count == 0:
            return "ERROR: old_text was not found; read the file and copy it exactly."
        if count > 1 and not args.get("replace_all"):
            return (
                f"ERROR: old_text appears {count} times. Add more context or "
                "set replace_all to true."
            )
        target.write_text(text.replace(old, new), encoding="utf-8")
        return f"Edited {self.relative(target)} ({count} replacement(s))"

    def search_text(self, args: dict) -> str:
        pattern = str(args["pattern"])
        base = self.resolve(args.get("path", "."))
        try:
            regex = re.compile(pattern, re.IGNORECASE if args.get("ignore_case") else 0)
        except re.error as exc:
            return f"ERROR: Invalid regular expression: {exc}"
        files = [base] if base.is_file() else [
            p for p in base.rglob("*")
            if p.is_file() and not (set(p.relative_to(self.root).parts) & SKIP_DIRS)
        ]
        hits: list[str] = []
        for path in files:
            if path.stat().st_size > MAX_READ_BYTES:
                continue
            try:
                lines = path.read_text(encoding="utf-8").splitlines()
            except (UnicodeDecodeError, OSError):
                continue
            for number, line in enumerate(lines, 1):
                if regex.search(line):
                    hits.append(f"{self.relative(path)}:{number}: {line.strip()}")
                    if len(hits) >= 200:
                        return clip("\n".join(hits) + "\n... [truncated at 200 matches]")
        return clip("\n".join(hits)) if hits else "No matches."

    # -- execution and network ------------------------------------------

    def run_command(self, args: dict) -> str:
        command = str(args["command"]).strip()
        if not command:
            return "ERROR: Empty command"
        timeout = min(300, max(1, int(args.get("timeout", 60))))
        try:
            result = subprocess.run(
                command,
                shell=True,
                cwd=self.root,
                capture_output=True,
                text=True,
                errors="replace",
                timeout=timeout,
                env=os.environ.copy(),
            )
        except subprocess.TimeoutExpired:
            return f"ERROR: Command timed out after {timeout} seconds: {command}"
        output = (result.stdout or "") + (result.stderr or "")
        return clip(f"Exit code: {result.returncode}\n{output}".rstrip())

    def web_fetch(self, args: dict) -> str:
        url = str(args["url"])
        if not url.lower().startswith(("http://", "https://")):
            return "ERROR: Only http:// and https:// URLs are supported."
        request = urllib.request.Request(
            url, headers={"User-Agent": "NZey-Local-Agent/0.1"}
        )
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                raw = response.read(1024 * 1024)
                content_type = response.headers.get_content_type()
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            return f"ERROR: Fetch failed: {exc}"
        text = raw.decode("utf-8", errors="replace")
        if content_type == "text/html" or "<html" in text[:500].lower():
            text = _html_to_text(text)
        return clip(text.strip() or "(empty response)")

    # -- small utilities --------------------------------------------------

    def current_time(self, args: dict) -> str:
        now = datetime.now().astimezone()
        return now.strftime("%Y-%m-%d %H:%M:%S %Z (UTC%z)")

    def calculator(self, args: dict) -> str:
        expression = str(args["expression"])
        try:
            value = _safe_eval(expression)
        except Exception as exc:  # surfaced to the model as a tool result
            return f"ERROR: Cannot evaluate {expression!r}: {exc}"
        return str(value)

    def registry(self) -> ToolRegistry:
        registry = ToolRegistry()
        registry.register(Tool(
            "list_files", "List files and folders inside the workspace.",
            _params({"path": {"type": "string", "default": "."}}, []),
            self.list_files,
        ))
        registry.register(Tool(
            "read_file", "Read a UTF-8 text file with line numbers.",
            _params({
                "path": {"type": "string"},
                "start_line": {"type": "integer", "default": 1},
                "max_lines": {"type": "integer", "default": 400},
            }, ["path"]),
            self.read_file,
        ))
        registry.register(Tool(
            "write_file", "Create or overwrite a UTF-8 text file in the workspace.",
            _params({
                "path": {"type": "string"},
                "content": {"type": "string"},
            }, ["path", "content"]),
            self.write_file, mutating=True, requires_approval=True,
        ))
        registry.register(Tool(
            "edit_file", "Replace exact text in a workspace file.",
            _params({
                "path": {"type": "string"},
                "old_text": {"type": "string"},
                "new_text": {"type": "string"},
                "replace_all": {"type": "boolean", "default": False},
            }, ["path", "old_text", "new_text"]),
            self.edit_file, mutating=True, requires_approval=True,
        ))
        registry.register(Tool(
            "search_text", "Search workspace text files with a regular expression.",
            _params({
                "pattern": {"type": "string"},
                "path": {"type": "string", "default": "."},
                "ignore_case": {"type": "boolean", "default": False},
            }, ["pattern"]),
            self.search_text,
        ))
        registry.register(Tool(
            "run_command",
            "Run a shell command in the workspace and return its output.",
            _params({
                "command": {"type": "string"},
                "timeout": {"type": "integer", "default": 60},
            }, ["command"]),
            self.run_command, mutating=True, requires_approval=True,
        ))
        registry.register(Tool(
            "web_fetch", "Fetch a public web page and return readable text.",
            _params({"url": {"type": "string"}}, ["url"]),
            self.web_fetch, requires_approval=True,
        ))
        registry.register(Tool(
            "current_time", "Return the local date and time.",
            _params({}, []), self.current_time,
        ))
        registry.register(Tool(
            "calculator", "Evaluate an arithmetic expression safely.",
            _params({"expression": {"type": "string"}}, ["expression"]),
            self.calculator,
        ))
        return registry


class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "noscript"}:
            self._skip += 1
        if tag in {"p", "br", "li", "h1", "h2", "h3", "tr"}:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in {"script", "style", "noscript"} and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip and data.strip():
            self.parts.append(data.strip())


def _html_to_text(source: str) -> str:
    parser = _TextExtractor()
    try:
        parser.feed(source)
    except Exception:
        return html.unescape(re.sub(r"<[^>]+>", " ", source))
    lines = [line.strip() for line in " ".join(parser.parts).splitlines()]
    return "\n".join(line for line in lines if line)


_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}
_FUNCTIONS = {
    "sqrt": math.sqrt, "abs": abs, "round": round, "min": min, "max": max,
    "log": math.log, "log10": math.log10, "sin": math.sin, "cos": math.cos,
    "tan": math.tan, "floor": math.floor, "ceil": math.ceil,
}
_CONSTANTS = {"pi": math.pi, "e": math.e}


def _safe_eval(expression: str):
    tree = ast.parse(expression, mode="eval")

    def visit(node):
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.Name) and node.id in _CONSTANTS:
            return _CONSTANTS[node.id]
        if isinstance(node, ast.BinOp) and type(node.op) in _OPERATORS:
            return _OPERATORS[type(node.op)](visit(node.left), visit(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _OPERATORS:
            return _OPERATORS[type(node.op)](visit(node.operand))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            func = _FUNCTIONS.get(node.func.id)
            if func is None or node.keywords:
                raise ValueError("function not allowed")
            return func(*[visit(arg) for arg in node.args])
        raise ValueError("expression element not allowed")

    return visit(tree)
