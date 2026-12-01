
import sys
import asyncio
import json

from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class AURAMCPClient:

    def __init__(self):

        self.project_root = (
            Path(__file__).resolve().parent.parent
        )

        self.server_path = (
            self.project_root
            / "mcp_servers"
            / "filesystem_server.py"
        )

        self.server_params = StdioServerParameters(
            command=sys.executable,
            args=[str(self.server_path)]
        )

        print("[MCP CLIENT] Initialized.")

    async def discover_tools(self):

        async with stdio_client(
            self.server_params
        ) as (read, write):

            async with ClientSession(
                read, write
            ) as session:

                await session.initialize()

                response = await session.list_tools()

                tools = []

                for tool in response.tools:

                    tools.append({
                        "name": tool.name,
                        "description": tool.description,
                        "parameters": tool.inputSchema
                    })

                print(
                    f"[MCP] Discovered {len(tools)} tools."
                )

                return tools

    async def call_tool(
        self,
        tool_name,
        arguments=None
    ):

        if arguments is None:
            arguments = {}

        async with stdio_client(
            self.server_params
        ) as (read, write):

            async with ClientSession(
                read, write
            ) as session:

                await session.initialize()

                print(f"[MCP EXECUTING] {tool_name}")

                result = await session.call_tool(
                    tool_name,
                    arguments=arguments
                )

                if result.isError:

                    return {
                        "success": False,
                        "error": str(result.content)
                    }

                structured = getattr(
                    result,
                    "structuredContent",
                    None
                )

                if structured is not None:
                    return structured

                output = []

                for item in result.content:

                    if item.type == "text":

                        try:
                            output.append(
                                json.loads(item.text)
                            )

                        except json.JSONDecodeError:
                            output.append(item.text)

                if len(output) == 1:
                    return output[0]

                return {
                    "success": True,
                    "content": output
                }

    def get_tools(self):

        return asyncio.run(
            asyncio.wait_for(
                self.discover_tools(),
                timeout=30
            )
        )

    def execute(self, tool_name, arguments=None):

        try:

            return asyncio.run(
                asyncio.wait_for(
                    self.call_tool(
                        tool_name,
                        arguments
                    ),
                    timeout=30
                )
            )

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }
