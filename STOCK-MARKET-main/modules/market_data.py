import yfinance as yf
import pandas as pd
import random

# Top 50 NSE Stocks (NIFTY 50) for search simulation
STOCKS_DB = [
    {"symbol": "RELIANCE.NS", "name": "Reliance Industries", "tv_symbol": "NSE:RELIANCE"},
    {"symbol": "TCS.NS", "name": "Tata Consultancy Services", "tv_symbol": "NSE:TCS"},
    {"symbol": "HDFCBANK.NS", "name": "HDFC Bank", "tv_symbol": "NSE:HDFCBANK"},
    {"symbol": "INFY.NS", "name": "Infosys", "tv_symbol": "NSE:INFY"},
    {"symbol": "ICICIBANK.NS", "name": "ICICI Bank", "tv_symbol": "NSE:ICICIBANK"},
    {"symbol": "HINDUNILVR.NS", "name": "Hindustan Unilever", "tv_symbol": "NSE:HINDUNILVR"},
    {"symbol": "SBIN.NS", "name": "State Bank of India", "tv_symbol": "NSE:SBIN"},
    {"symbol": "BHARTIARTL.NS", "name": "Bharti Airtel", "tv_symbol": "NSE:BHARTIARTL"},
    {"symbol": "ITC.NS", "name": "ITC", "tv_symbol": "NSE:ITC"},
    {"symbol": "KOTAKBANK.NS", "name": "Kotak Mahindra Bank", "tv_symbol": "NSE:KOTAKBANK"},
    {"symbol": "LICI.NS", "name": "Life Insurance Corporation", "tv_symbol": "NSE:LICI"},
    {"symbol": "LT.NS", "name": "Larsen & Toubro", "tv_symbol": "NSE:LT"},
    {"symbol": "AXISBANK.NS", "name": "Axis Bank", "tv_symbol": "NSE:AXISBANK"},
    {"symbol": "HCLTECH.NS", "name": "HCL Technologies", "tv_symbol": "NSE:HCLTECH"},
    {"symbol": "ASIANPAINT.NS", "name": "Asian Paints", "tv_symbol": "NSE:ASIANPAINT"},
    {"symbol": "MARUTI.NS", "name": "Maruti Suzuki", "tv_symbol": "NSE:MARUTI"},
    {"symbol": "TITAN.NS", "name": "Titan Company", "tv_symbol": "NSE:TITAN"},
    {"symbol": "SUNPHARMA.NS", "name": "Sun Pharmaceutical", "tv_symbol": "NSE:SUNPHARMA"},
    {"symbol": "BAJFINANCE.NS", "name": "Bajaj Finance", "tv_symbol": "NSE:BAJFINANCE"},
    {"symbol": "ULTRACEMCO.NS", "name": "UltraTech Cement", "tv_symbol": "NSE:ULTRACEMCO"},
    {"symbol": "TATAMOTORS.NS", "name": "Tata Motors", "tv_symbol": "NSE:TATAMOTORS"},
    {"symbol": "NTPC.NS", "name": "NTPC", "tv_symbol": "NSE:NTPC"},
    {"symbol": "POWERGRID.NS", "name": "Power Grid Corp", "tv_symbol": "NSE:POWERGRID"},
    {"symbol": "ONGC.NS", "name": "ONGC", "tv_symbol": "NSE:ONGC"},
    {"symbol": "WIPRO.NS", "name": "Wipro", "tv_symbol": "NSE:WIPRO"},
    {"symbol": "M&M.NS", "name": "Mahindra & Mahindra", "tv_symbol": "NSE:M&M"},
    {"symbol": "JSWSTEEL.NS", "name": "JSW Steel", "tv_symbol": "NSE:JSWSTEEL"},
    {"symbol": "ADANIENT.NS", "name": "Adani Enterprises", "tv_symbol": "NSE:ADANIENT"},
    {"symbol": "ADANIPORTS.NS", "name": "Adani Ports", "tv_symbol": "NSE:ADANIPORTS"},
    {"symbol": "COALINDIA.NS", "name": "Coal India", "tv_symbol": "NSE:COALINDIA"},
    {"symbol": "TATASTEEL.NS", "name": "Tata Steel", "tv_symbol": "NSE:TATASTEEL"},
    {"symbol": "HINDALCO.NS", "name": "Hindalco Industries", "tv_symbol": "NSE:HINDALCO"},
    {"symbol": "GRASIM.NS", "name": "Grasim Industries", "tv_symbol": "NSE:GRASIM"},
    {"symbol": "CIPLA.NS", "name": "Cipla", "tv_symbol": "NSE:CIPLA"},
    {"symbol": "TECHM.NS", "name": "Tech Mahindra", "tv_symbol": "NSE:TECHM"},
    {"symbol": "SBILIFE.NS", "name": "SBI Life Insurance", "tv_symbol": "NSE:SBILIFE"},
    {"symbol": "DRREDDY.NS", "name": "Dr. Reddy's Laboratories", "tv_symbol": "NSE:DRREDDY"},
    {"symbol": "BRITANNIA.NS", "name": "Britannia Industries", "tv_symbol": "NSE:BRITANNIA"},
    {"symbol": "INDUSINDBK.NS", "name": "IndusInd Bank", "tv_symbol": "NSE:INDUSINDBK"},
    {"symbol": "APOLLOHOSP.NS", "name": "Apollo Hospitals", "tv_symbol": "NSE:APOLLOHOSP"},
    {"symbol": "EICHERMOT.NS", "name": "Eicher Motors", "tv_symbol": "NSE:EICHERMOT"},
    {"symbol": "DIVISLAB.NS", "name": "Divi's Laboratories", "tv_symbol": "NSE:DIVISLAB"},
    {"symbol": "BAJAJ-AUTO.NS", "name": "Bajaj Auto", "tv_symbol": "NSE:BAJAJ-AUTO"},
    {"symbol": "TATACONSUM.NS", "name": "Tata Consumer Products", "tv_symbol": "NSE:TATACONSUM"},
    {"symbol": "BPCL.NS", "name": "Bharat Petroleum", "tv_symbol": "NSE:BPCL"},
    {"symbol": "HEROMOTOCO.NS", "name": "Hero MotoCorp", "tv_symbol": "NSE:HEROMOTOCO"},
    {"symbol": "UPL.NS", "name": "UPL", "tv_symbol": "NSE:UPL"},
    {"symbol": "NESTLEIND.NS", "name": "Nestle India", "tv_symbol": "NSE:NESTLEIND"},
    {"symbol": "BAJAJFINSV.NS", "name": "Bajaj Finserv", "tv_symbol": "NSE:BAJAJFINSV"},
    {"symbol": "^NSEI", "name": "NIFTY 50", "tv_symbol": "NSE:NIFTY"},
    {"symbol": "^NSEBANK", "name": "BANK NIFTY", "tv_symbol": "NSE:BANKNIFTY"},
    {"symbol": "^BSESN", "name": "SENSEX", "tv_symbol": "BSE:SENSEX"},
]

def get_stock_data(symbol_obj):
    """
    Fetches real-time market data for the given symbol using yfinance.
    symbol_obj: The dictionary object from STOCKS_DB
    """
    try:
        ticker = yf.Ticker(symbol_obj["symbol"])
        
        # 'fast_info' usually provides the most recent price data quickly
        price_info = ticker.fast_info
        
        # Fallback to history if fast_info is missing crucial bits (or simulation)
        # Note: fast_info is better for real-time last price
        
        ltp = price_info.last_price
        prev_close = price_info.previous_close
        
        if ltp is None or prev_close is None:
             # Fallback to daily data
            hist = ticker.history(period="1d")
            if not hist.empty:
                ltp = hist['Close'].iloc[-1]
                prev_close = hist['Open'].iloc[-1] # Approximation if prev_close missing
            else:
                return None

        change = ltp - prev_close
        change_pct = (change / prev_close) * 100
        
        # Day's average (VWAP or just simple average of typical price)
        # fast_info doesn't always give day average directly, we can approximate 
        # or use day_high/day_low average if needed.
        # Let's try to get day high/low
        day_range = price_info.day_high - price_info.day_low
        day_avg = (price_info.day_high + price_info.day_low + ltp) / 3
        
        return {
            "ltp": round(ltp, 2),
            "change": round(change, 2),
            "change_pct": round(change_pct, 2),
            "day_avg": round(day_avg, 2),
            "prev_close": round(prev_close, 2),
            "symbol": symbol_obj["tv_symbol"],
            "name": symbol_obj["name"]
        }
    except Exception as e:
        print(f"Error fetching data for {symbol_obj['symbol']}: {e}")
        return None

def search_symbols(query):
    """
    Search for stocks in the local DB.
    """
    query = query.lower()
    results = [s for s in STOCKS_DB if query in s["name"].lower() or query in s["symbol"].lower()]
    return results
