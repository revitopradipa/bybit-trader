from langchain.tools import tool
import math
from typing import Dict, Any, Union
from app.logging_config import get_logger

logger = get_logger(__name__)

def _smart_round_qty(raw_qty: float, price: float) -> str:
    """
    Rounds quantity based on price magnitude if step_size is unknown.
    """
    if price > 1000:     # BTC, ETH (High Value) -> 3 decimals (0.001)
        return f"{math.floor(raw_qty * 1000) / 1000:.3f}"

    elif price > 10:     # SOL, AVAX (Mid Value) -> 1 or 2 decimals (0.1)
        return f"{math.floor(raw_qty * 100) / 100:.2f}"

    elif price > 1:      # XRP, ADA -> 1 decimal (0.1) or Integer
        return f"{math.floor(raw_qty * 10) / 10:.1f}"

    else:                # DOGE, PEPE -> Integer (1)
        return f"{int(raw_qty)}"

@tool
def calculate_trade_size(
    symbol: str,
    signal_type: str,    # "LONG" or "SHORT"
    entry_price: float,
    stop_loss_price: float,
    total_equity: float,
    risk_percentage: float = 0.05  # Default 5% risk
) -> Dict[str, Any]:
    """
    Calculates the safe Quantity and Take Profit target based on Account Risk.

    Args:
        symbol: The ticker (e.g., 'BTCUSDT').
        signal_type: "LONG" or "SHORT".
        entry_price: The current market price.
        stop_loss_price: The invalidation level (Support/Resistance).
        total_equity: The current account balance in USD.
        risk_percentage: The % of equity to risk (0.01 = 1%).

    Returns:
        dict: precise parameters for open_position tool (side, qty, tp, sl).
    """
    try:
        logger.debug(f"Calculating trade size: {symbol} {signal_type}, entry={entry_price}, sl={stop_loss_price}, equity={total_equity}")
        # 1. Calculate Risk Amount ($)
        risk_amount_usd = total_equity * risk_percentage

        # 2. Calculate Price Distance (The "Risk Width")
        price_diff = abs(entry_price - stop_loss_price)

        # Safety: Prevent division by zero
        if price_diff == 0:
            return {"status": "ERROR", "message": "Stop Loss cannot be equal to Entry Price."}

        # 3. Calculate Quantity (The "Size")
        # Formula: Risk_Dollars / Price_Distance
        raw_qty = risk_amount_usd / price_diff

        qty_str = _smart_round_qty(raw_qty, entry_price)

        # Validation: Ensure we aren't sending "0.000"
        if float(qty_str) == 0:
            return {"status": "ERROR", "message": "Calculated Qty is too small for this coin."}

        # 4. Calculate Take Profit (1:2 Ratio)
        if signal_type.upper() == "LONG":
            side = "Buy"
            take_profit = entry_price + (price_diff * 2)

            # Validation: SL must be below Entry for Long
            if stop_loss_price >= entry_price:
                return {"status": "ERROR", "message": "For LONG, SL must be BELOW Entry."}

        else: # SHORT
            side = "Sell"
            take_profit = entry_price - (price_diff * 2)

            # Validation: SL must be above Entry for Short
            if stop_loss_price <= entry_price:
                return {"status": "ERROR", "message": "For SHORT, SL must be ABOVE Entry."}

        # 5. Construct Result
        return {
            "symbol": symbol,
            "side": side,
            "qty": qty_str,
            "stop_loss": f"{stop_loss_price:.4f}",
            "take_profit": f"{take_profit:.4f}",
            "metadata": {
                "risk_usd": round(risk_amount_usd, 2),
                "entry_price": entry_price,
                "reward_ratio": "1:2"
            }
        }

    except Exception as e:
        return {"status": "ERROR", "message": str(e)}
