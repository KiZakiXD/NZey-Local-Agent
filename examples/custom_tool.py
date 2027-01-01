"""Example plugin. Load it explicitly with --plugin examples/custom_tool.py."""

from nzey_agent.tools import Tool


def register(registry):
    def word_count(args):
        return str(len(str(args.get("text", "")).split()))

    registry.register(Tool(
        name="word_count",
        description="Count the words in a piece of text.",
        parameters={
            "type": "object",
            "properties": {"text": {"type": "string"}},
            "required": ["text"],
            "additionalProperties": False,
        },
        handler=word_count,
    ))
