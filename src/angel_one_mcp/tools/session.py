"""Session/authentication tools - login, logout, profile."""

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field, ConfigDict

from ..config import config
from ..formatting import handle_error, format_as_json, extract_data


def register_session_tools(mcp: FastMCP) -> None:
    """Register session management tools."""

    @mcp.tool(
        name="angelone_login",
        annotations={
            "title": "Login to Angel One",
            "readOnlyHint": False,
            "destructiveHint": False,
            "idempotentHint": False,
            "openWorldHint": True,
        },
    )
    async def angelone_login(client_code: str, password: str, totp: str) -> str:
        """Login to Angel One and generate session tokens.

        Creates a new trading session using your Angel One credentials.
        The session token (JWT) is stored internally and used for all subsequent API calls.

        Args:
            client_code (str): Your Angel One client code (e.g., 'A12345')
            password (str): Your Angel One PIN
            totp (str): 6-digit TOTP from authenticator app

        Returns:
            str: Session details on success, error message on failure
        """
        try:
            data = config.generate_session(client_code, password, totp)
            if data.get("status"):
                session = data.get("data", {})
                return (
                    f"**Login Successful**\n\n"
                    f"- **Client Code**: {client_code}\n"
                    f"- **Name**: {session.get('name', 'N/A')}\n"
                    f"- **Email**: {session.get('email', 'N/A')}\n"
                    f"- **Exchanges**: {', '.join(session.get('exchanges', []))}\n"
                    f"- **Products**: {', '.join(session.get('products', []))}\n\n"
                    f"Session is active. You can now use all trading tools."
                )
            return f"Login failed: {data.get('message', 'Unknown error')}"
        except Exception as e:
            return handle_error(e)

    @mcp.tool(
        name="angelone_auto_login",
        annotations={
            "title": "Auto-Login using Environment Variables",
            "readOnlyHint": False,
            "destructiveHint": False,
            "idempotentHint": False,
            "openWorldHint": True,
        },
    )
    async def angelone_auto_login() -> str:
        """Auto-login using credentials from environment variables.

        Requires ANGELONE_CLIENT_CODE, ANGELONE_PASSWORD, and ANGELONE_TOTP_SECRET
        to be set in the environment. Automatically generates the TOTP.

        Returns:
            str: Session details on success, error message on failure
        """
        try:
            data = config.generate_session_from_env()
            if data.get("status"):
                session = data.get("data", {})
                return (
                    f"**Auto-Login Successful**\n\n"
                    f"- **Client Code**: {config.client_code}\n"
                    f"- **Name**: {session.get('name', 'N/A')}\n\n"
                    f"Session is active."
                )
            return f"Auto-login failed: {data.get('message', 'Unknown error')}"
        except Exception as e:
            return handle_error(e)

    @mcp.tool(
        name="angelone_logout",
        annotations={
            "title": "Logout from Angel One",
            "readOnlyHint": False,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
    )
    async def angelone_logout() -> str:
        """Logout and invalidate the current session.

        Returns:
            str: Logout confirmation or error
        """
        try:
            data = config.terminate_session()
            return "**Logged out successfully.** Session invalidated."
        except Exception as e:
            return handle_error(e)

    @mcp.tool(
        name="angelone_get_profile",
        annotations={
            "title": "Get User Profile",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
    )
    async def angelone_get_profile() -> str:
        """Get the logged-in user's profile information.

        Returns client name, email, phone, broker, exchanges enabled, etc.

        Returns:
            str: User profile details in Markdown format
        """
        try:
            client = config.get_client()
            data = client.getProfile(config.get_client().refresh_token if hasattr(config.get_client(), 'refresh_token') else "")
            profile = extract_data(data)

            if isinstance(profile, dict):
                lines = ["**User Profile**\n"]
                lines.append(f"- **Name**: {profile.get('name', 'N/A')}")
                lines.append(f"- **Client Code**: {profile.get('clientcode', 'N/A')}")
                lines.append(f"- **Email**: {profile.get('email', 'N/A')}")
                lines.append(f"- **Phone**: {profile.get('mobileno', 'N/A')}")
                lines.append(f"- **Broker**: {profile.get('broker', 'N/A')}")
                exchanges = profile.get("exchanges", [])
                if exchanges:
                    lines.append(f"- **Exchanges**: {', '.join(exchanges)}")
                products = profile.get("products", [])
                if products:
                    lines.append(f"- **Products**: {', '.join(products)}")
                return "\n".join(lines)
            return format_as_json(data)
        except Exception as e:
            return handle_error(e)

    @mcp.tool(
        name="angelone_get_rms_limit",
        annotations={
            "title": "Get Margins / RMS Limits",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
    )
    async def angelone_get_rms_limit() -> str:
        """Get account margins and risk management (RMS) limits.

        Shows available cash, margins, collateral, and utilization across segments.

        Returns:
            str: Margin details in Markdown format
        """
        try:
            client = config.get_client()
            data = client.rmsLimit()
            limits = extract_data(data)

            if isinstance(limits, dict):
                lines = ["**Account Margins / RMS Limits**\n"]
                lines.append(f"- **Net**: {limits.get('net', 'N/A')}")
                lines.append(f"- **Available Cash**: {limits.get('availablecash', 'N/A')}")
                lines.append(f"- **Available Intraday Payin**: {limits.get('availableintradaypayin', 'N/A')}")
                lines.append(f"- **Collateral**: {limits.get('collateral', 'N/A')}")
                lines.append(f"- **M2M Unrealized**: {limits.get('m2munrealized', 'N/A')}")
                lines.append(f"- **M2M Realized**: {limits.get('m2mrealized', 'N/A')}")
                lines.append(f"- **Utilised Debits**: {limits.get('utiliseddebits', 'N/A')}")
                lines.append(f"- **Utilised Span**: {limits.get('utilisedspan', 'N/A')}")
                lines.append(f"- **Utilised Option Premium**: {limits.get('utilisedoptionpremium', 'N/A')}")
                lines.append(f"- **Utilised Holding Sales**: {limits.get('utilisedholdingsales', 'N/A')}")
                lines.append(f"- **Utilised Exposure**: {limits.get('utilisedexposure', 'N/A')}")
                lines.append(f"- **Utilised Turnover**: {limits.get('utilisedturnover', 'N/A')}")
                return "\n".join(lines)
            return format_as_json(data)
        except Exception as e:
            return handle_error(e)
