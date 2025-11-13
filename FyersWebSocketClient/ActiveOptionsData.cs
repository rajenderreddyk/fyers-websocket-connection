using FyersWebSocketClient.Models;

namespace FyersWebSocketClient
{
    /// <summary>
    /// Class to fetch and manage active options data from Fyers API
    /// </summary>
    public class ActiveOptionsData
    {
        private readonly FyersClientWrapper _client;
        private List<SymbolData> _activeOptions;

        public ActiveOptionsData(FyersConfiguration? config = null)
        {
            _client = new FyersClientWrapper(config);
            _activeOptions = new List<SymbolData>();
        }

        /// <summary>
        /// Get all active options for a segment with optional filters
        /// </summary>
        /// <param name="segment">Market segment (NSE, BSE, MCX, etc.)</param>
        /// <param name="underlying">Filter by underlying symbol (e.g., 'NIFTY', 'BANKNIFTY')</param>
        /// <param name="expiryDate">Filter by expiry date (format: 'YYYYMMDD')</param>
        /// <returns>List of active options</returns>
        public async Task<List<SymbolData>> GetAllActiveOptionsAsync(
            string segment = "NSE",
            string? underlying = null,
            string? expiryDate = null)
        {
            Console.WriteLine($"Fetching active options for segment: {segment}");

            // Get master symbol data
            var symbols = await _client.GetMasterSymbolDataAsync(segment);

            if (!symbols.Any())
            {
                Console.WriteLine("No symbols found");
                return new List<SymbolData>();
            }

            // Filter for options only (CE or PE option types)
            var options = symbols.Where(s =>
                s.OptionType == "CE" || s.OptionType == "PE").ToList();
            Console.WriteLine($"Found {options.Count} total options");

            // Apply underlying filter
            if (!string.IsNullOrWhiteSpace(underlying))
            {
                options = options.Where(opt =>
                    opt.Symbol?.Contains(underlying, StringComparison.OrdinalIgnoreCase) == true ||
                    opt.Underlying?.Contains(underlying, StringComparison.OrdinalIgnoreCase) == true)
                    .ToList();
                Console.WriteLine($"After filtering by underlying '{underlying}': {options.Count} options");
            }

            // Apply expiry date filter
            if (!string.IsNullOrWhiteSpace(expiryDate))
            {
                options = options.Where(opt => opt.Expiry == expiryDate).ToList();
                Console.WriteLine($"After filtering by expiry '{expiryDate}': {options.Count} options");
            }

            // Filter for active options (not expired)
            var today = DateTime.Now.ToString("yyyyMMdd");
            var activeOptions = options.Where(opt =>
                string.Compare(opt.Expiry ?? "99999999", today) >= 0).ToList();

            Console.WriteLine($"Total active options: {activeOptions.Count}");
            _activeOptions = activeOptions;

            return activeOptions;
        }

        /// <summary>
        /// Get all active options for a specific underlying
        /// </summary>
        /// <param name="underlying">Underlying symbol (e.g., 'NIFTY', 'BANKNIFTY')</param>
        /// <param name="segment">Market segment</param>
        /// <returns>List of active options</returns>
        public async Task<List<SymbolData>> GetOptionsByUnderlyingAsync(
            string underlying,
            string segment = "NSE")
        {
            return await GetAllActiveOptionsAsync(segment, underlying);
        }

        /// <summary>
        /// Get all active options for a specific expiry date
        /// </summary>
        /// <param name="expiryDate">Expiry date (format: 'YYYYMMDD')</param>
        /// <param name="underlying">Optional filter by underlying symbol</param>
        /// <param name="segment">Market segment</param>
        /// <returns>List of active options</returns>
        public async Task<List<SymbolData>> GetOptionsByExpiryAsync(
            string expiryDate,
            string? underlying = null,
            string segment = "NSE")
        {
            return await GetAllActiveOptionsAsync(segment, underlying, expiryDate);
        }

        /// <summary>
        /// Get all available strike prices for an underlying
        /// </summary>
        /// <param name="underlying">Underlying symbol</param>
        /// <param name="optionType">Filter by option type ('CE' or 'PE')</param>
        /// <param name="segment">Market segment</param>
        /// <returns>Sorted list of unique strike prices</returns>
        public async Task<List<double>> GetOptionsStrikesAsync(
            string underlying,
            string? optionType = null,
            string segment = "NSE")
        {
            var options = await GetOptionsByUnderlyingAsync(underlying, segment);

            if (!string.IsNullOrWhiteSpace(optionType))
            {
                options = options.Where(opt =>
                    opt.OptionType?.Equals(optionType, StringComparison.OrdinalIgnoreCase) == true)
                    .ToList();
            }

            var strikes = options
                .Where(opt => opt.StrikePrice.HasValue)
                .Select(opt => opt.StrikePrice!.Value)
                .Distinct()
                .OrderBy(s => s)
                .ToList();

            return strikes;
        }

        /// <summary>
        /// Get all available expiry dates for an underlying
        /// </summary>
        /// <param name="underlying">Underlying symbol</param>
        /// <param name="segment">Market segment</param>
        /// <returns>Sorted list of expiry dates</returns>
        public async Task<List<string>> GetOptionsExpiriesAsync(
            string underlying,
            string segment = "NSE")
        {
            var options = await GetOptionsByUnderlyingAsync(underlying, segment);

            var expiries = options
                .Where(opt => !string.IsNullOrWhiteSpace(opt.Expiry))
                .Select(opt => opt.Expiry!)
                .Distinct()
                .OrderBy(e => e)
                .ToList();

            return expiries;
        }

        /// <summary>
        /// Get option chain data for an underlying
        /// </summary>
        /// <param name="underlying">Underlying symbol</param>
        /// <param name="strikeRange">Number of strikes on each side of ATM</param>
        /// <returns>Option chain data</returns>
        public async Task<object?> GetOptionChainDataAsync(
            string underlying,
            int strikeRange = 10)
        {
            return await _client.GetOptionChainAsync(underlying, strikeRange);
        }

        /// <summary>
        /// Get the currently cached active options
        /// </summary>
        /// <returns>List of active options</returns>
        public List<SymbolData> GetCachedActiveOptions()
        {
            return _activeOptions;
        }
    }
}
