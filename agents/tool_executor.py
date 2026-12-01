
import time

from typing import Any
from pydantic import ValidationError

from agents.tool_registry import ToolRegistry


class ToolExecutor:

    def __init__(self, registry: ToolRegistry):

        self.registry = registry

        print("[EXECUTOR] Tool execution engine ready.")

    def execute(
        self,
        tool_name: str,
        arguments: dict[str, Any] | None = None
    ):

        start = time.perf_counter()

        if arguments is None:
            arguments = {}

        print(f"\n[EXECUTOR] Requested tool: {tool_name}")

        try:

            # Verify tool availability
            if not self.registry.has_tool(tool_name):

                raise ValueError(
                    f"Unknown tool: {tool_name}"
                )

            tool = self.registry.get_tool(tool_name)

            # Block sensitive tools until approval
            # functionality is implemented
            if tool.requires_confirmation:

                return {
                    "success": False,
                    "tool": tool_name,
                    "status": "confirmation_required",
                    "error": "User approval is required."
                }

            # Validate tool arguments
            validated = tool.parameters.model_validate(
                arguments
            )

            safe_arguments = validated.model_dump()

            print("[VALIDATION] Arguments validated.")
            print(f"[EXECUTING] {tool_name}")

            # Execute registered function
            result = tool.function(**safe_arguments)

            latency = time.perf_counter() - start

            success = (
                result.get("success", True)
                if isinstance(result, dict)
                else True
            )

            print(
                f"[EXECUTION TIME] {latency:.3f}s"
            )

            if success:
                print("[EXECUTOR] Tool completed.")
            else:
                print("[EXECUTOR] Tool reported failure.")

            return {
                "success": success,
                "tool": tool_name,
                "status": (
                    "completed" if success else "failed"
                ),
                "arguments": safe_arguments,
                "result": result,
                "execution_time": round(latency, 4)
            }

        except ValidationError as error:

            print("[EXECUTOR] Invalid arguments.")

            return {
                "success": False,
                "tool": tool_name,
                "status": "validation_error",
                "error": str(error)
            }

        except Exception as error:

            print(f"[EXECUTOR ERROR] {error}")

            return {
                "success": False,
                "tool": tool_name,
                "status": "execution_error",
                "error": str(error)
            }
