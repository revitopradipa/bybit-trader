from datetime import datetime
from typing import Dict, Any, List
from langchain.tools import tool

from app.utils import session
from app.logging_config import get_logger

logger = get_logger(__name__)

def _process_candles(raw_list: List[Any]) -> List[Dict[str, Any]]:
    """
    Helper: Formats raw Bybit kline data into a structured list.
    """
    clean_data = []

    try:
        # Bybit format: [startTime, open, high, low, close, volume, turnover]
        for candle in raw_list:
            # Convert timestamp (ms) to readable string for the Agent's logs
            ts = int(candle[0])
            readable_time = datetime.fromtimestamp(ts / 1000).strftime('%Y-%m-%d %H:%M')
            
            clean_data.append({
                "timestamp": ts,
                "datetime": readable_time,
                "open": float(candle[1]),
                "high": float(candle[2]),
                "low": float(candle[3]),
                "close": float(candle[4]),
                "volume": float(candle[5]),
            })

        # CRITICAL: Sort Ascending (Oldest -> Newest)
        # Agents need history to flow naturally to calculate indicators (RSI, MACD, etc.)
        clean_data.sort(key=lambda x: x['timestamp'])
        
        return clean_data

    except Exception as e:
        # If data parsing fails, we return an empty list so the main function handles it
        return []

@tool
def get_candles(symbol: str, interval: str = "60", limit: int = 100) -> Dict[str, Any]:
    """
    Fetches candlestick data and returns a context-aware dictionary for Agents.

    Args:
        symbol (str): The trading pair symbol (e.g., 'BTCUSDT').
        interval (str): Timeframe (e.g., '60').
        limit (int): Number of candles.
    
    Returns:
        dict: A dictionary containing metadata and the list of candles.
              Returns {'error': ...} if the API fails.
    """
    try:
        logger.info(f"Fetching candles for {symbol} (interval={interval}, limit={limit})")
        # 1. API Call
        response = session.get_kline(symbol=symbol, interval=interval, limit=limit)

        # 2. API Error Handling
        if response['retCode'] != 0:
            return {"error": response['retMsg']}

        # 3. Extract Raw List
        result = response.get('result', {})
        raw_list = result.get('list', [])

        if not raw_list:
            return {"error": "No candle data found for this symbol."}

        # 4. Process Data
        formatted_candles = _process_candles(raw_list)

        # 5. Construct Final Agent Payload
        return {
            "symbol": symbol,
            "interval": interval,
            "count": len(formatted_candles),
            "candles": formatted_candles
        }

    except Exception as e:
        logger.error(f"Error fetching candles for {symbol}: {e}")
        return {"error": str(e)}