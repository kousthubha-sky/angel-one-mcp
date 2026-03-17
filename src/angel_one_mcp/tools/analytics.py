"""Analytics tools - option greeks, gainers/losers, put-call ratio, charges."""

from mcp.server.fastmcp import FastMCP

from ..config import config
from ..formatting import format_as_json, handle_error, extract_data
from ..models import EstimateChargesInput


def register_analytics_tools(mcp: FastMCP) -> None:
    """Register analytics/advanced tools."""

    @mcp.tool(
        name="angelone_get_option_greeks",
        annotations={
            "title": "Get Option Greeks",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
    )
    async def angelone_get_option_greeks(
        name: str,
        expiry_date: str,
        strike_price: float,
        option_type: str,
    ) -> str:
        """Get option greeks (delta, gamma, theta, vega) for an option contract.

        Args:
            name (str): Underlying name (e.g., 'NIFTY', 'BANKNIFTY')
            expiry_date (str): Expiry date in 'DDMONYYYY' format (e.g., '25MAR2026')
            strike_price (float): Strike price
            option_type (str): 'CE' for Call or 'PE' for Put

        Returns:
            str: Option greeks data
        """
        try:
            client = config.get_client()
            params = {
                "name": name,
                "expirydate": expiry_date,
                "strikeprice": str(strike_price),
                "optiontype": option_type,
            }
            data = client.optionGreek(params)
            greeks = extract_data(data)

            if isinstance(greeks, list) and greeks:
                lines = [f"**Option Greeks** — {name} {strike_price} {option_type} ({expiry_date})\n"]
                for g in greeks:
                    lines.append(f"- **Delta**: {g.get('delta', 'N/A')}")
                    lines.append(f"- **Gamma**: {g.get('gamma', 'N/A')}")
                    lines.append(f"- **Theta**: {g.get('theta', 'N/A')}")
                    lines.append(f"- **Vega**: {g.get('vega', 'N/A')}")
                    lines.append(f"- **IV**: {g.get('implied_volatility', g.get('iv', 'N/A'))}")
                    lines.append(f"- **LTP**: ₹{g.get('ltp', 'N/A')}")
                    lines.append("")
                return "\n".join(lines)
            return format_as_json(data)
        except Exception as e:
            return handle_error(e)

    @mcp.tool(
        name="angelone_get_gainers_losers",
        annotations={
            "title": "Get Top Gainers/Losers",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
    )
    async def angelone_get_gainers_losers(
        data_type: str = "PercOIGainers",
        expiry_type: str = "NEAR",
    ) -> str:
        """Get top gainers and losers data.

        Args:
            data_type (str): Type of data. Options:
                PercOIGainers, PercOILosers, PercPriceGainers, PercPriceLosers,
                LongBuildUp, ShortBuildUp, LongUnwinding, ShortCovering
            expiry_type (str): NEAR or FAR

        Returns:
            str: Gainers/losers list
        """
        try:
            client = config.get_client()
            params = {
                "datatype": data_type,
                "expirytype": expiry_type,
            }
            data = client.gainersLosers(params)
            results = extract_data(data)

            if isinstance(results, list):
                if not results:
                    return f"No data for {data_type}."

                lines = [f"**{data_type}** (Expiry: {expiry_type})\n"]
                for item in results[:15]:
                    symbol = item.get("tradingSymbol", item.get("tradingsymbol", "N/A"))
                    ltp = item.get("ltp", "N/A")
                    change = item.get("percentChange", item.get("netChange", "N/A"))
                    lines.append(f"- **{symbol}** — LTP: ₹{ltp} | Change: {change}%")
                return "\n".join(lines)
            return format_as_json(data)
        except Exception as e:
            return handle_error(e)

    @mcp.tool(
        name="angelone_get_put_call_ratio",
        annotations={
            "title": "Get Put/Call Ratio",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
    )
    async def angelone_get_put_call_ratio() -> str:
        """Get the Put/Call ratio for the market.

        Returns:
            str: Put/Call ratio data
        """
        try:
            client = config.get_client()
            data = client.putCallRatio()
            pcr = extract_data(data)
            return format_as_json(pcr)
        except Exception as e:
            return handle_error(e)

    @mcp.tool(
        name="angelone_get_oi_buildup",
        annotations={
            "title": "Get OI Buildup",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
    )
    async def angelone_get_oi_buildup(
        expiry_type: str = "NEAR",
        data_type: str = "Long Built Up",
    ) -> str:
        """Get Open Interest buildup data.

        Args:
            expiry_type (str): NEAR or FAR
            data_type (str): 'Long Built Up', 'Short Built Up', 'Long Unwinding', 'Short Covering'

        Returns:
            str: OI buildup data
        """
        try:
            client = config.get_client()
            params = {
                "expirytype": expiry_type,
                "datatype": data_type,
            }
            data = client.oIBuildup(params)
            results = extract_data(data)
            return format_as_json(results)
        except Exception as e:
            return handle_error(e)

    @mcp.tool(
        name="angelone_estimate_charges",
        annotations={
            "title": "Estimate Brokerage & Charges",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
    )
    async def angelone_estimate_charges(params: EstimateChargesInput) -> str:
        """Estimate brokerage and other charges for a set of orders.

        Args:
            params (EstimateChargesInput): Contains:
                - orders: List of order dicts with product_type, transaction_type,
                  quantity, price, exchange, symbol_name, token

        Returns:
            str: Estimated charges breakdown
        """
        try:
            client = config.get_client()
            data = client.estimateCharges(params.orders)
            charges = extract_data(data)

            if isinstance(charges, dict):
                summary = charges.get("summary", charges)
                lines = ["**Estimated Charges**\n"]
                for key, value in summary.items():
                    lines.append(f"- **{key}**: ₹{value}")
                return "\n".join(lines)
            return format_as_json(data)
        except Exception as e:
            return handle_error(e)

    @mcp.tool(
        name="angelone_get_margin_api",
        annotations={
            "title": "Get Margin Requirement",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
    )
    async def angelone_get_margin_api(params: EstimateChargesInput) -> str:
        """Get margin requirement for a set of orders.

        Args:
            params (EstimateChargesInput): Contains orders list.

        Returns:
            str: Margin requirement details
        """
        try:
            client = config.get_client()
            data = client.getMarginApi(params.orders)
            return format_as_json(extract_data(data))
        except Exception as e:
            return handle_error(e)
