#!/usr/bin/env python3
"""
Fyers WebSocket Connection - Main Entry Point

This application fetches option chain data from Fyers API at regular intervals
and optionally maintains a WebSocket connection for real-time market data.
"""

import sys
import logging
import signal
import time
from typing import Optional

from config.settings import settings
from src.option_chain import OptionChainFetcher
from src.scheduler import OptionChainScheduler
from src.data_processor import DataProcessor
from src.fyers_websocket import FyersWebSocketConnection


# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("fyers_websocket.log")
    ]
)

logger = logging.getLogger(__name__)


class FyersApplication:
    """Main application class for Fyers option chain fetching."""

    def __init__(self):
        """Initialize the application."""
        self.scheduler: Optional[OptionChainScheduler] = None
        self.ws_connection: Optional[FyersWebSocketConnection] = None
        self.data_processor: Optional[DataProcessor] = None
        self.running = False

    def validate_config(self) -> bool:
        """Validate required configuration.

        Returns:
            True if configuration is valid, False otherwise
        """
        if not settings.fyers_access_token:
            logger.error("FYERS_ACCESS_TOKEN is not set in environment variables")
            return False

        if not settings.symbols:
            logger.warning("No symbols configured in environment variables")
            logger.info("You can set symbols in .env file or pass them as arguments")

        return True

    def start_option_chain_scheduler(self, symbols: list[str], strike_count: int = 10):
        """Start the option chain scheduler.

        Args:
            symbols: List of symbols to fetch option chains for
            strike_count: Number of strikes above and below ATM
        """
        if not symbols:
            logger.warning("No symbols provided to scheduler")
            return

        # Initialize components
        option_chain_fetcher = OptionChainFetcher(settings.fyers_access_token)
        self.data_processor = DataProcessor(save_to_file=True, output_dir="data")

        # Create scheduler with data processor callback
        self.scheduler = OptionChainScheduler(
            option_chain_fetcher=option_chain_fetcher,
            interval_seconds=settings.fetch_interval_seconds,
            on_data_callback=self.data_processor.process_option_chain_data
        )

        # Start scheduler
        self.scheduler.start(
            symbols=symbols,
            strike_count=strike_count,
            run_immediately=True
        )

        next_run = self.scheduler.get_next_run_time()
        if next_run:
            logger.info(f"Next scheduled fetch: {next_run}")

    def start_websocket(self, symbols: list[str]):
        """Start WebSocket connection for real-time data.

        Args:
            symbols: List of symbols to subscribe to
        """
        if not symbols:
            logger.warning("No symbols provided for WebSocket")
            return

        self.data_processor = self.data_processor or DataProcessor()

        # Initialize WebSocket connection
        self.ws_connection = FyersWebSocketConnection(
            access_token=settings.fyers_access_token,
            on_message_callback=self.data_processor.process_websocket_message
        )

        logger.info("Starting WebSocket connection...")
        self.ws_connection.connect(symbols)

    def run(self, symbols: Optional[list[str]] = None, enable_websocket: bool = False):
        """Run the application.

        Args:
            symbols: Optional list of symbols (overrides config)
            enable_websocket: Whether to enable WebSocket connection
        """
        if not self.validate_config():
            logger.error("Configuration validation failed")
            return

        # Use provided symbols or fall back to config
        symbols_to_use = symbols or settings.get_symbols_list()

        if not symbols_to_use:
            logger.error("No symbols provided. Please configure symbols in .env or pass as arguments")
            return

        logger.info(f"Starting Fyers Application with {len(symbols_to_use)} symbols")
        logger.info(f"Symbols: {', '.join(symbols_to_use)}")
        logger.info(f"Fetch interval: {settings.fetch_interval_seconds} seconds")

        self.running = True

        # Start option chain scheduler
        self.start_option_chain_scheduler(symbols_to_use)

        # Optionally start WebSocket for real-time data
        if enable_websocket:
            logger.info("WebSocket is enabled but will run in separate mode")
            # Note: WebSocket blocks, so it should be run in a separate thread
            # or as a separate process if both scheduler and websocket are needed

        try:
            # Keep the application running
            logger.info("Application is running. Press Ctrl+C to stop.")
            while self.running:
                time.sleep(1)

        except KeyboardInterrupt:
            logger.info("Received interrupt signal. Shutting down...")
            self.shutdown()

    def shutdown(self):
        """Shutdown the application gracefully."""
        logger.info("Shutting down application...")
        self.running = False

        if self.scheduler:
            self.scheduler.stop()

        if self.ws_connection:
            self.ws_connection.disconnect()

        logger.info("Application shutdown complete")

    def handle_signal(self, signum, frame):
        """Handle system signals.

        Args:
            signum: Signal number
            frame: Current stack frame
        """
        logger.info(f"Received signal {signum}")
        self.shutdown()
        sys.exit(0)


def main():
    """Main entry point."""
    print("="*70)
    print("Fyers Option Chain Fetcher")
    print("="*70)
    print(f"Fetch interval: {settings.fetch_interval_seconds} seconds")
    print(f"Configured symbols: {len(settings.get_symbols_list())}")
    print("="*70)
    print()

    # Create application instance
    app = FyersApplication()

    # Register signal handlers
    signal.signal(signal.SIGINT, app.handle_signal)
    signal.signal(signal.SIGTERM, app.handle_signal)

    # Example: You can override symbols here
    # custom_symbols = ["NSE:NIFTY24JAN24", "NSE:BANKNIFTY24JAN24"]
    custom_symbols = None

    # Run the application
    app.run(symbols=custom_symbols, enable_websocket=False)


if __name__ == "__main__":
    main()
