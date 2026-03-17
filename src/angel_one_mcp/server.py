"""Angel One MCP Server - MCP server for Angel One SmartAPI.

Provides tools for trading, portfolio management, market data,
analytics, and account management through the Model Context Protocol.
"""

import os

from mcp.server.fastmcp import FastMCP

from .tools.session import register_session_tools
from .tools.orders import register_order_tools
from .tools.portfolio import register_portfolio_tools
from .tools.market_data import register_market_data_tools
from .tools.historical import register_historical_tools
from .tools.gtt import register_gtt_tools
from .tools.analytics import register_analytics_tools

mcp = FastMCP("angelone_mcp")


@mcp.tool()
def angelone_ping() -> str:
    """Health check — verifies the MCP server is running. Requires no API keys."""
    return "pong — angel-one-mcp server is running"


# Register all tool modules
register_session_tools(mcp)
register_order_tools(mcp)
register_portfolio_tools(mcp)
register_market_data_tools(mcp)
register_historical_tools(mcp)
register_gtt_tools(mcp)
register_analytics_tools(mcp)


def main():
    """Run the Angel One MCP server.

    Supports two transport modes:
        - stdio (default): For local use with Claude Desktop, Cursor, etc.
        - streamable_http: For remote deployment (Smithery, Docker, cloud)

    Set ANGELONE_MCP_TRANSPORT=streamable_http and optionally ANGELONE_MCP_PORT=8000
    to run in HTTP mode.
    """
    transport = os.getenv("ANGELONE_MCP_TRANSPORT", "stdio")
    port = int(os.getenv("ANGELONE_MCP_PORT", "8000"))

    if transport == "streamable_http":
        mcp.run(transport="streamable-http", port=port)
    else:
        mcp.run()


if __name__ == "__main__":
    main()
