import time
from typing import List, Dict

from langchain.tools import tool

from app.utils import session
from app.logging_config import get_logger

logger = get_logger(__name__)

@tool
def get_gainers(top_n: int = 10) -> List[Dict[str, str]]:
    """
    Fetches Bybit tickers, sorts by 24h percentage change, and returns 
    a list of dictionaries containing fully formatted strings (ready for display).
    
    Args:
        top_n (int): The number of top gainers to fetch.

    Returns:
        List[Dict[str, str]]: A list of dictionaries containing the top gainers.
    """
    try:
        logger.info(f"Fetching top {top_n} gainers")
        # 1. Fetch tickers
        response = session.get_tickers(category="linear")
        
        if response['retCode'] != 0:
            return [{"error": response['retMsg']}]

        tickers = response.get("result", {}).get("list", [])

        # 2. Sort by percentage change (Descending)
        sorted_tickers = sorted(
            tickers, 
            key=lambda x: float(x.get('price24hPcnt', 0)), 
            reverse=True
        )
        
        top_gainers_raw = sorted_tickers[:top_n]
        
        # 3. Process Data into formatted strings
        formatted_list = []
        now_ms = time.time() * 1000

        for rank, ticker in enumerate(top_gainers_raw, 1):
            symbol = ticker.get('symbol')
            
            # -- Format Price --
            price_val = float(ticker.get('lastPrice', 0))
            price_str = f"{price_val:.5f}"
            
            # -- Format Change % --
            change_val = float(ticker.get('price24hPcnt', 0)) * 100
            change_str = f"+{change_val:.2f}%"
            
            # -- Format Funding Rate --
            funding_val = float(ticker.get('fundingRate', 0)) * 100
            funding_str = f"{funding_val:.4f}%"

            # -- Format Time (Next Fund) --
            next_funding_ts = int(ticker.get('nextFundingTime', 0))
            diff_seconds = (next_funding_ts - now_ms) / 1000
            
            if diff_seconds > 0:
                hours = int(diff_seconds // 3600)
                minutes = int((diff_seconds % 3600) // 60)
                time_str = f"{hours}h {minutes}m"
            else:
                time_str = "Now"

            # -- Format Volume --
            volume_val = float(ticker.get('volume24h', 0))
            if volume_val >= 1_000_000_000:
                vol_str = f"{volume_val / 1_000_000_000:.2f}B"
            elif volume_val >= 1_000_000:
                vol_str = f"{volume_val / 1_000_000:.2f}M"
            elif volume_val >= 1_000:
                vol_str = f"{volume_val / 1_000:.2f}K"
            else:
                vol_str = f"{volume_val:.2f}"

            # 4. Append dictionary with display-ready strings
            formatted_list.append({
                "rank": str(rank),
                "symbol": symbol,
                "price": price_str,
                "change_24h": change_str,
                "volume": vol_str,
                "funding_rate": funding_str,
                "next_funding": time_str
            })

        return formatted_list

    except Exception as e:
        logger.error(f"Error fetching gainers: {e}")
        return [{"error": str(e)}]