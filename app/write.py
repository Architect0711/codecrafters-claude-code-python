import json
import os

from openai.types.chat import ChatCompletionMessageToolCall

from app.tool_result import ToolResult


class WriteTool:
    def __init__(self, tool_call: ChatCompletionMessageToolCall) -> None:
        self.id = tool_call.id
        self.type = tool_call.type
        self.name = tool_call.function.name
        self.arguments = tool_call.function.arguments
        args = json.loads(self.arguments)
        self.file_path = args["file_path"]
        self.content = args["content"]

    def execute(self) -> ToolResult:
        try:
            os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
            with open(self.file_path, "w") as f:
                f.write(self.content)
            return ToolResult(success=True, content=f"Successfully wrote to {self.file_path}")
        except Exception as e:
            return ToolResult(success=False, error=str(e))
