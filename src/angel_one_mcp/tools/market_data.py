"""Market data tools - LTP, quotes, instrument search."""

from mcp.server.fastmcp import FastMCP

from ..config import config
from ..formatting import format_as_json, handle_error, extract_data
from ..models import LTPInput, MarketDataInput, SearchScripInput


def register_market_data_tools(mcp: FastMCP) -> None:
    """Register market data tools."""

    @mcp.tool(
        name="angelone_get_ltp",
        annotations={
            "title": "Get Last Traded Price",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
    )
    async def angelone_get_ltp(params: LTPInput) -> str:
        """Get the last traded price (LTP) for a specific instrument.

        Args:
            params (LTPInput): Contains:
                - exchange (str): Exchange (NSE, BSE, NFO, MCX)
                - tradingsymbol (str): Symbol (e.g., 'RELIANCE-EQ')
                - symboltoken (str): Symbol token

        Returns:
            str: Last traded price
        """
        try:
            client = config.get_client()
            data = client.ltpData(params.exchange.value, params.tradingsymbol, params.symboltoken)
            ltp_data = extract_data(data)

            if isinstance(ltp_data, dict):
                ltp = ltp_data.get("ltp", "N/A")
                return (
                    f"**{params.tradingsymbol}** ({params.exchange.value})\n"
                    f"- **LTP**: ₹{ltp}\n"
                    f"- **Token**: {params.symboltoken}"
                )
            return format_as_json(data)
        except Exception as e:
            return handle_error(e)

    @mcp.tool(
        name="angelone_get_market_data",
        annotations={
            "title": "Get Market Data (Quotes)",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
    )
    async def angelone_get_market_data(params: MarketDataInput) -> str:
        """Get market data for multiple instruments in one call.

        Supports three modes:
        - LTP: Just last traded price
        - OHLC: Open, high, low, close prices
        - FULL: Complete market depth, volume, OI, etc.

        Args:
            params (MarketDataInput): Contains:
                - mode (str): LTP, OHLC, or FULL
                - exchange_tokens (dict): {exchange: [token1, token2]}
                  Example: {"NSE": ["3045", "99926000"]}

        Returns:
            str: Market data for all requested instruments
        """
        try:
            client = config.get_client()
            data = client.getMarketData(params.mode.value, params.exchange_tokens)
            market_data = extract_data(data)

            if isinstance(market_data, dict):
                fetched = market_data.get("fetched", [])
                unfetched = market_data.get("unfetched", [])

                lines = [f"**Market Data** (Mode: {params.mode.value})\n"]

                for item in fetched:
                    symbol = item.get("tradingSymbol", item.get("tradingsymbol", "N/A"))
                    exchange = item.get("exchange", "")
                    ltp = item.get("ltp", "N/A")
                    lines.append(f"### {symbol} ({exchange})")
                    lines.append(f"- **LTP**: ₹{ltp}")

                    if params.mode.value in ("OHLC", "FULL"):
                        lines.append(f"- **Open**: ₹{item.get('open', 'N/A')}")
                        lines.append(f"- **High**: ₹{item.get('high', 'N/A')}")
                        lines.append(f"- **Low**: ₹{item.get('low', 'N/A')}")
                        lines.append(f"- **Close**: ₹{item.get('close', 'N/A')}")

                    if params.mode.value == "FULL":
                        lines.append(f"- **Volume**: {item.get('tradeVolume', item.get('volume', 'N/A'))}")
                        lines.append(f"- **OI**: {item.get('opnInterest', 'N/A')}")
                        lines.append(f"- **Avg Price**: ₹{item.get('averagePrice', 'N/A')}")
                        lines.append(f"- **Upper Circuit**: ₹{item.get('upperCircuit', 'N/A')}")
                        lines.append(f"- **Lower Circuit**: ₹{item.get('lowerCircuit', 'N/A')}")
                    lines.append("")

                if unfetched:
                    lines.append(f"\n**Unfetched tokens**: {', '.join(str(t) for t in unfetched)}")

                return "\n".join(lines)
            return format_as_json(data)
        except Exception as e:
            return handle_error(e)

    @mcp.tool(
        name="angelone_search_scrip",
        annotations={
            "title": "Search Instruments",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
    )
    async def angelone_search_scrip(params: SearchScripInput) -> str:
        """Search for instruments/scrips by name on an exchange.

        Use this to find the symboltoken needed for other tools like
        place_order, get_ltp, get_historical_data, etc.

        Args:
            params (SearchScripInput): Contains:
                - exchange (str): Exchange to search in (NSE, BSE, NFO, MCX)
                - search_scrip (str): Search query (e.g., 'RELIANCE', 'NIFTY')

        Returns:
            str: Matching instruments with symbol, token, and details
        """
        try:
            client = config.get_client()
            data = client.searchScrip(params.exchange.value, params.search_scrip)
            results = extract_data(data)

            if isinstance(results, list):
                if not results:
                    return f"No instruments found matching '{params.search_scrip}' on {params.exchange.value}."

                lines = [f"**Search Results** for '{params.search_scrip}' on {params.exchange.value} ({len(results)} found)\n"]
                for item in results[:20]:  # Limit to 20 results
                    lines.append(
                        f"- **{item.get('tradingsymbol', 'N/A')}** "
                        f"(Token: `{item.get('symboltoken', 'N/A')}`) "
                        f"— {item.get('symbolname', item.get('name', ''))}"
                    )
                if len(results) > 20:
                    lines.append(f"\n... and {len(results) - 20} more results. Refine your search for fewer matches.")
                return "\n".join(lines)
            return format_as_json(data)
        except Exception as e:
            return handle_error(e)
