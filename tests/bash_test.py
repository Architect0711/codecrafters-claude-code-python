import json
import os

from app.bash import BashTool

from openai.types.chat import ChatCompletionMessageToolCall
from openai.types.chat.chat_completion_message_tool_call import Function

TEST_DIR = os.path.join(os.path.dirname(__file__), "tmp_bash_test")


def _make_tool_call(command: str) -> ChatCompletionMessageToolCall:
    return ChatCompletionMessageToolCall(
        id="call_abc123",
        type="function",
        function=Function(
            name="Bash",
            arguments=json.dumps({"command": command}),
        ),
    )


def test_bash_rm_file() -> None:
    os.makedirs(TEST_DIR, exist_ok=True)
    file_path = os.path.join(TEST_DIR, "README_old.md")
    with open(file_path, "w") as f:
        f.write("# Old README")

    assert os.path.exists(file_path)

    tool = BashTool(_make_tool_call(f'rm "{file_path}"'))
    result = tool.execute()

    assert result.success is True
    assert result.content == ""
    assert result.error is None
    assert not os.path.exists(file_path)

    os.rmdir(TEST_DIR)


def test_bash_rm_nonexistent_file() -> None:
    tool = BashTool(_make_tool_call("rm /nonexistent/path/file.txt"))
    result = tool.execute()

    assert result.success is False
    assert "No such file or directory" in result.error
    assert result.content is None
