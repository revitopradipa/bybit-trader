from typing import Dict, Any, List
from langchain.tools import tool

from .analyze import _calculate_sniper_score
from app.utils import session
from app.logging_config import get_logger

logger = get_logger(__name__)

@tool
def get_sniper_signals(min_score: int = 70) -> List[Dict[str, Any]]:
    """
    Create signals based on trading rules.
    
    Args:
        min_score (int): The minimum score for a signal to be included.

    Returns:
        List[Dict[str, Any]]: A list of dictionaries containing the signals.
    """
    try:
        logger.info(f"Scanning for sniper signals (min_score={min_score})")
        response = session.get_tickers(category="linear")
        if response['retCode'] != 0: return []
            
        tickers = response['result']['list']
        signals = []

        for t in tickers:
            symbol = t['symbol']
            if not symbol.endswith("USDT"): continue

            try:
                price_chg = float(t.get('price24hPcnt', 0)) * 100
                funding = float(t.get('fundingRate', 0)) * 100
                volume = float(t.get('volume24h', 0)) * float(t.get('lastPrice', 0))
                current_price = float(t.get('lastPrice', 0))
            except ValueError: continue

            # Updated Logic Called Here
            analysis = _calculate_sniper_score(price_chg, funding, volume)

            if analysis and analysis['score'] >= min_score:
                signals.append({
                    "symbol": symbol,
                    "market_data": {
                        "price": current_price,
                        "change_24h": f"{price_chg:.2f}%",
                        "funding_rate": f"{funding:.4f}%",
                        "volume_24h_usd": f"${volume/1_000_000:.1f}M"
                    },
                    "signal": {
                        "type": analysis['action'],
                        "setup": analysis['setup'],
                        "confidence": analysis['score'],
                        "reason": analysis['reason']
                    },
                    "agent_instruction": f"Check {symbol} for {analysis['action']}."
                })

        signals.sort(key=lambda x: x['signal']['confidence'], reverse=True)
        return {"sniper_signals": signals}

    except Exception as e:
        logger.error(f"Error getting sniper signals: {e}")
        return []