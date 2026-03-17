"""GTT (Good Till Triggered) tools - create, modify, cancel, list rules."""

from mcp.server.fastmcp import FastMCP

from ..config import config
from ..formatting import format_as_json, handle_error, extract_data
from ..models import GTTCreateInput, GTTModifyInput, GTTCancelInput, GTTListInput


def register_gtt_tools(mcp: FastMCP) -> None:
    """Register GTT tools."""

    @mcp.tool(
        name="angelone_create_gtt_rule",
        annotations={
            "title": "Create GTT Rule",
            "readOnlyHint": False,
            "destructiveHint": False,
            "idempotentHint": False,
            "openWorldHint": True,
        },
    )
    async def angelone_create_gtt_rule(params: GTTCreateInput) -> str:
        """Create a GTT (Good Till Triggered) rule.

        A GTT rule places an order automatically when the trigger price is hit.
        Useful for setting buy/sell targets that persist across trading days.

        Args:
            params (GTTCreateInput): Contains:
                - tradingsymbol, symboltoken, exchange
                - transaction_type: BUY or SELL
                - product_type: Product type
                - price: Order execution price
                - qty: Quantity
                - triggerprice: Price at which order triggers
                - timeperiod: Validity in days (max 365)

        Returns:
            str: GTT rule ID on success
        """
        try:
            client = config.get_client()
            gtt_params = {
                "tradingsymbol": params.tradingsymbol,
                "symboltoken": params.symboltoken,
                "exchange": params.exchange.value,
                "transactiontype": params.transaction_type.value,
                "producttype": params.product_type.value,
                "price": str(params.price),
                "qty": str(params.qty),
                "triggerprice": str(params.triggerprice),
            }
            if params.disclosedqty is not None:
                gtt_params["disclosedqty"] = str(params.disclosedqty)
            if params.timeperiod is not None:
                gtt_params["timeperiod"] = str(params.timeperiod)

            data = client.gttCreateRule(gtt_params)
            rule_data = extract_data(data)

            if isinstance(rule_data, dict):
                rule_id = rule_data.get("id", "N/A")
            else:
                rule_id = rule_data

            return (
                f"**GTT Rule Created Successfully**\n\n"
                f"- **Rule ID**: `{rule_id}`\n"
                f"- **Symbol**: {params.tradingsymbol} ({params.exchange.value})\n"
                f"- **Action**: {params.transaction_type.value} {params.qty} @ ₹{params.price}\n"
                f"- **Trigger**: ₹{params.triggerprice}\n\n"
                f"Use `angelone_list_gtt_rules` to monitor."
            )
        except Exception as e:
            return handle_error(e)

    @mcp.tool(
        name="angelone_modify_gtt_rule",
        annotations={
            "title": "Modify GTT Rule",
            "readOnlyHint": False,
            "destructiveHint": False,
            "idempotentHint": False,
            "openWorldHint": True,
        },
    )
    async def angelone_modify_gtt_rule(params: GTTModifyInput) -> str:
        """Modify an existing GTT rule.

        Args:
            params (GTTModifyInput): Contains rule id and updated parameters.

        Returns:
            str: Modified rule ID on success
        """
        try:
            client = config.get_client()
            gtt_params = {
                "id": str(params.id),
                "tradingsymbol": params.tradingsymbol,
                "symboltoken": params.symboltoken,
                "exchange": params.exchange.value,
                "transactiontype": params.transaction_type.value,
                "producttype": params.product_type.value,
                "price": str(params.price),
                "qty": str(params.qty),
                "triggerprice": str(params.triggerprice),
            }
            if params.disclosedqty is not None:
                gtt_params["disclosedqty"] = str(params.disclosedqty)
            if params.timeperiod is not None:
                gtt_params["timeperiod"] = str(params.timeperiod)

            data = client.gttModifyRule(gtt_params)
            return f"**GTT Rule Modified Successfully**\n\nRule ID: `{params.id}`"
        except Exception as e:
            return handle_error(e)

    @mcp.tool(
        name="angelone_cancel_gtt_rule",
        annotations={
            "title": "Cancel GTT Rule",
            "readOnlyHint": False,
            "destructiveHint": True,
            "idempotentHint": False,
            "openWorldHint": True,
        },
    )
    async def angelone_cancel_gtt_rule(params: GTTCancelInput) -> str:
        """Cancel an active GTT rule.

        Args:
            params (GTTCancelInput): Contains:
                - id: GTT rule ID
                - tradingsymbol, symboltoken, exchange

        Returns:
            str: Cancellation confirmation
        """
        try:
            client = config.get_client()
            gtt_params = {
                "id": str(params.id),
                "tradingsymbol": params.tradingsymbol,
                "symboltoken": params.symboltoken,
                "exchange": params.exchange.value,
            }
            data = client.gttCancelRule(gtt_params)
            return f"**GTT Rule Cancelled Successfully**\n\nRule ID: `{params.id}`"
        except Exception as e:
            return handle_error(e)

    @mcp.tool(
        name="angelone_get_gtt_rule",
        annotations={
            "title": "Get GTT Rule Details",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
    )
    async def angelone_get_gtt_rule(rule_id: int) -> str:
        """Get details of a specific GTT rule.

        Args:
            rule_id (int): GTT rule ID

        Returns:
            str: GTT rule details
        """
        try:
            client = config.get_client()
            data = client.gttDetails(rule_id)
            rule = extract_data(data)

            if isinstance(rule, dict):
                lines = [f"**GTT Rule** `{rule_id}`\n"]
                lines.append(f"- **Symbol**: {rule.get('tradingsymbol', 'N/A')} ({rule.get('exchange', '')})")
                lines.append(f"- **Type**: {rule.get('transactiontype', '')} {rule.get('qty', 0)} @ ₹{rule.get('price', 0)}")
                lines.append(f"- **Trigger**: ₹{rule.get('triggerprice', 0)}")
                lines.append(f"- **Status**: {rule.get('status', 'N/A')}")
                lines.append(f"- **Created**: {rule.get('createddate', 'N/A')}")
                lines.append(f"- **Expiry**: {rule.get('expirydate', 'N/A')}")
                return "\n".join(lines)
            return format_as_json(data)
        except Exception as e:
            return handle_error(e)

    @mcp.tool(
        name="angelone_list_gtt_rules",
        annotations={
            "title": "List GTT Rules",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
    )
    async def angelone_list_gtt_rules(params: GTTListInput) -> str:
        """List all GTT rules with optional status filter.

        Args:
            params (GTTListInput): Contains:
                - status: Filter by status (NEW, ACTIVE, CANCELLED, etc.)
                - page: Page number (default 1)
                - count: Results per page (default 10)

        Returns:
            str: List of GTT rules
        """
        try:
            client = config.get_client()
            gtt_params = {
                "status": params.status,
                "page": str(params.page),
                "count": str(params.count),
            }
            data = client.gttLists(gtt_params)
            rules = extract_data(data)

            if isinstance(rules, list):
                if not rules:
                    return "No GTT rules found."

                lines = [f"**GTT Rules** ({len(rules)} total)\n"]
                for rule in rules:
                    lines.append(
                        f"**Rule `{rule.get('id', 'N/A')}`** — "
                        f"{rule.get('tradingsymbol', 'N/A')} ({rule.get('exchange', '')})\n"
                        f"- {rule.get('transactiontype', '')} {rule.get('qty', 0)} @ ₹{rule.get('price', 0)}\n"
                        f"- Trigger: ₹{rule.get('triggerprice', 0)} | Status: {rule.get('status', 'N/A')}\n"
                    )
                return "\n".join(lines)
            return format_as_json(data)
        except Exception as e:
            return handle_error(e)
