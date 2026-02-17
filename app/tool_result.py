class ToolResult:
    def __init__(self, success: bool, content: str = None, error: str = None) -> None:
        self.success = success
        self.content = content
        self.error = error

    def __str__(self) -> str:
        return self.content if self.success else self.error
