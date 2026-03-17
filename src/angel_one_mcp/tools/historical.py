"""Historical candle data tools."""

from mcp.server.fastmcp import FastMCP

from ..config import config
from ..formatting import format_as_json, format_as_markdown_table, handle_error, extract_data
from ..models import HistoricalDataInput


def register_historical_tools(mcp: FastMCP) -> None:
    """Register historical data tools."""

    @mcp.tool(
        name="angelone_get_candle_data",
        annotations={
            "title": "Get Historical Candle Data",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
    )
    async def angelone_get_candle_data(params: HistoricalDataInput) -> str:
        """Get historical OHLCV candle data for an instrument.

        Use angelone_search_scrip first to get the symboltoken.

        Args:
            params (HistoricalDataInput): Contains:
                - exchange (str): Exchange (NSE, BSE, NFO, MCX)
                - symboltoken (str): Symbol token
                - interval (str): ONE_MINUTE, FIVE_MINUTE, FIFTEEN_MINUTE, ONE_HOUR, ONE_DAY, etc.
                - from_date (str): Start date 'YYYY-MM-DD HH:MM'
                - to_date (str): End date 'YYYY-MM-DD HH:MM'

        Returns:
            str: OHLCV candle data in table format
        """
        try:
            client = config.get_client()
            historic_params = {
                "exchange": params.exchange.value,
                "symboltoken": params.symboltoken,
                "interval": params.interval.value,
                "fromdate": params.from_date,
                "todate": params.to_date,
            }
            data = client.getCandleData(historic_params)
            candles = extract_data(data)

            if isinstance(candles, list):
                if not candles:
                    return "No candle data available for the specified range."

                lines = [f"**Historical Data** ({params.interval.value}) — {len(candles)} candles\n"]
                lines.append("| Timestamp | Open | High | Low | Close | Volume |")
                lines.append("| --- | --- | --- | --- | --- | --- |")

                # Show first 50 and last 10 if too many candles
                if len(candles) > 60:
                    for c in candles[:50]:
                        lines.append(f"| {c[0]} | {c[1]} | {c[2]} | {c[3]} | {c[4]} | {c[5]} |")
                    lines.append(f"| ... | ... | ... | ... | ... | ... |")
                    lines.append(f"| *({len(candles) - 60} rows omitted)* | | | | | |")
                    for c in candles[-10:]:
                        lines.append(f"| {c[0]} | {c[1]} | {c[2]} | {c[3]} | {c[4]} | {c[5]} |")
                else:
                    for c in candles:
                        lines.append(f"| {c[0]} | {c[1]} | {c[2]} | {c[3]} | {c[4]} | {c[5]} |")

                return "\n".join(lines)
            return format_as_json(data)
        except Exception as e:
            return handle_error(e)
