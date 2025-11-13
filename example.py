#!/usr/bin/env python3
"""
Example script demonstrating how to use the Fyers Option Chain Fetcher.
"""

import logging
from config.settings import settings
from src.option_chain import OptionChainFetcher
from src.scheduler import OptionChainScheduler
from src.data_processor import DataProcessor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


def example_1_fetch_once():
    """Example 1: Fetch option chain once for a symbol."""
    print("\n" + "="*70)
    print("Example 1: Fetch Option Chain Once")
    print("="*70 + "\n")

    # Initialize fetcher
    fetcher = OptionChainFetcher(settings.fyers_access_token)

    # Fetch option chain for a single symbol
    symbol = "NSE:NIFTY24JAN24"
    option_chain = fetcher.get_option_chain(symbol, strike_count=5)

    if option_chain:
        print(f"Successfully fetched option chain for {symbol}")
        print(f"Data keys: {list(option_chain.keys())}")
    else:
        print(f"Failed to fetch option chain for {symbol}")


def example_2_fetch_multiple():
    """Example 2: Fetch option chains for multiple symbols."""
    print("\n" + "="*70)
    print("Example 2: Fetch Option Chains for Multiple Symbols")
    print("="*70 + "\n")

    # Initialize fetcher
    fetcher = OptionChainFetcher(settings.fyers_access_token)

    # Fetch option chains for multiple symbols
    symbols = ["NSE:NIFTY24JAN24", "NSE:BANKNIFTY24JAN24"]
    results = fetcher.get_all_active_contracts(symbols, strike_count=5)

    for symbol, data in results.items():
        if data:
            print(f"✓ {symbol}: Data received")
        else:
            print(f"✗ {symbol}: No data")


def example_3_with_scheduler():
    """Example 3: Use scheduler to fetch data periodically."""
    print("\n" + "="*70)
    print("Example 3: Fetch Option Chains with Scheduler (30 seconds interval)")
    print("="*70 + "\n")

    # Initialize components
    fetcher = OptionChainFetcher(settings.fyers_access_token)
    processor = DataProcessor(save_to_file=False)

    # Create scheduler with custom callback
    def custom_callback(data):
        print(f"\n[Scheduled Fetch] Received data for {len(data)} symbols")
        processor.process_option_chain_data(data)

    scheduler = OptionChainScheduler(
        option_chain_fetcher=fetcher,
        interval_seconds=30,  # 30 seconds for demo
        on_data_callback=custom_callback
    )

    # Start scheduler
    symbols = ["NSE:NIFTY24JAN24"]
    scheduler.start(symbols=symbols, strike_count=5, run_immediately=True)

    print("Scheduler started. Will fetch data every 30 seconds.")
    print("Press Ctrl+C to stop...\n")

    try:
        import time
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping scheduler...")
        scheduler.stop()
        print("Scheduler stopped.")


def example_4_fetch_quotes():
    """Example 4: Fetch current quotes for symbols."""
    print("\n" + "="*70)
    print("Example 4: Fetch Current Quotes")
    print("="*70 + "\n")

    # Initialize fetcher
    fetcher = OptionChainFetcher(settings.fyers_access_token)

    # Fetch quotes
    symbols = ["NSE:NIFTY-INDEX", "NSE:BANKNIFTY-INDEX"]
    quotes = fetcher.get_quotes(symbols)

    if quotes:
        print("Successfully fetched quotes:")
        for quote in quotes:
            symbol = quote.get("n", "Unknown")
            ltp = quote.get("v", {}).get("lp", 0)
            print(f"  {symbol}: {ltp}")
    else:
        print("Failed to fetch quotes")


def example_5_custom_data_processing():
    """Example 5: Custom data processing."""
    print("\n" + "="*70)
    print("Example 5: Custom Data Processing")
    print("="*70 + "\n")

    # Initialize components
    fetcher = OptionChainFetcher(settings.fyers_access_token)

    # Fetch data
    symbols = ["NSE:NIFTY24JAN24"]
    results = fetcher.get_all_active_contracts(symbols, strike_count=3)

    # Custom processing
    for symbol, data in results.items():
        if data and "optionsChain" in data:
            options = data["optionsChain"]

            print(f"Symbol: {symbol}")
            print(f"Total Options: {len(options)}\n")

            # Analyze strike prices
            strikes = set()
            for option in options:
                if "strike_price" in option:
                    strikes.add(option["strike_price"])

            print(f"Unique Strike Prices: {sorted(strikes)}")

            # Count by option type
            calls = sum(1 for opt in options if opt.get("option_type") == "CE")
            puts = sum(1 for opt in options if opt.get("option_type") == "PE")

            print(f"Calls: {calls}")
            print(f"Puts: {puts}")


def main():
    """Run examples."""
    print("\n" + "="*70)
    print("Fyers Option Chain Fetcher - Examples")
    print("="*70)

    if not settings.fyers_access_token:
        print("\nERROR: FYERS_ACCESS_TOKEN not configured!")
        print("Please set it in .env file or environment variables.")
        return

    print("\nSelect an example to run:")
    print("1. Fetch option chain once")
    print("2. Fetch option chains for multiple symbols")
    print("3. Use scheduler (30 seconds interval)")
    print("4. Fetch current quotes")
    print("5. Custom data processing")
    print("0. Exit")

    try:
        choice = input("\nEnter your choice (0-5): ").strip()

        if choice == "1":
            example_1_fetch_once()
        elif choice == "2":
            example_2_fetch_multiple()
        elif choice == "3":
            example_3_with_scheduler()
        elif choice == "4":
            example_4_fetch_quotes()
        elif choice == "5":
            example_5_custom_data_processing()
        elif choice == "0":
            print("Exiting...")
        else:
            print("Invalid choice!")

    except KeyboardInterrupt:
        print("\n\nInterrupted by user.")
    except Exception as e:
        logger.error(f"Error running example: {str(e)}")


if __name__ == "__main__":
    main()
