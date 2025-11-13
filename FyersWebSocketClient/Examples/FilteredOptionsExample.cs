using FyersWebSocketClient;

namespace FyersWebSocketClient.Examples
{
    /// <summary>
    /// Example showing how to filter options by various criteria
    /// </summary>
    public class FilteredOptionsExample
    {
        public static async Task Main(string[] args)
        {
            try
            {
                Console.WriteLine("=== Fyers Options Data - Filtering Examples ===\n");

                var optionsFetcher = new ActiveOptionsData();

                // Example 1: Get options for specific strikes
                Console.WriteLine("Example 1: Getting NIFTY options for specific strikes...");
                var niftyOptions = await optionsFetcher.GetOptionsByUnderlyingAsync("NIFTY");

                // Filter for specific strikes (e.g., 24000 and 24100)
                var targetStrikes = new List<double> { 24000, 24100 };
                var filteredByStrike = niftyOptions
                    .Where(opt => opt.StrikePrice.HasValue &&
                                  targetStrikes.Contains(opt.StrikePrice.Value) &&
                                  opt.OptionType == "CE")
                    .ToList();

                Console.WriteLine($"Found {filteredByStrike.Count} CE options for strikes {string.Join(", ", targetStrikes)}");
                foreach (var option in filteredByStrike.Take(10))
                {
                    Console.WriteLine($"  {option.Symbol}: Strike {option.StrikePrice} Expiry: {option.Expiry}");
                }
                Console.WriteLine();

                // Example 2: Get options expiring in current week
                Console.WriteLine("Example 2: Getting current week expiry options...");
                var expiries = await optionsFetcher.GetOptionsExpiriesAsync("NIFTY");

                if (expiries.Any())
                {
                    // Get nearest expiry (typically current week)
                    var nearestExpiry = expiries.First();
                    var weeklyOptions = await optionsFetcher.GetOptionsByExpiryAsync(
                        expiryDate: nearestExpiry,
                        underlying: "NIFTY"
                    );

                    Console.WriteLine($"Found {weeklyOptions.Count} options expiring on {nearestExpiry}");

                    // Group by option type
                    var callOptions = weeklyOptions.Where(o => o.OptionType == "CE").ToList();
                    var putOptions = weeklyOptions.Where(o => o.OptionType == "PE").ToList();

                    Console.WriteLine($"  Call Options (CE): {callOptions.Count}");
                    Console.WriteLine($"  Put Options (PE): {putOptions.Count}\n");
                }

                // Example 3: Get ATM options (requires current spot price)
                Console.WriteLine("Example 3: Finding options around a specific price level...");
                var atmPrice = 24000.0; // Example ATM price
                var strikeRange = 200.0; // +/- range around ATM

                var atmOptions = niftyOptions
                    .Where(opt => opt.StrikePrice.HasValue &&
                                  Math.Abs(opt.StrikePrice.Value - atmPrice) <= strikeRange)
                    .OrderBy(opt => opt.StrikePrice)
                    .ToList();

                Console.WriteLine($"Found {atmOptions.Count} options within ±{strikeRange} of {atmPrice}");
                if (atmOptions.Any())
                {
                    Console.WriteLine("Options near ATM:");
                    foreach (var option in atmOptions.Take(20))
                    {
                        Console.WriteLine($"  {option.Symbol}: Strike {option.StrikePrice} {option.OptionType}");
                    }
                }
                Console.WriteLine();

                // Example 4: Group options by expiry date
                Console.WriteLine("Example 4: Grouping BANKNIFTY options by expiry date...");
                var bankNiftyOptions = await optionsFetcher.GetOptionsByUnderlyingAsync("BANKNIFTY");

                var groupedByExpiry = bankNiftyOptions
                    .GroupBy(opt => opt.Expiry)
                    .OrderBy(g => g.Key)
                    .ToList();

                Console.WriteLine($"BANKNIFTY options grouped by {groupedByExpiry.Count} expiry dates:");
                foreach (var group in groupedByExpiry.Take(5))
                {
                    var ceCount = group.Count(o => o.OptionType == "CE");
                    var peCount = group.Count(o => o.OptionType == "PE");
                    Console.WriteLine($"  {group.Key}: {group.Count()} options (CE: {ceCount}, PE: {peCount})");
                }
                Console.WriteLine();

                Console.WriteLine("=== Filtering examples completed successfully ===");
            }
            catch (InvalidOperationException ex)
            {
                Console.WriteLine($"Configuration error: {ex.Message}");
                Console.WriteLine("\nPlease configure FYERS_APP_ID and FYERS_ACCESS_TOKEN");
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Error: {ex.Message}");
            }
        }
    }
}
