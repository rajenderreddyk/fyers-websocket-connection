using FyersWebSocketClient;

namespace FyersWebSocketClient.Examples
{
    /// <summary>
    /// Basic usage example for Fyers WebSocket Client
    /// </summary>
    public class BasicUsageExample
    {
        public static async Task Main(string[] args)
        {
            try
            {
                Console.WriteLine("=== Fyers Active Options Data - Basic Usage Example ===\n");

                // Initialize the active options data fetcher
                var optionsFetcher = new ActiveOptionsData();

                // Example 1: Get all active NIFTY options
                Console.WriteLine("Example 1: Getting all active NIFTY options...");
                var niftyOptions = await optionsFetcher.GetAllActiveOptionsAsync(
                    segment: "NSE",
                    underlying: "NIFTY"
                );
                Console.WriteLine($"Found {niftyOptions.Count} active NIFTY options\n");

                // Display first 5 options
                if (niftyOptions.Any())
                {
                    Console.WriteLine("First 5 NIFTY options:");
                    foreach (var option in niftyOptions.Take(5))
                    {
                        Console.WriteLine($"  {option.Symbol}: Strike {option.StrikePrice} {option.OptionType} Expiry: {option.Expiry}");
                    }
                    Console.WriteLine();
                }

                // Example 2: Get available strike prices
                Console.WriteLine("Example 2: Getting NIFTY CE strike prices...");
                var strikes = await optionsFetcher.GetOptionsStrikesAsync("NIFTY", "CE");
                Console.WriteLine($"Found {strikes.Count} unique strike prices");
                if (strikes.Any())
                {
                    Console.WriteLine($"Strike range: {strikes.First()} to {strikes.Last()}");
                    Console.WriteLine($"First 10 strikes: {string.Join(", ", strikes.Take(10))}\n");
                }

                // Example 3: Get available expiry dates
                Console.WriteLine("Example 3: Getting NIFTY expiry dates...");
                var expiries = await optionsFetcher.GetOptionsExpiriesAsync("NIFTY");
                Console.WriteLine($"Found {expiries.Count} expiry dates");
                if (expiries.Any())
                {
                    Console.WriteLine($"Available expiries: {string.Join(", ", expiries.Take(5))}\n");
                }

                // Example 4: Get options by specific expiry
                if (expiries.Any())
                {
                    var firstExpiry = expiries.First();
                    Console.WriteLine($"Example 4: Getting options for expiry {firstExpiry}...");
                    var expiryOptions = await optionsFetcher.GetOptionsByExpiryAsync(
                        expiryDate: firstExpiry,
                        underlying: "NIFTY"
                    );
                    Console.WriteLine($"Found {expiryOptions.Count} options for expiry {firstExpiry}\n");
                }

                // Example 5: Get BANKNIFTY options
                Console.WriteLine("Example 5: Getting all active BANKNIFTY options...");
                var bankNiftyOptions = await optionsFetcher.GetAllActiveOptionsAsync(
                    segment: "NSE",
                    underlying: "BANKNIFTY"
                );
                Console.WriteLine($"Found {bankNiftyOptions.Count} active BANKNIFTY options\n");

                Console.WriteLine("=== Examples completed successfully ===");
            }
            catch (InvalidOperationException ex)
            {
                Console.WriteLine($"Configuration error: {ex.Message}");
                Console.WriteLine("\nPlease set up your appsettings.json or environment variables with:");
                Console.WriteLine("  FYERS_APP_ID=your_app_id");
                Console.WriteLine("  FYERS_ACCESS_TOKEN=your_access_token");
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Error: {ex.Message}");
                Console.WriteLine($"Stack trace: {ex.StackTrace}");
            }
        }
    }
}
