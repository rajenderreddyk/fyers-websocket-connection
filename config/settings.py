import os
from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings

load_dotenv()


class Settings(BaseSettings):
    """Application configuration settings."""

    # Fyers API Credentials
    fyers_app_id: str = Field(default="", env="FYERS_APP_ID")
    fyers_secret_key: str = Field(default="", env="FYERS_SECRET_KEY")
    fyers_access_token: str = Field(default="", env="FYERS_ACCESS_TOKEN")

    # API Configuration
    fyers_base_url: str = Field(
        default="https://api-t1.fyers.in/api/v3",
        env="FYERS_BASE_URL"
    )
    fyers_ws_url: str = Field(
        default="wss://api-t1.fyers.in/socket/v3",
        env="FYERS_WS_URL"
    )

    # Scheduler Configuration
    fetch_interval_seconds: int = Field(default=300, env="FETCH_INTERVAL_SECONDS")

    # Symbols to track
    symbols: str = Field(default="", env="SYMBOLS")

    # Logging
    log_level: str = Field(default="INFO", env="LOG_LEVEL")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    def get_symbols_list(self) -> list[str]:
        """Parse symbols from comma-separated string."""
        if not self.symbols:
            return []
        return [s.strip() for s in self.symbols.split(",") if s.strip()]


settings = Settings()
