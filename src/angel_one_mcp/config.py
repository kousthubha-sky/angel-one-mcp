"""Configuration and Angel One SmartAPI client management."""

import os
from typing import Optional

from dotenv import load_dotenv
from SmartApi import SmartConnect

load_dotenv()


class AngelOneConfig:
    """Singleton configuration for Angel One SmartAPI client."""

    _instance: Optional["AngelOneConfig"] = None
    _client: Optional[SmartConnect] = None
    _feed_token: Optional[str] = None

    def __new__(cls) -> "AngelOneConfig":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    @property
    def api_key(self) -> str:
        key = os.getenv("ANGELONE_API_KEY", "")
        if not key:
            raise ValueError(
                "ANGELONE_API_KEY not set. Get your API key from https://smartapi.angelone.in/"
            )
        return key

    @property
    def client_code(self) -> str:
        code = os.getenv("ANGELONE_CLIENT_CODE", "")
        if not code:
            raise ValueError(
                "ANGELONE_CLIENT_CODE not set. This is your Angel One client ID."
            )
        return code

    @property
    def password(self) -> str:
        pwd = os.getenv("ANGELONE_PASSWORD", "")
        if not pwd:
            raise ValueError(
                "ANGELONE_PASSWORD not set. This is your Angel One PIN."
            )
        return pwd

    @property
    def totp_secret(self) -> Optional[str]:
        return os.getenv("ANGELONE_TOTP_SECRET")

    def get_client(self) -> SmartConnect:
        """Get or create the SmartConnect client instance."""
        if self._client is None:
            self._client = SmartConnect(api_key=self.api_key)
        return self._client

    def generate_session(self, client_code: str, password: str, totp: str) -> dict:
        """Login and generate session tokens.

        Args:
            client_code: Angel One client code
            password: PIN
            totp: Time-based OTP

        Returns:
            Session data with jwtToken, refreshToken, etc.
        """
        client = self.get_client()
        data = client.generateSession(client_code, password, totp)
        if data.get("status"):
            self._feed_token = client.getfeedToken()
        return data

    def generate_session_from_env(self) -> dict:
        """Login using environment variables. Generates TOTP automatically if secret is set."""
        import pyotp

        totp_secret = self.totp_secret
        if not totp_secret:
            raise ValueError(
                "ANGELONE_TOTP_SECRET not set. Required for auto-login. "
                "Get it from the QR code during TOTP setup in your Angel One app."
            )
        totp = pyotp.TOTP(totp_secret).now()
        return self.generate_session(self.client_code, self.password, totp)

    def terminate_session(self) -> dict:
        """Logout and invalidate the session."""
        client = self.get_client()
        return client.terminateSession(self.client_code)

    @property
    def feed_token(self) -> Optional[str]:
        return self._feed_token


config = AngelOneConfig()
