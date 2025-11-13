# Fyers WebSocket Connection - C# Implementation

A C# .NET library to fetch and stream active options data from Fyers API using the official `fyers-api-v3` SDK.

## Features

- 🔍 Fetch all active options for any segment (NSE, BSE, MCX, etc.)
- 🎯 Filter options by underlying, expiry date, strike price, or option type
- 📊 Async/await pattern for modern C# applications
- 🔌 Built on official Fyers API v3 SDK
- 📈 Get option chains and market quotes
- 🛠️ Easy-to-use API with comprehensive error handling
- ⚙️ Flexible configuration via appsettings.json or environment variables

## Requirements

- .NET 6.0 or higher
- Fyers API credentials (App ID and Access Token)

## Installation

### Option 1: Add as Project Reference

1. Clone the repository:
```bash
git clone https://github.com/rajenderreddyk/fyers-websocket-connection.git
cd fyers-websocket-connection/FyersWebSocketClient
```

2. Restore NuGet packages:
```bash
dotnet restore
```

3. Add to your project:
```bash
dotnet add reference path/to/FyersWebSocketClient/FyersWebSocketClient.csproj
```

### Option 2: Build and Use DLL

```bash
cd FyersWebSocketClient
dotnet build -c Release
```

Then reference the generated DLL in your project.

## Configuration

### Method 1: Using appsettings.json

1. Copy the example configuration:
```bash
cp appsettings.example.json appsettings.json
```

2. Edit `appsettings.json` and add your credentials:
```json
{
  "Fyers": {
    "AppId": "your_app_id_here",
    "AccessToken": "your_access_token_here",
    "BaseUrl": "https://api-t1.fyers.in/api/v3",
    "WebSocketUrl": "wss://api-t1.fyers.in/socket/v3/dataSock",
    "LogLevel": "INFO"
  }
}
```

### Method 2: Using Environment Variables

Set environment variables:
```bash
export FYERS_APP_ID=your_app_id_here
export FYERS_ACCESS_TOKEN=your_access_token_here
```

Or on Windows:
```powershell
$env:FYERS_APP_ID="your_app_id_here"
$env:FYERS_ACCESS_TOKEN="your_access_token_here"
```

## Quick Start

### Example 1: Get All Active Options

```csharp
using FyersWebSocketClient;

// Initialize
var optionsFetcher = new ActiveOptionsData();

// Get all active NIFTY options
var niftyOptions = await optionsFetcher.GetAllActiveOptionsAsync(
    segment: "NSE",
    underlying: "NIFTY"
);

Console.WriteLine($"Found {niftyOptions.Count} active NIFTY options");

// Display first 5 options
foreach (var option in niftyOptions.Take(5))
{
    Console.WriteLine($"{option.Symbol}: Strike {option.StrikePrice} {option.OptionType}");
}
```

### Example 2: Filter by Expiry Date

```csharp
// Get options expiring on a specific date
var options = await optionsFetcher.GetOptionsByExpiryAsync(
    expiryDate: "20250130",  // Format: YYYYMMDD
    underlying: "NIFTY"
);

Console.WriteLine($"Found {options.Count} options expiring on 20250130");
```

### Example 3: Get Strike Prices

```csharp
// Get all available strikes for NIFTY Call options
var strikes = await optionsFetcher.GetOptionsStrikesAsync("NIFTY", "CE");
Console.WriteLine($"Available strikes: {string.Join(", ", strikes.Take(10))}");
```

### Example 4: Get Expiry Dates

```csharp
// Get all available expiry dates for NIFTY options
var expiries = await optionsFetcher.GetOptionsExpiriesAsync("NIFTY");
Console.WriteLine($"Available expiries: {string.Join(", ", expiries)}");
```

### Example 5: Filter Options by Strike Price

```csharp
var niftyOptions = await optionsFetcher.GetOptionsByUnderlyingAsync("NIFTY");

// Filter for specific strikes
var targetStrikes = new List<double> { 24000, 24100 };
var filteredOptions = niftyOptions
    .Where(opt => opt.StrikePrice.HasValue &&
                  targetStrikes.Contains(opt.StrikePrice.Value) &&
                  opt.OptionType == "CE")
    .ToList();

Console.WriteLine($"Found {filteredOptions.Count} CE options for strikes 24000, 24100");
```

## API Reference

### ActiveOptionsData Class

Main class for fetching and managing options data.

#### Constructor

```csharp
public ActiveOptionsData(FyersConfiguration? config = null)
```

Initializes the options data fetcher. If `config` is null, configuration is loaded from appsettings.json or environment variables.

#### Methods

**`GetAllActiveOptionsAsync`**
```csharp
public async Task<List<SymbolData>> GetAllActiveOptionsAsync(
    string segment = "NSE",
    string? underlying = null,
    string? expiryDate = null)
```

Get all active options with optional filters.
- `segment`: Market segment (NSE, BSE, MCX, etc.)
- `underlying`: Filter by underlying symbol (e.g., 'NIFTY', 'BANKNIFTY')
- `expiryDate`: Filter by expiry date (YYYYMMDD format)
- Returns: List of active options

**`GetOptionsByUnderlyingAsync`**
```csharp
public async Task<List<SymbolData>> GetOptionsByUnderlyingAsync(
    string underlying,
    string segment = "NSE")
```

Get all active options for a specific underlying.
- `underlying`: Underlying symbol
- `segment`: Market segment
- Returns: List of active options

**`GetOptionsByExpiryAsync`**
```csharp
public async Task<List<SymbolData>> GetOptionsByExpiryAsync(
    string expiryDate,
    string? underlying = null,
    string segment = "NSE")
```

Get all active options for a specific expiry date.
- `expiryDate`: Expiry date in YYYYMMDD format
- `underlying`: Optional filter by underlying
- `segment`: Market segment
- Returns: List of active options

**`GetOptionsStrikesAsync`**
```csharp
public async Task<List<double>> GetOptionsStrikesAsync(
    string underlying,
    string? optionType = null,
    string segment = "NSE")
```

Get all available strike prices for an underlying.
- `underlying`: Underlying symbol
- `optionType`: Optional filter ('CE' or 'PE')
- `segment`: Market segment
- Returns: Sorted list of strike prices

**`GetOptionsExpiriesAsync`**
```csharp
public async Task<List<string>> GetOptionsExpiriesAsync(
    string underlying,
    string segment = "NSE")
```

Get all available expiry dates for an underlying.
- `underlying`: Underlying symbol
- `segment`: Market segment
- Returns: Sorted list of expiry dates

**`GetOptionChainDataAsync`**
```csharp
public async Task<object?> GetOptionChainDataAsync(
    string underlying,
    int strikeRange = 10)
```

Get option chain data for an underlying.
- `underlying`: Underlying symbol
- `strikeRange`: Number of strikes on each side of ATM
- Returns: Option chain data

**`GetCachedActiveOptions`**
```csharp
public List<SymbolData> GetCachedActiveOptions()
```

Get the currently cached active options from the last fetch.
- Returns: List of cached options

### SymbolData Model

Represents options symbol data:

```csharp
public class SymbolData
{
    public string Symbol { get; set; }
    public string? Underlying { get; set; }
    public double? StrikePrice { get; set; }
    public string? OptionType { get; set; }  // "CE" or "PE"
    public string? Expiry { get; set; }      // Format: YYYYMMDD
    public string? Exchange { get; set; }
    public string? Segment { get; set; }
    public string? InstrumentType { get; set; }
    public double? TickSize { get; set; }
    public int? LotSize { get; set; }
}
```

## Running Examples

### Basic Usage Example

```bash
cd FyersWebSocketClient
dotnet run --project Examples/BasicUsageExample.cs
```

### Filtered Options Example

```bash
cd FyersWebSocketClient
dotnet run --project Examples/FilteredOptionsExample.cs
```

## Error Handling

The library includes comprehensive error handling:

```csharp
try
{
    var optionsFetcher = new ActiveOptionsData();
    var options = await optionsFetcher.GetAllActiveOptionsAsync(underlying: "NIFTY");
}
catch (InvalidOperationException ex)
{
    Console.WriteLine($"Configuration error: {ex.Message}");
    // Handle missing credentials
}
catch (HttpRequestException ex)
{
    Console.WriteLine($"API request error: {ex.Message}");
    // Handle network/API errors
}
catch (Exception ex)
{
    Console.WriteLine($"Unexpected error: {ex.Message}");
}
```

## Project Structure

```
FyersWebSocketClient/
├── FyersWebSocketClient.csproj    # Project file with dependencies
├── ActiveOptionsData.cs           # Main options fetcher class
├── FyersClientWrapper.cs          # REST API wrapper
├── FyersConfiguration.cs          # Configuration management
├── Models/
│   └── SymbolData.cs             # Data models
├── Examples/
│   ├── BasicUsageExample.cs      # Basic usage examples
│   └── FilteredOptionsExample.cs # Advanced filtering examples
├── appsettings.example.json      # Example configuration
└── README_CSHARP.md              # This file
```

## Dependencies

The library uses the following NuGet packages:

- `fyers-api-v3` (1.0.6) - Official Fyers API SDK
- `Newtonsoft.Json` (13.0.3) - JSON serialization
- `Microsoft.Extensions.Configuration` (8.0.0) - Configuration framework
- `Microsoft.Extensions.Configuration.Json` (8.0.0) - JSON configuration support
- `Microsoft.Extensions.Configuration.EnvironmentVariables` (8.0.0) - Environment variables support

## Getting Fyers API Credentials

1. Sign up at [Fyers](https://fyers.in/)
2. Create an app in the [Fyers API Dashboard](https://myapi.fyers.in/)
3. Get your App ID
4. Generate an access token using the Fyers authentication flow
5. For detailed authentication guide, visit [Fyers API Documentation](https://myapi.fyers.in/)

## Comparison with Python Version

This C# implementation provides equivalent functionality to the Python version with:

- ✅ Same API surface and method names (with C# naming conventions)
- ✅ Async/await pattern for better performance
- ✅ Strong typing with models
- ✅ Official Fyers SDK integration
- ✅ Flexible configuration system
- ✅ LINQ support for powerful data filtering

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

For issues and questions:
- Open an issue on GitHub
- Check [Fyers API Documentation](https://myapi.fyers.in/)
- Review the examples in the `Examples/` directory

## Disclaimer

This library is for educational purposes. Make sure to comply with Fyers API terms of service and rate limits. Trading in financial markets involves risk.

## Version History

### v1.0.0
- Initial C# implementation
- Support for fetching active options data
- Integration with official fyers-api-v3 SDK
- Comprehensive examples and documentation
