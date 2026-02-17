import json
import os

from openai.types.chat import ChatCompletionMessageToolCall

from app.tool_result import ToolResult


class ReadTool:
    def __init__(self, tool_call: ChatCompletionMessageToolCall) -> None:
        self.id = tool_call.id
        self.type = tool_call.type
        self.name = tool_call.function.name
        self.arguments = tool_call.function.arguments
        self.file_path = json.loads(self.arguments)["file_path"]

    def execute(self) -> ToolResult:
        if not os.path.exists(self.file_path):
            return ToolResult(success=False, error=f"File not found: {self.file_path}")

        try:
            with open(self.file_path, "r") as f:
                return ToolResult(success=True, content=f.read().strip())
        except Exception as e:
            return ToolResult(success=False, error=str(e))
