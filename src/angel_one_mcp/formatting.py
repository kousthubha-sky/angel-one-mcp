"""Response formatting utilities for Angel One MCP tools."""

import json
from typing import Any, Dict, List, Optional


def format_as_json(data: Any) -> str:
    """Format data as indented JSON string."""
    return json.dumps(data, indent=2, default=str)


def format_as_markdown_table(items: List[Dict[str, Any]], columns: Optional[List[str]] = None) -> str:
    """Format a list of dicts as a Markdown table."""
    if not items:
        return "No data available."

    if columns is None:
        columns = list(items[0].keys())

    header = "| " + " | ".join(columns) + " |"
    separator = "| " + " | ".join(["---"] * len(columns)) + " |"
    rows = []
    for item in items:
        row = "| " + " | ".join(str(item.get(col, "")) for col in columns) + " |"
        rows.append(row)

    return "\n".join([header, separator] + rows)


def format_order(order: Dict[str, Any]) -> str:
    """Format a single order as readable Markdown."""
    lines = [
        f"**Order ID**: {order.get('orderid', 'N/A')}",
        f"- **Symbol**: {order.get('tradingsymbol', 'N/A')} ({order.get('exchange', '')})",
        f"- **Type**: {order.get('transactiontype', '')} {order.get('ordertype', '')}",
        f"- **Product**: {order.get('producttype', '')}",
        f"- **Qty**: {order.get('quantity', 0)} (Filled: {order.get('filledshares', 0)})",
        f"- **Price**: {order.get('price', 0)} | Trigger: {order.get('triggerprice', 0)}",
        f"- **Status**: {order.get('status', 'UNKNOWN')}",
    ]
    if order.get("text"):
        lines.append(f"- **Message**: {order['text']}")
    return "\n".join(lines)


def format_holding(holding: Dict[str, Any]) -> str:
    """Format a single holding as readable Markdown."""
    pnl = holding.get("profitandloss", 0)
    pnl_pct = holding.get("pnlpercentage", 0)
    sign = "+" if float(pnl or 0) >= 0 else ""
    return (
        f"**{holding.get('tradingsymbol', 'N/A')}** ({holding.get('exchange', '')})\n"
        f"- Qty: {holding.get('quantity', 0)} | Avg: {holding.get('averageprice', 0)}\n"
        f"- LTP: {holding.get('ltp', 0)} | P&L: {sign}{pnl} ({sign}{pnl_pct}%)"
    )


def format_position(pos: Dict[str, Any]) -> str:
    """Format a single position as readable Markdown."""
    pnl = pos.get("pnl", 0)
    sign = "+" if float(pnl or 0) >= 0 else ""
    return (
        f"**{pos.get('tradingsymbol', 'N/A')}** ({pos.get('exchange', '')})\n"
        f"- Product: {pos.get('producttype', '')} | Qty: {pos.get('netqty', 0)}\n"
        f"- Buy Avg: {pos.get('averageprice', 0)} | LTP: {pos.get('ltp', 0)}\n"
        f"- P&L: {sign}{pnl}"
    )


def handle_error(e: Exception) -> str:
    """Consistent error formatting across all tools."""
    error_type = type(e).__name__
    msg = str(e)

    if "Invalid Token" in msg or "token" in msg.lower():
        return (
            "Error: Authentication failed. Your session may be expired. "
            "Use angelone_login to create a new session."
        )
    if "Invalid" in msg and "input" in msg.lower():
        return f"Error: Invalid input - {msg}. Please check your parameters."
    if "Permission" in msg or "permission" in msg.lower():
        return f"Error: Permission denied - {msg}."
    if "Network" in msg or "Connection" in msg:
        return f"Error: Network error - {msg}. Please try again."
    if "Order" in msg and ("rejected" in msg.lower() or "failed" in msg.lower()):
        return f"Error: Order rejected - {msg}."

    return f"Error: {error_type} - {msg}"


def extract_data(response: dict) -> Any:
    """Extract data from Angel One API response, handling status/message/data pattern."""
    if not isinstance(response, dict):
        return response
    if response.get("status") is False or response.get("message") == "FAILED":
        raise Exception(response.get("message", "API request failed"))
    return response.get("data", response)
