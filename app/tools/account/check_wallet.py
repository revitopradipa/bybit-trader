from langchain.tools import tool

from app.utils import session
from app.logging_config import get_logger
from typing import Dict, Any, Optional

logger = get_logger(__name__)

def _safe_float(value: Any) -> float:
    """
    Safely converts a value to float. Returns 0.0 if the value is
    None, an empty string, or invalid.
    """
    if value is None or value == "":
        return 0.0
    try:
        return float(value)
    except (ValueError, TypeError):
        return 0.0

@tool
def check_wallet() -> Optional[Dict[str, Any]]:
    """
    Fetches Bybit Unified Trading Account data and extracts
    specific metrics useful for USDT Perpetual Trading.

    Returns:
        dict: USDT-specific trading metrics (PnL, Balance, Equity).
    """
    try:
        logger.info("Checking wallet balance")
        # 1. Fetch Wallet Balance (Filter specifically for USDT)
        response = session.get_wallet_balance(accountType="UNIFIED", coin="USDT")

        # 2. Error handling
        if response['retCode'] != 0:
            return {"error": response['retMsg']}

        result_list = response.get('result', {}).get('list', [])
        if not result_list:
            return {"error": "No account data found."}

        data = result_list[0]

        # 3. Find specific USDT Data
        coins = data.get('coin', [])
        usdt_data = next((c for c in coins if c['coin'] == 'USDT'), None)

        if not usdt_data:
            return {"error": "USDT asset not found in wallet."}

        # 4. Extract specific Perp Trading Metrics
        # We use _safe_float to handle cases where API returns ""
        trading_stats = {
            "coin": "USDT",
            "wallet_balance": _safe_float(usdt_data.get('walletBalance')),
            "usdt_equity": _safe_float(usdt_data.get('equity')),
            "unrealised_pnl": _safe_float(usdt_data.get('unrealisedPnl')),
            "cum_realised_pnl": _safe_float(usdt_data.get('cumRealisedPnl')),
            "available_to_withdraw": _safe_float(usdt_data.get('availableToWithdraw'))
        }

        return trading_stats

    except Exception as e:
        logger.error(f"Error checking wallet: {e}")
        return {"error": str(e)}
