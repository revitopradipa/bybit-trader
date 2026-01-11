import time
from typing import Dict, Any, List
from langchain.tools import tool
from app.utils import session
from app.logging_config import get_logger

logger = get_logger(__name__)

@tool
def get_funding_dict(symbol: str, limit: int = 3) -> Dict[str, Any]:
    """
    Fetches technical funding rate analysis for a crypto pair. 
    
    Use this tool to analyze market sentiment. Positive rates mean longs pay shorts (bullish sentiment),
    while negative rates mean shorts pay longs (bearish sentiment).

    Args:
        symbol (str): The trading pair symbol (e.g., 'BTCUSDT').
        limit (int): The number of past funding rates to fetch. Defaults to 3.

    Returns:
        Dict[str, Any]: A dictionary containing the 'upcoming' predicted rate and a 'history' list.
    """
    try:
        logger.info(f"Fetching funding rate for {symbol}")
        # 1. Fetch Ticker (Upcoming) & History (Past)
        ticker_response = session.get_tickers(category="linear", symbol=symbol)
        history_response = session.get_funding_rate_history(category="linear", symbol=symbol, limit=limit)

        # Safety Check
        if ticker_response['retCode'] != 0 or history_response['retCode'] != 0:
             return {"error": f"API Error: {ticker_response.get('retMsg') or history_response.get('retMsg')}"}

        ticker = ticker_response["result"]["list"][0]
        history = history_response["result"]["list"]

        now_ms = time.time() * 1000
        
        # Calculate Upcoming Data
        next_ts = int(ticker["nextFundingTime"])
        seconds_left = (next_ts - now_ms) / 1000
        h_left = int(seconds_left // 3600)
        m_left = int((seconds_left % 3600) // 60)
        rate = float(ticker["fundingRate"]) * 100

        upcoming_data = {
            "predicted_rate": f"{rate:7.4f}%",
            "next_payment_in": f"{h_left}h {m_left}m"
        }

        # Calculate Historical Data
        processed_history = []
        for item in history:
            past_ts = int(item["fundingRateTimestamp"])
            seconds_ago = (now_ms - past_ts) / 1000
            
            h_ago = int(seconds_ago // 3600)
            m_ago = int((seconds_ago % 3600) // 60)
            
            hist_rate = float(item["fundingRate"]) * 100

            processed_history.append({
                "funding_rate": f"{hist_rate:7.4f}%",
                "time_ago": f"{h_ago}h {m_ago}m ago"
            })

        # 2. Return Dictionary
        return {
            "symbol": symbol,
            "upcoming": upcoming_data,
            "history": processed_history
        }

    except Exception as e:
        logger.error(f"Error fetching funding rate for {symbol}: {e}")
        return {"error": str(e)}