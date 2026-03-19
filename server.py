#!/usr/bin/env python3
"""SwiftUI Animation MCP Server — entry point."""

from __future__ import annotations

import sys
from pathlib import Path

# Ensure the src package is importable
sys.path.insert(0, str(Path(__file__).parent / "src"))

from swiftui_mcp import mcp, register_all_tools

register_all_tools()

if __name__ == "__main__":
    mcp.run()
