import json
import os

from app.read import ReadTool

from openai.types.chat import ChatCompletionMessageToolCall
from openai.types.chat.chat_completion_message_tool_call import Function


def _make_tool_call(file_path: str) -> ChatCompletionMessageToolCall:
    return ChatCompletionMessageToolCall(
        id="call_abc123",
        type="function",
        function=Function(
            name="Read",
            arguments=json.dumps({"file_path": file_path}),
        ),
    )


def test_read_existing_file() -> None:
    path = os.path.join(os.path.dirname(__file__), "read.txt")
    tool = ReadTool(_make_tool_call(path))
    result = tool.execute()

    assert result.success is True
    assert result.content == "Hello World!"
    assert result.error is None


def test_read_nonexistent_file() -> None:
    path = "/nonexistent/path/file.txt"
    tool = ReadTool(_make_tool_call(path))
    result = tool.execute()

    assert result.success is False
    assert result.content is None
    assert "File not found" in result.error
