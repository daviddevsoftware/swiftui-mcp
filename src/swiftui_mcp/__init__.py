# =============================================================================
# swiftui_mcp — SwiftUI Animation & UI MCP Server
# =============================================================================

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

mcp = FastMCP(
    "swiftui-animations",
    instructions=(
        "Comprehensive SwiftUI UI & Animation MCP server. "
        "Generates production-ready code for animations, transitions, "
        "layouts, gestures, and UI patterns following Apple best practices."
    ),
)


def register_all_tools() -> None:
    """Import every tool module so their @mcp.tool() decorators run."""
    from swiftui_mcp.tools import (  # noqa: F401
        animations,
        audit,
        components,
        effects,
        gestures,
        layouts,
        navigation,
        reference,
        scroll,
        shapes,
        symbols,
    )
