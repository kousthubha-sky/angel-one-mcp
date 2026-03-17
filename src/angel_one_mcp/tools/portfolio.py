"""Portfolio tools - holdings, positions, conversion."""

from mcp.server.fastmcp import FastMCP

from ..config import config
from ..formatting import format_as_json, format_holding, format_position, handle_error, extract_data
from ..models import ConvertPositionInput


def register_portfolio_tools(mcp: FastMCP) -> None:
    """Register portfolio management tools."""

    @mcp.tool(
        name="angelone_get_holdings",
        annotations={
            "title": "Get Holdings",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
    )
    async def angelone_get_holdings() -> str:
        """Get all current stock holdings in your demat account.

        Shows delivery holdings with average buy price, current price, and P&L.

        Returns:
            str: List of holdings with quantity, avg price, LTP, and P&L
        """
        try:
            client = config.get_client()
            data = client.holding()
            holdings = extract_data(data)

            if not holdings:
                return "No holdings found."

            if isinstance(holdings, list):
                lines = [f"**Holdings** ({len(holdings)} stocks)\n"]
                total_pnl = 0
                for h in holdings:
                    lines.append(format_holding(h))
                    lines.append("")
                    pnl = h.get("profitandloss", 0)
                    try:
                        total_pnl += float(pnl or 0)
                    except (ValueError, TypeError):
                        pass
                sign = "+" if total_pnl >= 0 else ""
                lines.append(f"---\n**Total P&L**: {sign}₹{total_pnl:.2f}")
                return "\n".join(lines)
            return format_as_json(data)
        except Exception as e:
            return handle_error(e)

    @mcp.tool(
        name="angelone_get_all_holdings",
        annotations={
            "title": "Get All Holdings",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
    )
    async def angelone_get_all_holdings() -> str:
        """Get all holdings including T1 (unsettled) holdings.

        Returns:
            str: Complete holdings list
        """
        try:
            client = config.get_client()
            data = client.allholding()
            holdings = extract_data(data)

            if not holdings:
                return "No holdings found."

            if isinstance(holdings, dict):
                holding_list = holdings.get("holdings", [])
                total_value = holdings.get("totalholding", {})

                lines = [f"**All Holdings** ({len(holding_list)} stocks)\n"]
                for h in holding_list:
                    lines.append(format_holding(h))
                    lines.append("")

                if total_value:
                    lines.append("---\n**Summary**")
                    lines.append(f"- Total Investment: ₹{total_value.get('totalholdingvalue', 'N/A')}")
                    lines.append(f"- Current Value: ₹{total_value.get('totalcurrentvalue', 'N/A')}")
                    lines.append(f"- Total P&L: ₹{total_value.get('totalprofitandloss', 'N/A')}")
                    lines.append(f"- P&L %: {total_value.get('totalpnlpercentage', 'N/A')}%")
                return "\n".join(lines)

            if isinstance(holdings, list):
                lines = [f"**All Holdings** ({len(holdings)} stocks)\n"]
                for h in holdings:
                    lines.append(format_holding(h))
                    lines.append("")
                return "\n".join(lines)
            return format_as_json(data)
        except Exception as e:
            return handle_error(e)

    @mcp.tool(
        name="angelone_get_positions",
        annotations={
            "title": "Get Positions",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
    )
    async def angelone_get_positions() -> str:
        """Get all open positions for today.

        Shows intraday and carry-forward positions with real-time P&L.

        Returns:
            str: List of positions with quantity, avg price, LTP, and P&L
        """
        try:
            client = config.get_client()
            data = client.position()
            positions = extract_data(data)

            if not positions:
                return "No open positions."

            if isinstance(positions, list):
                lines = [f"**Positions** ({len(positions)} total)\n"]
                total_pnl = 0
                for pos in positions:
                    lines.append(format_position(pos))
                    lines.append("")
                    try:
                        total_pnl += float(pos.get("pnl", 0) or 0)
                    except (ValueError, TypeError):
                        pass
                sign = "+" if total_pnl >= 0 else ""
                lines.append(f"---\n**Total P&L**: {sign}₹{total_pnl:.2f}")
                return "\n".join(lines)
            return format_as_json(data)
        except Exception as e:
            return handle_error(e)

    @mcp.tool(
        name="angelone_convert_position",
        annotations={
            "title": "Convert Position",
            "readOnlyHint": False,
            "destructiveHint": False,
            "idempotentHint": False,
            "openWorldHint": True,
        },
    )
    async def angelone_convert_position(params: ConvertPositionInput) -> str:
        """Convert a position's product type (e.g., INTRADAY to DELIVERY).

        Args:
            params (ConvertPositionInput): Contains:
                - tradingsymbol, symboltoken, exchange
                - transaction_type: BUY or SELL
                - quantity: Quantity to convert
                - old_product_type: Current product type
                - new_product_type: Target product type
                - position_type: DAY or NET

        Returns:
            str: Conversion result
        """
        try:
            client = config.get_client()
            convert_params = {
                "exchange": params.exchange.value,
                "tradingsymbol": params.tradingsymbol,
                "symboltoken": params.symboltoken,
                "transactiontype": params.transaction_type.value,
                "quantity": params.quantity,
                "oldproducttype": params.old_product_type.value,
                "newproducttype": params.new_product_type.value,
                "type": params.position_type,
            }
            data = client.convertPosition(convert_params)
            return (
                f"**Position Converted Successfully**\n\n"
                f"- **Symbol**: {params.tradingsymbol}\n"
                f"- **From**: {params.old_product_type.value} → {params.new_product_type.value}\n"
                f"- **Qty**: {params.quantity}"
            )
        except Exception as e:
            return handle_error(e)
