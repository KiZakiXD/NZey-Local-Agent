from __future__ import annotations

import argparse
import platform
import shutil
import subprocess
import sys
from pathlib import Path

from . import __version__
from .agent import Agent
from .client import ChatClient, ModelServerError
from .config import MODEL_PROFILES, load_config
from .tools import WorkspaceTools

COMMANDS = {"chat", "serve", "doctor", "tools"}


def _add_agent_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--profile", choices=sorted(MODEL_PROFILES),
        help="Model profile: qwen (default), deepseek, or deepseek-lite",
    )
    parser.add_argument("--config", help="Path to config.json")
    parser.add_argument("--base-url", help="Model server base URL")
    parser.add_argument("--model", help="Model name or server alias")
    parser.add_argument("--workspace", help="Workspace directory for tools")
    parser.add_argument("--temperature", type=float)
    parser.add_argument("--max-tokens", type=int)
    parser.add_argument("--max-steps", type=int)
    parser.add_argument("--timeout", type=int)
    parser.add_argument(
        "--approval", choices=["ask", "auto", "readonly"],
        help="ask (default), auto, or readonly",
    )
    parser.add_argument("--yes", action="store_true",
                        help="Approve tool calls without asking")
    parser.add_argument("--read-only", action="store_true",
                        help="Block file writes and shell commands")
    parser.add_argument("--plugin", action="append", default=None,
                        help="Load a trusted local plugin file (repeatable)")
    parser.add_argument("--resume", action="store_true",
                        help="Resume the saved session in the workspace")
    parser.add_argument("--no-save", action="store_true",
                        help="Do not save the session")
    parser.add_argument("--quiet", action="store_true",
                        help="Hide tool step logs")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="nzey-agent",
        description="Uncensored lightweight local agent (Qwen and DeepSeek profiles) for a GGUF model served by llama.cpp.",
    )
    parser.add_argument("--version", action="version",
                        version=f"NZey Local Agent {__version__}")
    sub = parser.add_subparsers(dest="command")

    chat = sub.add_parser("chat", help="Start an interactive session")
    _add_agent_options(chat)

    run = sub.add_parser("run", help="Run one task and exit")
    run.add_argument("task", nargs="+")
    _add_agent_options(run)

    serve = sub.add_parser("serve", help="Start llama-server with a model profile")
    serve.add_argument(
        "--profile", choices=sorted(MODEL_PROFILES), default="qwen",
        help="Model profile: qwen (default), deepseek, or deepseek-lite",
    )
    serve.add_argument("--hf-repo", default=None,
                       help="Override the profile Hugging Face repo")
    serve.add_argument("--quant", default=None,
                       help="Override the profile quantization")
    serve.add_argument("--model-file", help="Use a local .gguf file instead")
    serve.add_argument("--ctx", type=int, default=None,
                       help="Context size; defaults to the profile value")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8080)
    serve.add_argument("--threads", type=int, default=0,
                       help="CPU threads; 0 lets llama.cpp decide")
    serve.add_argument("--gpu-layers", type=int, default=None,
                       help="Layers to offload to GPU, for example 99")
    serve.add_argument("--alias", default=None,
                       help="Server model alias; defaults to the profile value")
    serve.add_argument("--dry-run", action="store_true",
                       help="Print the server command without running it")

    doctor = sub.add_parser("doctor", help="Check the local setup")
    _add_agent_options(doctor)

    tools = sub.add_parser("tools", help="List built-in tools")
    _add_agent_options(tools)
    return parser


def _config_from_args(args):
    approval = getattr(args, "approval", None)
    if getattr(args, "yes", False):
        approval = "auto"
    if getattr(args, "read_only", False):
        approval = "readonly"
    overrides = {
        "profile": getattr(args, "profile", None),
        "base_url": getattr(args, "base_url", None),
        "model": getattr(args, "model", None),
        "workspace": getattr(args, "workspace", None),
        "temperature": getattr(args, "temperature", None),
        "max_tokens": getattr(args, "max_tokens", None),
        "max_steps": getattr(args, "max_steps", None),
        "timeout": getattr(args, "timeout", None),
        "approval": approval,
        "plugins": getattr(args, "plugin", None),
        "resume": True if getattr(args, "resume", False) else None,
        "save_session": False if getattr(args, "no_save", False) else None,
    }
    config = load_config(getattr(args, "config", None), overrides)

    system_file = Path(config.workspace) / "SYSTEM.md"
    if system_file.is_file():
        config.system_prompt = system_file.read_text(encoding="utf-8")
    return config


def _make_agent(args) -> Agent:
    config = _config_from_args(args)
    quiet = getattr(args, "quiet", False)
    agent = Agent(
        config,
        log=(lambda _msg: None) if quiet else (lambda msg: print(msg, file=sys.stderr)),
    )
    if config.resume and agent.load_session():
        print("Resumed saved session.", file=sys.stderr)
    return agent


def _chat(args) -> int:
    agent = _make_agent(args)
    print("NZey Local Agent. Type /help for commands, /exit to quit.")
    while True:
        try:
            task = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not task:
            continue
        if task in {"/exit", "/quit"}:
            return 0
        if task == "/help":
            print("/tools  list tools\n/clear  start a fresh session\n"
                  "/model  show model settings\n/exit   quit")
            continue
        if task == "/tools":
            print("\n".join(agent.registry.names()))
            continue
        if task == "/clear":
            agent.reset()
            print("Session cleared.")
            continue
        if task == "/model":
            print(f"{agent.config.profile}: {agent.config.model} at {agent.config.base_url}")
            continue
        try:
            print("\nAgent:", agent.run(task))
        except ModelServerError as exc:
            print(f"\nError: {exc}", file=sys.stderr)


def _serve_command(args, assume_binary: str | None = None) -> list[str] | None:
    server = assume_binary or shutil.which("llama-server") or shutil.which("llama-server.exe")
    unified = shutil.which("llama") or shutil.which("llama.exe")
    if server:
        command = [server]
    elif unified:
        command = [unified, "serve"]
    else:
        return None

    profile = MODEL_PROFILES[getattr(args, "profile", None) or "qwen"]
    hf_repo = getattr(args, "hf_repo", None) or profile["hf_repo"]
    quant = getattr(args, "quant", None) or profile["quant"]
    ctx = getattr(args, "ctx", None) or profile["ctx"]
    alias = getattr(args, "alias", None) or profile["model"]
    if args.model_file:
        command += ["-m", args.model_file]
    else:
        command += ["-hf", f"{hf_repo}:{quant}"]
    command += [
        "-c", str(ctx),
        "--jinja",
        "--host", args.host,
        "--port", str(args.port),
        "--alias", alias,
    ]
    if args.threads:
        command += ["-t", str(args.threads)]
    if args.gpu_layers is not None:
        command += ["-ngl", str(args.gpu_layers)]
    return command


def _install_hint() -> str:
    system = platform.system()
    if system == "Windows":
        return "Install llama.cpp with: winget install llama.cpp"
    if system == "Darwin":
        return "Install llama.cpp with: brew install llama.cpp"
    if "android" in platform.platform().lower() or Path("/data/data/com.termux").exists():
        return "Install llama.cpp in Termux with: pkg install llama-cpp"
    return (
        "Install llama.cpp with Homebrew (brew install llama.cpp), "
        "the official installer, Docker, or a release build."
    )


def _serve(args) -> int:
    command = _serve_command(args)
    if command is None:
        if args.dry_run:
            # Show the exact command that will run once llama.cpp is installed.
            command = _serve_command(args, assume_binary="llama-server")
            print(" ".join(command))
            print(f"Note: llama-server is not installed yet. {_install_hint()}")
            return 0
        print(f"llama-server was not found in PATH.\n{_install_hint()}")
        return 2
    print(" ".join(command))
    if args.host not in {"127.0.0.1", "localhost", "::1"}:
        print(
            "Warning: the model server will be reachable beyond this device. "
            "Only do this on a trusted private network.",
            file=sys.stderr,
        )
    if args.dry_run:
        return 0
    print("First run downloads the model file. Press Ctrl+C to stop.")
    try:
        return subprocess.call(command)
    except KeyboardInterrupt:
        return 0


def _doctor(args) -> int:
    config = _config_from_args(args)
    print(f"NZey Local Agent {__version__}")
    print(f"Python: {platform.python_version()} ({sys.executable})")
    print(f"System: {platform.system()} {platform.machine()}")
    print(f"Workspace: {Path(config.workspace).resolve()}")

    server = shutil.which("llama-server") or shutil.which("llama")
    print(f"llama.cpp: {server or 'not found in PATH'}")
    if not server:
        print(f"  {_install_hint()}")

    client = ChatClient(config.base_url, config.model, timeout=5)
    try:
        models = client.list_models()
        print(f"Model server: reachable at {config.base_url}")
        print(f"Models: {', '.join(models) if models else '(none reported)'}")
    except ModelServerError as exc:
        print(f"Model server: not reachable at {config.base_url}")
        print(f"  Start it in another terminal with: python -m nzey_agent serve --profile {config.profile}")
        print(f"  Details: {exc}")
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    # Convenience form: python -m nzey_agent "do this task"
    if argv and argv[0] not in COMMANDS | {"run", "-h", "--help", "--version"}:
        argv = ["run", *argv]
    if not argv:
        argv = ["chat"]

    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "serve":
            return _serve(args)
        if args.command == "doctor":
            return _doctor(args)
        if args.command == "tools":
            config = _config_from_args(args)
            registry = WorkspaceTools(config.workspace).registry()
            for name in registry.names():
                tool = registry.get(name)
                flags = []
                if tool.mutating:
                    flags.append("changes files or system")
                if tool.requires_approval:
                    flags.append("asks first")
                suffix = f" ({', '.join(flags)})" if flags else ""
                print(f"{name}: {tool.description}{suffix}")
            return 0
        if args.command == "run":
            agent = _make_agent(args)
            print(agent.run(" ".join(args.task)))
            return 0
        return _chat(args)
    except (ValueError, FileNotFoundError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    except ModelServerError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
