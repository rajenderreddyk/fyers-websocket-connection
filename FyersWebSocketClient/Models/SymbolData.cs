using Newtonsoft.Json;

namespace FyersWebSocketClient.Models
{
    /// <summary>
    /// Represents symbol data from Fyers master symbols API
    /// </summary>
    public class SymbolData
    {
        [JsonProperty("symbol")]
        public string Symbol { get; set; } = string.Empty;

        [JsonProperty("underlying")]
        public string? Underlying { get; set; }

        [JsonProperty("strike_price")]
        public double? StrikePrice { get; set; }

        [JsonProperty("option_type")]
        public string? OptionType { get; set; }

        [JsonProperty("expiry")]
        public string? Expiry { get; set; }

        [JsonProperty("exchange")]
        public string? Exchange { get; set; }

        [JsonProperty("segment")]
        public string? Segment { get; set; }

        [JsonProperty("instrument_type")]
        public string? InstrumentType { get; set; }

        [JsonProperty("tick_size")]
        public double? TickSize { get; set; }

        [JsonProperty("lot_size")]
        public int? LotSize { get; set; }

        [JsonProperty("isin")]
        public string? Isin { get; set; }

        [JsonProperty("description")]
        public string? Description { get; set; }
    }

    /// <summary>
    /// Response wrapper for Fyers API responses
    /// </summary>
    /// <typeparam name="T">Type of data in response</typeparam>
    public class FyersApiResponse<T>
    {
        [JsonProperty("s")]
        public string Status { get; set; } = string.Empty;

        [JsonProperty("code")]
        public int? Code { get; set; }

        [JsonProperty("message")]
        public string? Message { get; set; }

        [JsonProperty("data")]
        public T? Data { get; set; }
    }

    /// <summary>
    /// Represents quote data for a symbol
    /// </summary>
    public class QuoteData
    {
        [JsonProperty("n")]
        public string Name { get; set; } = string.Empty;

        [JsonProperty("s")]
        public string Symbol { get; set; } = string.Empty;

        [JsonProperty("v")]
        public QuoteValues? Values { get; set; }
    }

    /// <summary>
    /// Quote values
    /// </summary>
    public class QuoteValues
    {
        [JsonProperty("ch")]
        public double? Change { get; set; }

        [JsonProperty("chp")]
        public double? ChangePercent { get; set; }

        [JsonProperty("lp")]
        public double? LastPrice { get; set; }

        [JsonProperty("spread")]
        public double? Spread { get; set; }

        [JsonProperty("ask")]
        public double? Ask { get; set; }

        [JsonProperty("bid")]
        public double? Bid { get; set; }

        [JsonProperty("open_price")]
        public double? OpenPrice { get; set; }

        [JsonProperty("high_price")]
        public double? HighPrice { get; set; }

        [JsonProperty("low_price")]
        public double? LowPrice { get; set; }

        [JsonProperty("prev_close_price")]
        public double? PrevClosePrice { get; set; }

        [JsonProperty("volume")]
        public long? Volume { get; set; }
    }

    /// <summary>
    /// WebSocket message types
    /// </summary>
    public class WebSocketMessage
    {
        [JsonProperty("T")]
        public string Type { get; set; } = string.Empty;

        [JsonProperty("SLIST")]
        public List<string>? SubscriptionList { get; set; }

        [JsonProperty("L2LIST")]
        public List<string>? L2List { get; set; }

        [JsonProperty("SUB_T")]
        public int? SubscriptionType { get; set; }
    }

    /// <summary>
    /// WebSocket data update
    /// </summary>
    public class WebSocketDataUpdate
    {
        [JsonProperty("T")]
        public string Type { get; set; } = string.Empty;

        [JsonProperty("symbol")]
        public string? Symbol { get; set; }

        [JsonProperty("ltp")]
        public double? LastTradedPrice { get; set; }

        [JsonProperty("vol_traded_today")]
        public long? VolumeTraded { get; set; }

        [JsonProperty("last_traded_time")]
        public long? LastTradedTime { get; set; }

        [JsonProperty("exch_feed_time")]
        public long? ExchangeFeedTime { get; set; }

        [JsonProperty("bid_price")]
        public double? BidPrice { get; set; }

        [JsonProperty("ask_price")]
        public double? AskPrice { get; set; }

        [JsonProperty("last_traded_qty")]
        public int? LastTradedQuantity { get; set; }

        [JsonProperty("tot_buy_qty")]
        public long? TotalBuyQuantity { get; set; }

        [JsonProperty("tot_sell_qty")]
        public long? TotalSellQuantity { get; set; }

        [JsonProperty("open_price")]
        public double? OpenPrice { get; set; }

        [JsonProperty("high_price")]
        public double? HighPrice { get; set; }

        [JsonProperty("low_price")]
        public double? LowPrice { get; set; }

        [JsonProperty("close_price")]
        public double? ClosePrice { get; set; }
    }
}
