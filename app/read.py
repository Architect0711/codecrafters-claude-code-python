import json
import os

from openai.types.chat import ChatCompletionMessageToolCall


class ReadToolResult:
    def __init__(self, success: bool, content: str = None, error: str = None) -> None:
        self.success = success
        self.content = content
        self.error = error

    def __str__(self) -> str:
        return self.content if self.success else self.error


class ReadTool:
    def __init__(self, tool_call: ChatCompletionMessageToolCall) -> None:
        self.id = tool_call.id
        self.type = tool_call.type
        self.name = tool_call.function.name
        self.arguments = tool_call.function.arguments
        self.file_path = json.loads(self.arguments)["file_path"]

    def execute(self) -> ReadToolResult:
        if not os.path.exists(self.file_path):
            return ReadToolResult(success=False, error=f"File not found: {self.file_path}")

        try:
            with open(self.file_path, "r") as f:
                return ReadToolResult(success=True, content=f.read().strip())
        except Exception as e:
            return ReadToolResult(success=False, error=str(e))
