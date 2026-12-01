
from pydantic import BaseModel, Field, ConfigDict

from agents.tool_registry import Tool
from mcp_integration.mcp_client import AURAMCPClient


class MCPEmptyInput(BaseModel):

    model_config = ConfigDict(extra="forbid")


class MCPReadFileInput(BaseModel):

    model_config = ConfigDict(extra="forbid")

    filename: str = Field(
        min_length=1,
        max_length=255
    )


class MCPCreateFileInput(BaseModel):

    model_config = ConfigDict(extra="forbid")

    filename: str = Field(
        min_length=1,
        max_length=255
    )

    content: str = Field(
        max_length=100_000
    )


def register_mcp_tools(registry):

    client = AURAMCPClient()

    try:

        discovered = client.get_tools()

        available = {
            tool["name"]
            for tool in discovered
        }

    except Exception as error:

        print(f"[MCP ERROR] {error}")
        print("[MCP] Continuing with native tools.")

        return registry

    definitions = [

        Tool(
            name="list_files",
            description=(
                "List files inside the AURA workspace. "
                "Use when the user asks which files "
                "are available."
            ),
            parameters=MCPEmptyInput,
            function=lambda: client.execute(
                "list_files"
            )
        ),

        Tool(
            name="read_file",
            description=(
                "Read a supported text file from "
                "the AURA workspace using its filename."
            ),
            parameters=MCPReadFileInput,
            function=lambda filename: client.execute(
                "read_file",
                {"filename": filename}
            )
        ),

        Tool(
            name="create_file",
            description=(
                "Create a new text file inside the "
                "workspace. Requires user confirmation."
            ),
            parameters=MCPCreateFileInput,
            function=lambda filename, content:
                client.execute(
                    "create_file",
                    {
                        "filename": filename,
                        "content": content
                    }
                ),
            requires_confirmation=True
        ),

        Tool(
            name="get_workspace_info",
            description=(
                "Get AURA workspace permissions, "
                "supported file types and size limits."
            ),
            parameters=MCPEmptyInput,
            function=lambda: client.execute(
                "get_workspace_info"
            )
        )
    ]

    registered = 0

    for tool in definitions:

        if tool.name in available:

            registry.register(tool)

            registered += 1

    print(
        f"[MCP] Registered {registered} MCP tools."
    )

    return registry
