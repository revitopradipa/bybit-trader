from typing import Optional, Dict, Any
from langchain.tools import tool

from app.utils import session
from app.logging_config import get_logger

logger = get_logger(__name__)

@tool
def open_position(
    symbol: str,
    side: str,
    order_type: str,
    qty: str,
    stop_loss: str,
    take_profit: str,
    price: Optional[str] = None
) -> Dict[str, Any]:
    """
    Opens a new position with mandatory Stop Loss and Take Profit.
    
    Args:
        symbol (str): The trading pair symbol.
        side (str): The side of the order ("Buy" or "Sell").
        order_type (str): The order type ("Market" or "Limit").
        qty (str): The quantity of the order.
        stop_loss (str): The stop loss price.
        take_profit (str): The take profit price.
        price (Optional[str]): The limit price (required for Limit orders).

    Returns:
        Dict[str, Any]: A dictionary containing the order result.
    """
    try:
        time_in_force = "GoodTillCancel" if order_type == "Market" else "PostOnly"
        
        # Construct the payload
        order_args = {
            "category": "linear",
            "symbol": symbol,
            "side": side,
            "orderType": order_type,
            "qty": qty,
            "timeInForce": time_in_force,
            "isLeverage": 1,
            "positionIdx": 0,
            
            # --- RISK MANAGEMENT ---
            "stopLoss": stop_loss,
            "takeProfit": take_profit
        }

        # Add limit price if needed
        if price:
            order_args["price"] = price
        elif order_type == "Limit":
            return {"status": "FAILED", "error": "Limit Order requires a 'price' argument."}


        # Send to Bybit
        logger.info(f"Opening position: {symbol} {side} qty={qty}")
        response = session.place_order(**order_args)

        # Handle API Errors
        if response['retCode'] != 0:
            return {"status": "FAILED", "error": response['retMsg']}

        result = response['result']
        return {
            "status": "SUCCESS",
            "order_id": result['orderId'],
            "symbol": symbol,
            "side": side,
            "sl": stop_loss,
            "tp": take_profit
        }

    except Exception as e:
        logger.error(f"Error opening position for {symbol}: {e}")
        return {"status": "FAILED", "error": str(e)}