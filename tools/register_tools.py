
from agents.tool_registry import Tool, ToolRegistry

from tools.calculator import (
    CalculatorInput,
    calculate
)

from tools.datetime_tool import (
    DateTimeInput,
    get_datetime
)

from tools.system_tool import (
    SystemInput,
    get_system_info
)

from tools.gpu_tool import (
    GPUInput,
    get_gpu_info
)

from tools.mcp_tools import register_mcp_tools
from tools.rag_tools import register_rag_tools


def register_all_tools(registry: ToolRegistry):

    registry.register(
        Tool(
            name="calculator",
            description=(
                "Perform mathematical calculations "
                "using an arithmetic expression."
            ),
            parameters=CalculatorInput,
            function=calculate
        )
    )

    registry.register(
        Tool(
            name="get_datetime",
            description=(
                "Get current local date, "
                "time and day."
            ),
            parameters=DateTimeInput,
            function=get_datetime
        )
    )

    registry.register(
        Tool(
            name="get_system_info",
            description=(
                "Get live CPU, RAM, disk, battery "
                "and operating system information."
            ),
            parameters=SystemInput,
            function=get_system_info
        )
    )

    registry.register(
        Tool(
            name="get_gpu_info",
            description=(
                "Get live NVIDIA GPU temperature, "
                "utilization and VRAM information."
            ),
            parameters=GPUInput,
            function=get_gpu_info
        )
    )

    register_mcp_tools(registry)

    register_rag_tools(registry)

    print(
        f"[REGISTRY] Total tools: {registry.count()}"
    )

    return registry
