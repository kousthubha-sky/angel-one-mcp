"""Order management tools - place, modify, cancel, list orders and trades."""

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field, ConfigDict

from ..config import config
from ..formatting import format_as_json, format_order, handle_error, extract_data
from ..models import PlaceOrderInput, ModifyOrderInput, CancelOrderInput


class OrderIdInput(BaseModel):
    """Input for querying a specific order."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    order_id: str = Field(..., description="The order ID to query", min_length=1)


def register_order_tools(mcp: FastMCP) -> None:
    """Register order management tools."""

    @mcp.tool(
        name="angelone_place_order",
        annotations={
            "title": "Place Order",
            "readOnlyHint": False,
            "destructiveHint": False,
            "idempotentHint": False,
            "openWorldHint": True,
        },
    )
    async def angelone_place_order(params: PlaceOrderInput) -> str:
        """Place a stock/F&O order on Angel One.

        Supports regular, AMO, stoploss, and bracket orders
        across NSE, BSE, NFO, MCX, CDS, BFO exchanges.

        Args:
            params (PlaceOrderInput): Order parameters including:
                - tradingsymbol (str): Trading symbol (e.g., 'RELIANCE-EQ')
                - symboltoken (str): Symbol token (get from angelone_search_scrip)
                - exchange (str): Exchange (NSE, BSE, NFO, MCX, etc.)
                - transaction_type (str): BUY or SELL
                - quantity (int): Number of shares/lots
                - order_type (str): MARKET, LIMIT, STOPLOSS_LIMIT, STOPLOSS_MARKET
                - product_type (str): DELIVERY, CARRYFORWARD, MARGIN, INTRADAY, BO
                - price (float): Price for LIMIT orders
                - trigger_price (float): Trigger price for STOPLOSS orders
                - variety (str): NORMAL, STOPLOSS, AMO, ROBO
                - duration (str): DAY or IOC

        Returns:
            str: Order ID on success, error message on failure
        """
        try:
            client = config.get_client()
            order_params = {
                "variety": params.variety.value,
                "tradingsymbol": params.tradingsymbol,
                "symboltoken": params.symboltoken,
                "transactiontype": params.transaction_type.value,
                "exchange": params.exchange.value,
                "ordertype": params.order_type.value,
                "producttype": params.product_type.value,
                "duration": params.duration.value,
                "quantity": params.quantity,
            }
            if params.price is not None:
                order_params["price"] = str(params.price)
            else:
                order_params["price"] = "0"
            if params.trigger_price is not None:
                order_params["triggerprice"] = str(params.trigger_price)
            else:
                order_params["triggerprice"] = "0"
            if params.squareoff is not None:
                order_params["squareoff"] = str(params.squareoff)
            if params.stoploss is not None:
                order_params["stoploss"] = str(params.stoploss)
            if params.trailing_stoploss is not None:
                order_params["trailingstoploss"] = str(params.trailing_stoploss)
            if params.order_tag:
                order_params["ordertag"] = params.order_tag

            data = client.placeOrder(order_params)

            if data:
                return (
                    f"**Order Placed Successfully**\n\n"
                    f"- **Order ID**: `{data}`\n"
                    f"- **Symbol**: {params.tradingsymbol} ({params.exchange.value})\n"
                    f"- **Action**: {params.transaction_type.value} {params.quantity} @ {params.order_type.value}\n"
                    f"- **Product**: {params.product_type.value}\n\n"
                    f"Use `angelone_get_order_book` to track status."
                )
            return "Order placement returned no order ID. Check angelone_get_order_book for status."
        except Exception as e:
            return handle_error(e)

    @mcp.tool(
        name="angelone_modify_order",
        annotations={
            "title": "Modify Order",
            "readOnlyHint": False,
            "destructiveHint": False,
            "idempotentHint": False,
            "openWorldHint": True,
        },
    )
    async def angelone_modify_order(params: ModifyOrderInput) -> str:
        """Modify a pending order's quantity, price, order type, or duration.

        Only pending (open) orders can be modified.

        Args:
            params (ModifyOrderInput): Contains order_id and fields to modify.

        Returns:
            str: Modified order ID on success
        """
        try:
            client = config.get_client()
            mod_params = {
                "variety": params.variety.value,
                "orderid": params.order_id,
            }
            if params.tradingsymbol:
                mod_params["tradingsymbol"] = params.tradingsymbol
            if params.symboltoken:
                mod_params["symboltoken"] = params.symboltoken
            if params.exchange:
                mod_params["exchange"] = params.exchange.value
            if params.order_type:
                mod_params["ordertype"] = params.order_type.value
            if params.product_type:
                mod_params["producttype"] = params.product_type.value
            if params.quantity is not None:
                mod_params["quantity"] = str(params.quantity)
            if params.price is not None:
                mod_params["price"] = str(params.price)
            if params.trigger_price is not None:
                mod_params["triggerprice"] = str(params.trigger_price)
            if params.duration:
                mod_params["duration"] = params.duration.value

            data = client.modifyOrder(mod_params)
            return f"**Order Modified Successfully**\n\nOrder ID: `{data}`"
        except Exception as e:
            return handle_error(e)

    @mcp.tool(
        name="angelone_cancel_order",
        annotations={
            "title": "Cancel Order",
            "readOnlyHint": False,
            "destructiveHint": True,
            "idempotentHint": False,
            "openWorldHint": True,
        },
    )
    async def angelone_cancel_order(params: CancelOrderInput) -> str:
        """Cancel a pending order.

        Only pending (open) orders can be cancelled.

        Args:
            params (CancelOrderInput): Contains:
                - order_id (str): Order ID to cancel
                - variety (str): Order variety (NORMAL, STOPLOSS, AMO, ROBO)

        Returns:
            str: Cancelled order ID on success
        """
        try:
            client = config.get_client()
            data = client.cancelOrder(params.order_id, params.variety.value)
            return f"**Order Cancelled Successfully**\n\nOrder ID: `{data}`"
        except Exception as e:
            return handle_error(e)

    @mcp.tool(
        name="angelone_get_order_book",
        annotations={
            "title": "Get Order Book",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
    )
    async def angelone_get_order_book() -> str:
        """Get all orders placed today.

        Returns the full order book for the current trading day,
        including completed, pending, cancelled, and rejected orders.

        Returns:
            str: List of all orders with status, symbol, quantity, and price details
        """
        try:
            client = config.get_client()
            data = client.orderBook()
            orders = extract_data(data)

            if not orders or (isinstance(orders, dict) and not orders):
                return "No orders placed today."

            if isinstance(orders, list):
                lines = [f"**Orders Today** ({len(orders)} total)\n"]
                for order in orders:
                    lines.append(format_order(order))
                    lines.append("")
                return "\n".join(lines)
            return format_as_json(data)
        except Exception as e:
            return handle_error(e)

    @mcp.tool(
        name="angelone_get_trade_book",
        annotations={
            "title": "Get Trade Book",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
    )
    async def angelone_get_trade_book() -> str:
        """Get all executed trades for today.

        Returns only filled/executed trades (not pending orders).

        Returns:
            str: List of all trades with fill price, quantity, and timestamps
        """
        try:
            client = config.get_client()
            data = client.tradeBook()
            trades = extract_data(data)

            if not trades or (isinstance(trades, dict) and not trades):
                return "No trades executed today."

            if isinstance(trades, list):
                lines = [f"**Trades Today** ({len(trades)} total)\n"]
                for trade in trades:
                    lines.append(
                        f"**{trade.get('tradingsymbol', 'N/A')}** ({trade.get('exchange', '')})\n"
                        f"- {trade.get('transactiontype', '')} {trade.get('fillsize', trade.get('quantity', 0))} "
                        f"@ ₹{trade.get('fillprice', trade.get('averageprice', 0))}\n"
                        f"- Order: `{trade.get('orderid', '')}` | Trade: `{trade.get('tradeid', '')}`\n"
                        f"- Time: {trade.get('filltime', trade.get('updatetime', 'N/A'))}\n"
                    )
                return "\n".join(lines)
            return format_as_json(data)
        except Exception as e:
            return handle_error(e)

    @mcp.tool(
        name="angelone_get_order_details",
        annotations={
            "title": "Get Individual Order Details",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
    )
    async def angelone_get_order_details(order_id: str) -> str:
        """Get detailed status of a specific order.

        Args:
            order_id (str): The order ID to query

        Returns:
            str: Order details with status, fills, and timestamps
        """
        try:
            client = config.get_client()
            data = client.individual_order_details(order_id)
            orders = extract_data(data)

            if isinstance(orders, list) and orders:
                lines = [f"**Order Details** - `{order_id}`\n"]
                for entry in orders:
                    lines.append(format_order(entry))
                    lines.append("")
                return "\n".join(lines)
            elif isinstance(orders, dict):
                return format_order(orders)
            return format_as_json(data)
        except Exception as e:
            return handle_error(e)
