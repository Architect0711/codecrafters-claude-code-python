import json
import subprocess

from openai.types.chat import ChatCompletionMessageToolCall

from app.tool_result import ToolResult


class BashTool:
    def __init__(self, tool_call: ChatCompletionMessageToolCall) -> None:
        self.id = tool_call.id
        self.type = tool_call.type
        self.name = tool_call.function.name
        self.arguments = tool_call.function.arguments
        self.command = json.loads(self.arguments)["command"]

    def execute(self) -> ToolResult:
        try:
            result = subprocess.run(
                self.command,
                shell=True,
                capture_output=True,
                text=True,
            )
            output = result.stdout + result.stderr
            if result.returncode != 0:
                return ToolResult(success=False, error=output or f"Command exited with code {result.returncode}")
            return ToolResult(success=True, content=output)
        except Exception as e:
            return ToolResult(success=False, error=str(e))
