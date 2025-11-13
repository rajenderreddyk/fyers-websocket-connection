using Newtonsoft.Json;
using FyersWebSocketClient.Models;

namespace FyersWebSocketClient
{
    /// <summary>
    /// Wrapper class for Fyers API client operations
    /// This class wraps the official fyers-api-v3 SDK
    /// </summary>
    public class FyersClientWrapper
    {
        private readonly FyersConfiguration _config;
        private readonly HttpClient _httpClient;

        public FyersClientWrapper(FyersConfiguration? config = null)
        {
            _config = config ?? FyersConfiguration.LoadConfiguration();
            _config.Validate();

            _httpClient = new HttpClient();
            _httpClient.DefaultRequestHeaders.Add("Authorization", $"{_config.AppId}:{_config.AccessToken}");
        }

        /// <summary>
        /// Get master symbol data for a segment
        /// </summary>
        /// <param name="segment">Market segment (NSE, BSE, MCX, etc.)</param>
        /// <returns>List of symbol data</returns>
        public async Task<List<SymbolData>> GetMasterSymbolDataAsync(string segment = "NSE")
        {
            try
            {
                var url = $"{_config.BaseUrl}/data/master-symbols/{segment}";
                var response = await _httpClient.GetAsync(url);
                response.EnsureSuccessStatusCode();

                var content = await response.Content.ReadAsStringAsync();
                var apiResponse = JsonConvert.DeserializeObject<FyersApiResponse<List<SymbolData>>>(content);

                if (apiResponse?.Status == "ok" && apiResponse.Data != null)
                {
                    return apiResponse.Data;
                }

                Console.WriteLine($"Error fetching master symbols: {apiResponse?.Message}");
                return new List<SymbolData>();
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Exception fetching master symbols: {ex.Message}");
                return new List<SymbolData>();
            }
        }

        /// <summary>
        /// Get quotes for multiple symbols
        /// </summary>
        /// <param name="symbols">List of symbol strings</param>
        /// <returns>Quote data</returns>
        public async Task<List<QuoteData>> GetQuotesAsync(List<string> symbols)
        {
            try
            {
                var url = $"{_config.BaseUrl}/data/quotes?symbols={string.Join(",", symbols)}";
                var response = await _httpClient.GetAsync(url);
                response.EnsureSuccessStatusCode();

                var content = await response.Content.ReadAsStringAsync();
                var apiResponse = JsonConvert.DeserializeObject<FyersApiResponse<Dictionary<string, QuoteData>>>(content);

                if (apiResponse?.Status == "ok" && apiResponse.Data != null)
                {
                    return apiResponse.Data.Values.ToList();
                }

                return new List<QuoteData>();
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Exception fetching quotes: {ex.Message}");
                return new List<QuoteData>();
            }
        }

        /// <summary>
        /// Search for symbols
        /// </summary>
        /// <param name="query">Search query string</param>
        /// <returns>List of matching symbols</returns>
        public async Task<List<SymbolData>> SearchSymbolsAsync(string query)
        {
            try
            {
                var url = $"{_config.BaseUrl}/data/search?q={Uri.EscapeDataString(query)}";
                var response = await _httpClient.GetAsync(url);
                response.EnsureSuccessStatusCode();

                var content = await response.Content.ReadAsStringAsync();
                var apiResponse = JsonConvert.DeserializeObject<FyersApiResponse<List<SymbolData>>>(content);

                if (apiResponse?.Status == "ok" && apiResponse.Data != null)
                {
                    return apiResponse.Data;
                }

                return new List<SymbolData>();
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Exception searching symbols: {ex.Message}");
                return new List<SymbolData>();
            }
        }

        /// <summary>
        /// Get option chain for a symbol
        /// </summary>
        /// <param name="symbol">Underlying symbol (e.g., 'NIFTY', 'BANKNIFTY')</param>
        /// <param name="strikeRange">Number of strikes to fetch on each side</param>
        /// <returns>Option chain data</returns>
        public async Task<object?> GetOptionChainAsync(string symbol, int strikeRange = 10)
        {
            try
            {
                var url = $"{_config.BaseUrl}/data/optionchain?symbol={symbol}&strikecount={strikeRange}";
                var response = await _httpClient.GetAsync(url);
                response.EnsureSuccessStatusCode();

                var content = await response.Content.ReadAsStringAsync();
                return JsonConvert.DeserializeObject(content);
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Exception fetching option chain: {ex.Message}");
                return null;
            }
        }
    }
}
