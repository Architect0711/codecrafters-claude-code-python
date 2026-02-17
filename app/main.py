import argparse
import os
import sys

from openai import OpenAI
from app.bash import BashTool
from app.read import ReadTool
from app.write import WriteTool

API_KEY = os.getenv("OPENROUTER_API_KEY")
BASE_URL = os.getenv("OPENROUTER_BASE_URL", default="https://openrouter.ai/api/v1")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("-p", required=True)
    args = p.parse_args()

    if not API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not set")

    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

    run = True

    conversation_history = [{"role": "user", "content": args.p}]

    while run:

        chat = client.chat.completions.create(
            model="anthropic/claude-haiku-4.5",
            messages=conversation_history,
            max_tokens=1000,
            tools=[{
                "type": "function",
                "function": {
                    "name": "Read",
                    "description": "Read and return the contents of a file",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "file_path": {
                                "type": "string",
                                "description": "The path to the file to read"
                            }
                        },
                        "required": ["file_path"]
                    }
                }
            }, {
                "type": "function",
                "function": {
                    "name": "Write",
                    "description": "Write content to a file",
                    "parameters": {
                        "type": "object",
                        "required": ["file_path", "content"],
                        "properties": {
                            "file_path": {
                                "type": "string",
                                "description": "The path of the file to write to"
                            },
                            "content": {
                                "type": "string",
                                "description": "The content to write to the file"
                            }
                        }
                    }
                }
            }, {
                "type": "function",
                "function": {
                    "name": "Bash",
                    "description": "Execute a shell command",
                    "parameters": {
                        "type": "object",
                        "required": ["command"],
                        "properties": {
                            "command": {
                                "type": "string",
                                "description": "The command to execute"
                            }
                        }
                    }
                }
            }
            ]
        )

        if not chat.choices or len(chat.choices) == 0:
            raise RuntimeError("no choices in response")

        # You can use print statements as follows for debugging, they'll be visible when running tests.
        print("Logs from your program will appear here!", file=sys.stderr)

        if chat.choices[0].message:
            if chat.choices[0].message.tool_calls:
                print(f"Found {len(chat.choices[0].message.tool_calls)} tool calls:", file=sys.stderr)
                conversation_history.append({"role": "assistant", "tool_calls": chat.choices[0].message.tool_calls})
                for tool_call in chat.choices[0].message.tool_calls:
                    print(f"Tool call: {tool_call.function.name}", file=sys.stderr)
                    match tool_call.function.name:
                        case "Read":
                            print("Executing Read tool...", file=sys.stderr)
                            tool = ReadTool(tool_call)
                            result = tool.execute()
                            conversation_history.append(
                                {"role": "tool", "tool_call_id": tool.id, "content": result.content})
                        case "Write":
                            print("Executing Write tool...", file=sys.stderr)
                            tool = WriteTool(tool_call)
                            result = tool.execute()
                            conversation_history.append(
                                {"role": "tool", "tool_call_id": tool.id, "content": str(result)})
                        case "Bash":
                            print("Executing Bash tool...", file=sys.stderr)
                            tool = BashTool(tool_call)
                            result = tool.execute()
                            conversation_history.append(
                                {"role": "tool", "tool_call_id": tool.id, "content": str(result)})
            else:
                print(chat.choices[0].message.content)
                run = False
        else:
            run = False


if __name__ == "__main__":
    main()
