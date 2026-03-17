"""Pydantic input models for Angel One MCP tools."""

from enum import Enum
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict


# --- Enums ---

class Exchange(str, Enum):
    """Supported exchanges."""
    NSE = "NSE"
    BSE = "BSE"
    NFO = "NFO"
    MCX = "MCX"
    CDS = "CDS"
    BFO = "BFO"


class TransactionType(str, Enum):
    """Buy or Sell."""
    BUY = "BUY"
    SELL = "SELL"


class OrderType(str, Enum):
    """Order types."""
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOPLOSS_LIMIT = "STOPLOSS_LIMIT"
    STOPLOSS_MARKET = "STOPLOSS_MARKET"


class ProductType(str, Enum):
    """Product types."""
    DELIVERY = "DELIVERY"
    CARRYFORWARD = "CARRYFORWARD"
    MARGIN = "MARGIN"
    INTRADAY = "INTRADAY"
    BO = "BO"


class Variety(str, Enum):
    """Order varieties."""
    NORMAL = "NORMAL"
    STOPLOSS = "STOPLOSS"
    AMO = "AMO"
    ROBO = "ROBO"


class Duration(str, Enum):
    """Order duration/validity."""
    DAY = "DAY"
    IOC = "IOC"


class CandleInterval(str, Enum):
    """Historical candle intervals."""
    ONE_MINUTE = "ONE_MINUTE"
    THREE_MINUTE = "THREE_MINUTE"
    FIVE_MINUTE = "FIVE_MINUTE"
    TEN_MINUTE = "TEN_MINUTE"
    FIFTEEN_MINUTE = "FIFTEEN_MINUTE"
    THIRTY_MINUTE = "THIRTY_MINUTE"
    ONE_HOUR = "ONE_HOUR"
    ONE_DAY = "ONE_DAY"


class MarketDataMode(str, Enum):
    """Market data modes for getMarketData."""
    LTP = "LTP"
    OHLC = "OHLC"
    FULL = "FULL"


# --- Input Models ---

class LoginInput(BaseModel):
    """Input for login/session generation."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    client_code: str = Field(..., description="Angel One client code (e.g., 'A12345')", min_length=1)
    password: str = Field(..., description="Angel One PIN", min_length=1)
    totp: str = Field(..., description="Time-based OTP (6 digits) from authenticator app or pyotp", min_length=6, max_length=6)


class PlaceOrderInput(BaseModel):
    """Input for placing an order."""
    model_config = ConfigDict(str_strip_whitespace=True, validate_assignment=True, extra="forbid")

    tradingsymbol: str = Field(..., description="Trading symbol (e.g., 'RELIANCE-EQ', 'NIFTY25MAR23000CE')", min_length=1)
    symboltoken: str = Field(..., description="Symbol token (numeric ID, get from angelone_search_scrip)", min_length=1)
    exchange: Exchange = Field(..., description="Exchange: NSE, BSE, NFO, MCX, CDS, BFO")
    transaction_type: TransactionType = Field(..., description="BUY or SELL")
    quantity: int = Field(..., description="Number of shares/lots to trade", gt=0)
    order_type: OrderType = Field(default=OrderType.MARKET, description="MARKET, LIMIT, STOPLOSS_LIMIT, or STOPLOSS_MARKET")
    product_type: ProductType = Field(default=ProductType.DELIVERY, description="DELIVERY, CARRYFORWARD, MARGIN, INTRADAY, or BO")
    price: Optional[float] = Field(default=None, description="Price for LIMIT/STOPLOSS_LIMIT orders", ge=0)
    trigger_price: Optional[float] = Field(default=None, description="Trigger price for STOPLOSS orders", ge=0)
    variety: Variety = Field(default=Variety.NORMAL, description="Order variety: NORMAL, STOPLOSS, AMO, ROBO")
    duration: Duration = Field(default=Duration.DAY, description="Order duration: DAY or IOC")
    squareoff: Optional[float] = Field(default=None, description="Squareoff value (for BO orders)", ge=0)
    stoploss: Optional[float] = Field(default=None, description="Stoploss value (for BO orders)", ge=0)
    trailing_stoploss: Optional[float] = Field(default=None, description="Trailing stoploss (for BO orders)", ge=0)
    order_tag: Optional[str] = Field(default=None, description="Optional tag for the order", max_length=20)


class ModifyOrderInput(BaseModel):
    """Input for modifying an order."""
    model_config = ConfigDict(str_strip_whitespace=True, validate_assignment=True, extra="forbid")

    order_id: str = Field(..., description="Order ID to modify", min_length=1)
    variety: Variety = Field(default=Variety.NORMAL, description="Order variety")
    tradingsymbol: Optional[str] = Field(default=None, description="Trading symbol")
    symboltoken: Optional[str] = Field(default=None, description="Symbol token")
    exchange: Optional[Exchange] = Field(default=None, description="Exchange")
    order_type: Optional[OrderType] = Field(default=None, description="New order type")
    product_type: Optional[ProductType] = Field(default=None, description="New product type")
    quantity: Optional[int] = Field(default=None, description="New quantity", gt=0)
    price: Optional[float] = Field(default=None, description="New price", ge=0)
    trigger_price: Optional[float] = Field(default=None, description="New trigger price", ge=0)
    duration: Optional[Duration] = Field(default=None, description="New duration")


class CancelOrderInput(BaseModel):
    """Input for cancelling an order."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    order_id: str = Field(..., description="Order ID to cancel", min_length=1)
    variety: Variety = Field(default=Variety.NORMAL, description="Order variety: NORMAL, STOPLOSS, AMO, ROBO")


class ConvertPositionInput(BaseModel):
    """Input for converting a position's product type."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    tradingsymbol: str = Field(..., description="Trading symbol", min_length=1)
    symboltoken: str = Field(..., description="Symbol token", min_length=1)
    exchange: Exchange = Field(..., description="Exchange")
    transaction_type: TransactionType = Field(..., description="BUY or SELL")
    quantity: int = Field(..., description="Quantity to convert", gt=0)
    old_product_type: ProductType = Field(..., description="Current product type")
    new_product_type: ProductType = Field(..., description="Target product type")
    position_type: str = Field(default="DAY", description="'DAY' or 'NET'")


class HistoricalDataInput(BaseModel):
    """Input for fetching historical candle data."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    exchange: Exchange = Field(..., description="Exchange: NSE, BSE, NFO, MCX")
    symboltoken: str = Field(..., description="Symbol token (get from angelone_search_scrip)", min_length=1)
    interval: CandleInterval = Field(..., description="Candle interval: ONE_MINUTE, FIVE_MINUTE, FIFTEEN_MINUTE, ONE_HOUR, ONE_DAY, etc.")
    from_date: str = Field(..., description="Start date in 'YYYY-MM-DD HH:MM' format", min_length=10)
    to_date: str = Field(..., description="End date in 'YYYY-MM-DD HH:MM' format", min_length=10)


class LTPInput(BaseModel):
    """Input for getting last traded price."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    exchange: Exchange = Field(..., description="Exchange: NSE, BSE, NFO, MCX")
    tradingsymbol: str = Field(..., description="Trading symbol (e.g., 'RELIANCE-EQ')", min_length=1)
    symboltoken: str = Field(..., description="Symbol token", min_length=1)


class MarketDataInput(BaseModel):
    """Input for getting market data (quotes)."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    mode: MarketDataMode = Field(..., description="Data mode: LTP, OHLC, or FULL")
    exchange_tokens: dict = Field(
        ...,
        description=(
            "Dict of exchange to list of symbol tokens. "
            "Example: {'NSE': ['3045', '99926000'], 'NFO': ['46024']}"
        ),
    )


class SearchScripInput(BaseModel):
    """Input for searching instruments/scrips."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    exchange: Exchange = Field(..., description="Exchange to search in: NSE, BSE, NFO, MCX")
    search_scrip: str = Field(..., description="Search query (e.g., 'RELIANCE', 'NIFTY')", min_length=1)


class GTTCreateInput(BaseModel):
    """Input for creating a GTT (Good Till Triggered) rule."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    tradingsymbol: str = Field(..., description="Trading symbol", min_length=1)
    symboltoken: str = Field(..., description="Symbol token", min_length=1)
    exchange: Exchange = Field(..., description="Exchange")
    transaction_type: TransactionType = Field(..., description="BUY or SELL")
    product_type: ProductType = Field(..., description="Product type")
    price: float = Field(..., description="Order price", gt=0)
    qty: int = Field(..., description="Quantity", gt=0)
    triggerprice: float = Field(..., description="Trigger price", gt=0)
    disclosedqty: Optional[int] = Field(default=None, description="Disclosed quantity", ge=0)
    timeperiod: Optional[int] = Field(default=None, description="Validity in days (max 365)", ge=1, le=365)


class GTTModifyInput(BaseModel):
    """Input for modifying a GTT rule."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    id: int = Field(..., description="GTT rule ID to modify", gt=0)
    tradingsymbol: str = Field(..., description="Trading symbol", min_length=1)
    symboltoken: str = Field(..., description="Symbol token", min_length=1)
    exchange: Exchange = Field(..., description="Exchange")
    transaction_type: TransactionType = Field(..., description="BUY or SELL")
    product_type: ProductType = Field(..., description="Product type")
    price: float = Field(..., description="New order price", gt=0)
    qty: int = Field(..., description="New quantity", gt=0)
    triggerprice: float = Field(..., description="New trigger price", gt=0)
    disclosedqty: Optional[int] = Field(default=None, description="Disclosed quantity", ge=0)
    timeperiod: Optional[int] = Field(default=None, description="Validity in days", ge=1, le=365)


class GTTCancelInput(BaseModel):
    """Input for cancelling a GTT rule."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    id: int = Field(..., description="GTT rule ID to cancel", gt=0)
    tradingsymbol: str = Field(..., description="Trading symbol", min_length=1)
    symboltoken: str = Field(..., description="Symbol token", min_length=1)
    exchange: Exchange = Field(..., description="Exchange")


class GTTListInput(BaseModel):
    """Input for listing GTT rules."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    status: List[str] = Field(
        default=["NEW", "CANCELLED", "ACTIVE", "SENTTOEXCHANGE", "FORALL"],
        description="Filter by status: NEW, CANCELLED, ACTIVE, SENTTOEXCHANGE, FORALL",
    )
    page: int = Field(default=1, description="Page number", ge=1)
    count: int = Field(default=10, description="Results per page", ge=1, le=50)


class EstimateChargesInput(BaseModel):
    """Input for estimating brokerage/charges."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    orders: List[dict] = Field(
        ...,
        description=(
            "List of order dicts for charge estimation. Each: "
            "{product_type, transaction_type, quantity, price, exchange, symbol_name, token}"
        ),
        min_length=1,
    )
