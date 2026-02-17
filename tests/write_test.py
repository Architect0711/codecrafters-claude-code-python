import json
import os
import shutil

from app.write import WriteTool

from openai.types.chat import ChatCompletionMessageToolCall
from openai.types.chat.chat_completion_message_tool_call import Function

TEST_DIR = os.path.join(os.path.dirname(__file__), "tmp_write_test")


def _make_tool_call(file_path: str, content: str) -> ChatCompletionMessageToolCall:
    return ChatCompletionMessageToolCall(
        id="call_abc123",
        type="function",
        function=Function(
            name="Write",
            arguments=json.dumps({"file_path": file_path, "content": content}),
        ),
    )


def teardown_function() -> None:
    if os.path.exists(TEST_DIR):
        shutil.rmtree(TEST_DIR)


def test_write_new_file() -> None:
    path = os.path.join(TEST_DIR, "new_file.txt")
    tool = WriteTool(_make_tool_call(path, "Hello World!"))
    result = tool.execute()

    assert result.success is True
    assert os.path.exists(path)
    with open(path, "r") as f:
        assert f.read() == "Hello World!"


def test_write_overwrite_existing_file() -> None:
    path = os.path.join(TEST_DIR, "existing_file.txt")
    os.makedirs(TEST_DIR, exist_ok=True)
    with open(path, "w") as f:
        f.write("old content")

    tool = WriteTool(_make_tool_call(path, "new content"))
    result = tool.execute()

    assert result.success is True
    with open(path, "r") as f:
        assert f.read() == "new content"
