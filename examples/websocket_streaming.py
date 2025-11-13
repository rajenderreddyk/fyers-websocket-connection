"""
WebSocket streaming examples for real-time options data
"""
import sys
import os
import time
import signal

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from get_active_options import ActiveOptionsData
import config


# Global flag for graceful shutdown
running = True


def signal_handler(sig, frame):
    """Handle Ctrl+C for graceful shutdown"""
    global running
    print("\n\nShutting down gracefully...")
    running = False


def example_1_basic_streaming():
    """Example 1: Basic WebSocket streaming"""
    print("\n" + "="*60)
    print("Example 1: Basic WebSocket streaming")
    print("="*60)

    options_fetcher = ActiveOptionsData()

    # Get first 3 NIFTY options
    nifty_options = options_fetcher.get_options_by_underlying('NIFTY')
    symbols = [opt['symbol'] for opt in nifty_options[:3]]

    print(f"\nStreaming data for: {symbols}")

    # Define callback
    def on_data(data):
        print(f"Received: {data}")

    def on_error(error):
        print(f"Error: {error}")

    # Start streaming
    options_fetcher.stream_options_data(
        symbols=symbols,
        callback=on_data,
        error_callback=on_error
    )

    # Stream for 30 seconds
    print("\nStreaming for 30 seconds (Press Ctrl+C to stop)...")
    start_time = time.time()

    global running
    while running and (time.time() - start_time) < 30:
        time.sleep(0.1)

    # Stop streaming
    options_fetcher.stop_streaming()
    print("\nStreaming stopped")


def example_2_monitor_strikes():
    """Example 2: Monitor specific strike prices"""
    print("\n" + "="*60)
    print("Example 2: Monitor specific strike prices")
    print("="*60)

    options_fetcher = ActiveOptionsData()

    # Get NIFTY options
    nifty_options = options_fetcher.get_options_by_underlying('NIFTY')

    # Get available strikes
    strikes = options_fetcher.get_options_strikes('NIFTY')

    # Select middle strikes (ATM region)
    mid_index = len(strikes) // 2
    target_strikes = strikes[mid_index-2:mid_index+3]  # 5 strikes around ATM

    print(f"\nMonitoring strikes: {target_strikes}")

    # Filter options for these strikes (both CE and PE)
    filtered_options = [
        opt for opt in nifty_options
        if opt['strike_price'] in target_strikes
    ]

    symbols = [opt['symbol'] for opt in filtered_options[:10]]  # Limit to 10
    print(f"\nStreaming {len(symbols)} options")

    # Data tracking
    data_count = {'total': 0}

    def on_data(data):
        data_count['total'] += 1
        symbol = data.get('symbol', 'Unknown')
        ltp = data.get('ltp', 'N/A')
        print(f"[{data_count['total']}] {symbol}: LTP = {ltp}")

    # Start streaming
    options_fetcher.stream_options_data(symbols=symbols, callback=on_data)

    # Stream for 30 seconds
    print("\nStreaming for 30 seconds (Press Ctrl+C to stop)...")
    start_time = time.time()

    global running
    while running and (time.time() - start_time) < 30:
        time.sleep(0.1)

    # Stop and show summary
    options_fetcher.stop_streaming()
    print(f"\nTotal updates received: {data_count['total']}")


def example_3_multiple_underlyings():
    """Example 3: Stream multiple underlyings simultaneously"""
    print("\n" + "="*60)
    print("Example 3: Stream multiple underlyings")
    print("="*60)

    options_fetcher = ActiveOptionsData()

    # Get options for multiple underlyings
    nifty_options = options_fetcher.get_options_by_underlying('NIFTY')
    banknifty_options = options_fetcher.get_options_by_underlying('BANKNIFTY')

    # Take 3 from each
    nifty_symbols = [opt['symbol'] for opt in nifty_options[:3]]
    banknifty_symbols = [opt['symbol'] for opt in banknifty_options[:3]]

    all_symbols = nifty_symbols + banknifty_symbols

    print(f"\nStreaming {len(all_symbols)} options:")
    print(f"NIFTY: {nifty_symbols}")
    print(f"BANKNIFTY: {banknifty_symbols}")

    # Track updates per underlying
    updates = {'NIFTY': 0, 'BANKNIFTY': 0, 'OTHER': 0}

    def on_data(data):
        symbol = data.get('symbol', '')
        if 'NIFTY' in symbol and 'BANK' not in symbol:
            updates['NIFTY'] += 1
            print(f"[NIFTY] {symbol}: {data.get('ltp', 'N/A')}")
        elif 'BANKNIFTY' in symbol:
            updates['BANKNIFTY'] += 1
            print(f"[BANKNIFTY] {symbol}: {data.get('ltp', 'N/A')}")
        else:
            updates['OTHER'] += 1

    # Start streaming
    options_fetcher.stream_options_data(symbols=all_symbols, callback=on_data)

    # Stream for 30 seconds
    print("\nStreaming for 30 seconds (Press Ctrl+C to stop)...")
    start_time = time.time()

    global running
    while running and (time.time() - start_time) < 30:
        time.sleep(0.1)

    # Stop and show summary
    options_fetcher.stop_streaming()
    print(f"\nUpdates summary:")
    print(f"NIFTY: {updates['NIFTY']}")
    print(f"BANKNIFTY: {updates['BANKNIFTY']}")
    print(f"OTHER: {updates['OTHER']}")


def main():
    """Run streaming examples"""
    global running

    # Set up signal handler for Ctrl+C
    signal.signal(signal.SIGINT, signal_handler)

    try:
        # Validate configuration
        config.validate_config()

        print("\n" + "="*60)
        print("Fyers WebSocket Streaming Examples")
        print("="*60)
        print("\nNote: These examples require active market hours")
        print("      Press Ctrl+C at any time to stop")

        # Run examples
        example_1_basic_streaming()

        if running:
            print("\n\nStarting next example in 3 seconds...")
            time.sleep(3)
            example_2_monitor_strikes()

        if running:
            print("\n\nStarting next example in 3 seconds...")
            time.sleep(3)
            example_3_multiple_underlyings()

        print("\n" + "="*60)
        print("All streaming examples completed!")
        print("="*60)

    except ValueError as e:
        print(f"\n❌ Configuration error: {e}")
        print("\nPlease ensure:")
        print("1. You have created a .env file")
        print("2. FYERS_APP_ID and FYERS_ACCESS_TOKEN are set")
        print("3. Your access token is valid")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        raise


if __name__ == '__main__':
    main()
