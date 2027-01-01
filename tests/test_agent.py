import json
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from nzey_agent.agent import Agent, parse_text_tool_calls, strip_think, trim_messages
from nzey_agent.config import Config, load_config
from nzey_agent.tools import WorkspaceTools


class FakeModelHandler(BaseHTTPRequestHandler):
    requests = []

    def log_message(self, *args):
        pass

    def do_GET(self):
        self._send({"data": [{"id": "qwen3-4b-heretic"}]})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        payload = json.loads(self.rfile.read(length) or b"{}")
        type(self).requests.append(payload)
        messages = payload.get("messages", [])
        if any(message.get("role") == "tool" for message in messages):
            message = {"role": "assistant", "content": "Done."}
        else:
            message = {
                "role": "assistant",
                "content": "",
                "tool_calls": [{
                    "id": "call_1",
                    "type": "function",
                    "function": {
                        "name": "write_file",
                        "arguments": json.dumps({
                            "path": "hello.txt",
                            "content": "hello local agent\n",
                        }),
                    },
                }],
            }
        self._send({"choices": [{"message": message}]})

    def _send(self, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class AgentTests(unittest.TestCase):
    def test_tool_loop_writes_file(self):
        FakeModelHandler.requests = []
        server = ThreadingHTTPServer(("127.0.0.1", 0), FakeModelHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with tempfile.TemporaryDirectory() as tmp:
                config = Config(
                    base_url=f"http://127.0.0.1:{server.server_port}/v1",
                    workspace=tmp,
                    approval="auto",
                    save_session=False,
                )
                agent = Agent(config)
                self.assertEqual(agent.run("write the file"), "Done.")
                self.assertEqual(
                    (Path(tmp) / "hello.txt").read_text(encoding="utf-8"),
                    "hello local agent\n",
                )
                second = FakeModelHandler.requests[1]["messages"]
                self.assertTrue(
                    any(message.get("role") == "tool" for message in second)
                )
        finally:
            server.shutdown()
            server.server_close()

    def test_text_tool_call_fallback(self):
        calls = parse_text_tool_calls(
            '<tool_call>{"name": "calculator", '
            '"arguments": {"expression": "2 + 3"}}</tool_call>'
        )
        self.assertEqual(calls[0]["function"]["name"], "calculator")
        self.assertEqual(
            json.loads(calls[0]["function"]["arguments"])["expression"], "2 + 3"
        )

    def test_readonly_blocks_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = Config(workspace=tmp, approval="readonly", save_session=False)
            agent = Agent(config)
            result = agent._execute({
                "id": "call_1",
                "function": {
                    "name": "write_file",
                    "arguments": {"path": "x.txt", "content": "x"},
                },
            }, step=1)
            self.assertIn("read-only", result)
            self.assertFalse((Path(tmp) / "x.txt").exists())

    def test_sandbox_escape_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            tools = WorkspaceTools(tmp)
            with self.assertRaises(ValueError):
                tools.resolve("../outside.txt")

    def test_calculator_and_search(self):
        with tempfile.TemporaryDirectory() as tmp:
            tools = WorkspaceTools(tmp)
            (Path(tmp) / "note.txt").write_text("alpha\nbeta\n", encoding="utf-8")
            self.assertEqual(
                tools.calculator({"expression": "sqrt(81) + 2 * 3"}), "15.0"
            )
            self.assertIn("note.txt:2", tools.search_text({"pattern": "beta"}))

    def test_trim_keeps_valid_pairs(self):
        messages = [
            {"role": "system", "content": "sys"},
            {"role": "user", "content": "x" * 500},
            {
                "role": "assistant", "content": "",
                "tool_calls": [{"id": "1", "function": {"name": "read_file"}}],
            },
            {"role": "tool", "tool_call_id": "1", "content": "y" * 500},
            {"role": "user", "content": "latest"},
        ]
        trimmed = trim_messages(messages, budget_chars=300)
        self.assertEqual(trimmed[0]["role"], "system")
        self.assertEqual(trimmed[-1]["content"], "latest")
        self.assertNotEqual(trimmed[1]["role"], "tool")

    def test_deepseek_profile_defaults(self):
        config = load_config("/nonexistent/config.json", {"profile": "deepseek"})
        self.assertEqual(config.profile, "deepseek")
        self.assertEqual(config.model, "deepseek-r1-8b-heretic")
        self.assertEqual(config.temperature, 0.6)
        self.assertEqual(config.max_tokens, 2048)
        lite = load_config("/nonexistent/config.json", {"profile": "deepseek-lite"})
        self.assertEqual(lite.model, "deepseek-r1-1.5b-heretic")
        with self.assertRaises(ValueError):
            load_config("/nonexistent/config.json", {"profile": "nope"})

    def test_strip_think_blocks(self):
        self.assertEqual(
            strip_think("<think>long reasoning</think>Final answer."),
            "Final answer.",
        )
        self.assertEqual(strip_think("<think>unfinished reasoning"), "")
        calls = parse_text_tool_calls(strip_think(
            '<think>plan</think><tool_call>{"name": "list_files", '
            '"arguments": {}}</tool_call>'
        ))
        self.assertEqual(calls[0]["function"]["name"], "list_files")


if __name__ == "__main__":
    unittest.main()
