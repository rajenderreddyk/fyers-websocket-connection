"""
Basic usage examples for fetching active options data
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from get_active_options import ActiveOptionsData
import config


def example_1_get_all_nifty_options():
    """Example 1: Get all active NIFTY options"""
    print("\n" + "="*60)
    print("Example 1: Get all active NIFTY options")
    print("="*60)

    options_fetcher = ActiveOptionsData()
    nifty_options = options_fetcher.get_all_active_options(
        segment='NSE',
        underlying='NIFTY'
    )

    print(f"\nFound {len(nifty_options)} active NIFTY options")

    # Display first 5 options
    print("\nFirst 5 options:")
    for i, option in enumerate(nifty_options[:5], 1):
        print(f"{i}. {option.get('symbol', 'N/A')}")
        print(f"   Strike: {option.get('strike_price', 'N/A')}")
        print(f"   Type: {option.get('option_type', 'N/A')}")
        print(f"   Expiry: {option.get('expiry', 'N/A')}")


def example_2_get_banknifty_options():
    """Example 2: Get all active BANKNIFTY options"""
    print("\n" + "="*60)
    print("Example 2: Get all active BANKNIFTY options")
    print("="*60)

    options_fetcher = ActiveOptionsData()
    banknifty_options = options_fetcher.get_all_active_options(
        segment='NSE',
        underlying='BANKNIFTY'
    )

    print(f"\nFound {len(banknifty_options)} active BANKNIFTY options")


def example_3_get_strikes():
    """Example 3: Get all available strike prices"""
    print("\n" + "="*60)
    print("Example 3: Get all available strike prices")
    print("="*60)

    options_fetcher = ActiveOptionsData()

    # Get NIFTY CE strikes
    ce_strikes = options_fetcher.get_options_strikes('NIFTY', 'CE')
    print(f"\nNIFTY CE strikes (total: {len(ce_strikes)})")
    print(f"First 10: {ce_strikes[:10]}")

    # Get NIFTY PE strikes
    pe_strikes = options_fetcher.get_options_strikes('NIFTY', 'PE')
    print(f"\nNIFTY PE strikes (total: {len(pe_strikes)})")
    print(f"First 10: {pe_strikes[:10]}")


def example_4_get_expiries():
    """Example 4: Get all available expiry dates"""
    print("\n" + "="*60)
    print("Example 4: Get all available expiry dates")
    print("="*60)

    options_fetcher = ActiveOptionsData()

    # Get NIFTY expiries
    nifty_expiries = options_fetcher.get_options_expiries('NIFTY')
    print(f"\nNIFTY expiries: {nifty_expiries}")

    # Get BANKNIFTY expiries
    banknifty_expiries = options_fetcher.get_options_expiries('BANKNIFTY')
    print(f"\nBANKNIFTY expiries: {banknifty_expiries}")


def example_5_convert_to_dataframe():
    """Example 5: Convert options to DataFrame"""
    print("\n" + "="*60)
    print("Example 5: Convert options to DataFrame")
    print("="*60)

    options_fetcher = ActiveOptionsData()
    nifty_options = options_fetcher.get_all_active_options(underlying='NIFTY')

    # Convert to DataFrame
    df = options_fetcher.to_dataframe(nifty_options)

    print(f"\nDataFrame shape: {df.shape}")
    print("\nFirst 10 rows:")
    print(df.head(10))

    print("\nOptions by type:")
    print(df['option_type'].value_counts())


def example_6_filter_by_expiry():
    """Example 6: Filter options by expiry date"""
    print("\n" + "="*60)
    print("Example 6: Filter options by expiry date")
    print("="*60)

    options_fetcher = ActiveOptionsData()

    # First get available expiries
    expiries = options_fetcher.get_options_expiries('NIFTY')

    if expiries:
        # Get options for the nearest expiry
        nearest_expiry = expiries[0]
        print(f"\nFetching options for expiry: {nearest_expiry}")

        options = options_fetcher.get_options_by_expiry(
            expiry_date=nearest_expiry,
            underlying='NIFTY'
        )

        print(f"Found {len(options)} options expiring on {nearest_expiry}")

        # Convert to DataFrame for analysis
        df = options_fetcher.to_dataframe(options)
        print("\nOptions summary:")
        print(df.groupby('option_type').size())


def main():
    """Run all examples"""
    try:
        # Validate configuration
        config.validate_config()

        print("\n" + "="*60)
        print("Fyers Active Options Data - Basic Usage Examples")
        print("="*60)

        # Run examples
        example_1_get_all_nifty_options()
        example_2_get_banknifty_options()
        example_3_get_strikes()
        example_4_get_expiries()
        example_5_convert_to_dataframe()
        example_6_filter_by_expiry()

        print("\n" + "="*60)
        print("All examples completed successfully!")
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
