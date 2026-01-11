from typing import Optional, Dict, Any
from langchain.tools import tool

from app.utils import session
from app.logging_config import get_logger

logger = get_logger(__name__)

@tool
def check_positions(
    symbol: Optional[str] = None,
    category: str = "linear",
    settleCoin: str = "USDT"
) -> Optional[Dict[str, Any]]:
    """
    Fetches currently active trades (Positions) with open interest.

    Returns:
        Optional[Dict[str, Any]]: A dictionary containing the count of active positions and the list of active positions.
    """
    try:
        logger.info("Checking active positions")
        kwargs = {
            "category": category,
            "settleCoin": settleCoin
        }
        if symbol:
            kwargs["symbol"] = symbol

        response = session.get_positions(**kwargs)

        if response['retCode'] != 0:
            return {"error": response['retMsg']}

        raw_positions = response.get('result', {}).get('list', [])
        active_positions = []

        for pos in raw_positions:
            size = float(pos.get("size", 0))
            # Only show positions that actually have a size > 0
            if size > 0:
                active_positions.append({
                    "symbol": pos.get("symbol"),
                    "side": pos.get("side"),
                    "size": size,
                    "entry_price": float(pos.get("avgPrice", 0)),
                    "mark_price": float(pos.get("markPrice", 0)),
                    "unrealised_pnl": float(pos.get("unrealisedPnl", 0)),
                    "leverage": pos.get("leverage")
                })

        return {
            "count": len(active_positions),
            "positions": active_positions
        }

    except Exception as e:
        logger.error(f"Error checking positions: {e}")
        return {"error": str(e)}
