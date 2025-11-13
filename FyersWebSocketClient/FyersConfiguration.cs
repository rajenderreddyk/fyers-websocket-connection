using Microsoft.Extensions.Configuration;

namespace FyersWebSocketClient
{
    /// <summary>
    /// Configuration settings for Fyers API
    /// </summary>
    public class FyersConfiguration
    {
        public string AppId { get; set; } = string.Empty;
        public string AccessToken { get; set; } = string.Empty;
        public string BaseUrl { get; set; } = "https://api-t1.fyers.in/api/v3";
        public string WebSocketUrl { get; set; } = "wss://api-t1.fyers.in/socket/v3/dataSock";
        public string LogLevel { get; set; } = "INFO";

        /// <summary>
        /// Load configuration from appsettings.json and environment variables
        /// </summary>
        /// <returns>FyersConfiguration instance</returns>
        public static FyersConfiguration LoadConfiguration()
        {
            var configuration = new ConfigurationBuilder()
                .SetBasePath(Directory.GetCurrentDirectory())
                .AddJsonFile("appsettings.json", optional: true, reloadOnChange: true)
                .AddEnvironmentVariables()
                .Build();

            var fyersConfig = new FyersConfiguration();

            // Try to get from Fyers section in appsettings.json
            var fyersSection = configuration.GetSection("Fyers");
            if (fyersSection.Exists())
            {
                fyersConfig.AppId = fyersSection["AppId"] ?? string.Empty;
                fyersConfig.AccessToken = fyersSection["AccessToken"] ?? string.Empty;
                fyersConfig.BaseUrl = fyersSection["BaseUrl"] ?? fyersConfig.BaseUrl;
                fyersConfig.WebSocketUrl = fyersSection["WebSocketUrl"] ?? fyersConfig.WebSocketUrl;
                fyersConfig.LogLevel = fyersSection["LogLevel"] ?? fyersConfig.LogLevel;
            }

            // Override with environment variables if present
            fyersConfig.AppId = Environment.GetEnvironmentVariable("FYERS_APP_ID") ?? fyersConfig.AppId;
            fyersConfig.AccessToken = Environment.GetEnvironmentVariable("FYERS_ACCESS_TOKEN") ?? fyersConfig.AccessToken;
            fyersConfig.BaseUrl = Environment.GetEnvironmentVariable("FYERS_BASE_URL") ?? fyersConfig.BaseUrl;
            fyersConfig.WebSocketUrl = Environment.GetEnvironmentVariable("FYERS_WEBSOCKET_URL") ?? fyersConfig.WebSocketUrl;
            fyersConfig.LogLevel = Environment.GetEnvironmentVariable("LOG_LEVEL") ?? fyersConfig.LogLevel;

            return fyersConfig;
        }

        /// <summary>
        /// Validate that required configuration is present
        /// </summary>
        public void Validate()
        {
            if (string.IsNullOrWhiteSpace(AppId))
            {
                throw new InvalidOperationException("FYERS_APP_ID is not set in configuration or environment variables");
            }

            if (string.IsNullOrWhiteSpace(AccessToken))
            {
                throw new InvalidOperationException("FYERS_ACCESS_TOKEN is not set in configuration or environment variables");
            }
        }

        /// <summary>
        /// Get full client ID (AppId:AccessToken format for Fyers API)
        /// </summary>
        public string GetClientId()
        {
            return $"{AppId}:{AccessToken}";
        }
    }
}
