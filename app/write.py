import json
import os

from openai.types.chat import ChatCompletionMessageToolCall


class WriteToolResult:
    def __init__(self, success: bool, content: str = None, error: str = None) -> None:
        self.success = success
        self.content = content
        self.error = error

    def __str__(self) -> str:
        return self.content if self.success else self.error


class WriteTool:
    def __init__(self, tool_call: ChatCompletionMessageToolCall) -> None:
        self.id = tool_call.id
        self.type = tool_call.type
        self.name = tool_call.function.name
        self.arguments = tool_call.function.arguments
        args = json.loads(self.arguments)
        self.file_path = args["file_path"]
        self.content = args["content"]

    def execute(self) -> WriteToolResult:
        try:
            os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
            with open(self.file_path, "w") as f:
                f.write(self.content)
            return WriteToolResult(success=True, content=f"Successfully wrote to {self.file_path}")
        except Exception as e:
            return WriteToolResult(success=False, error=str(e))
