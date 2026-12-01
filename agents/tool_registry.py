
from dataclasses import dataclass
from typing import Callable, Any
from pydantic import BaseModel


@dataclass
class Tool:
    name: str
    description: str
    parameters: type[BaseModel]
    function: Callable[..., Any]
    requires_confirmation: bool = False


class ToolRegistry:

    def __init__(self):
        self._tools: dict[str, Tool] = {}

        print("[REGISTRY] Tool registry initialized.")

    def register(self, tool: Tool):

        if tool.name in self._tools:
            raise ValueError(
                f"Tool '{tool.name}' is already registered."
            )

        self._tools[tool.name] = tool

        print(f"[REGISTRY] Registered tool: {tool.name}")

    def get_tool(self, name: str):

        if name not in self._tools:
            raise KeyError(f"Unknown tool: {name}")

        return self._tools[name]

    def has_tool(self, name: str) -> bool:

        return name in self._tools

    def list_tools(self):

        return list(self._tools.keys())

    def get_tool_schemas(self):

        schemas = []

        for tool in self._tools.values():

            schemas.append({
                "name": tool.name,
                "description": tool.description,
                "parameters": (
                    tool.parameters.model_json_schema()
                ),
                "requires_confirmation": (
                    tool.requires_confirmation
                )
            })

        return schemas

    def unregister(self, name: str):

        if name not in self._tools:
            return False

        del self._tools[name]

        print(f"[REGISTRY] Removed tool: {name}")

        return True

    def count(self):

        return len(self._tools)
