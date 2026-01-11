from typing import Optional, Dict, Any
from langchain.tools import tool

from app.utils import session
from app.logging_config import get_logger

logger = get_logger(__name__)

@tool
def close_position(
    symbol: str,
    side: str,
    qty: str,
    order_type: str = "Market",
    price: Optional[str] = None
) -> Dict[str, Any]:
    """
    Closes a specific amount of an existing position. 
    Use 'Sell' to close a Long, and 'Buy' to close a Short.
    
    Args:
        symbol (str): The trading pair symbol.
        side (str): The closing direction ("Buy" or "Sell").
        qty (str): The quantity to close.
        order_type (str): "Market" or "Limit".
        price (Optional[str]): Limit price (required if order_type="Limit").

    Returns:
        Dict[str, Any]: Result of the closing order.
    """
    try:
        # Determine TimeInForce
        time_in_force = "GoodTillCancel" if order_type == "Market" else "PostOnly"

        # Construct payload
        order_args = {
            "category": "linear",
            "symbol": symbol,
            "side": side,
            "orderType": order_type,
            "qty": qty,
            "timeInForce": time_in_force,
            
            # CRITICAL: reduceOnly ensures this order ONLY reduces position
            # It prevents the Agent from accidentally flipping a position
            "reduceOnly": True,
            "positionIdx": 0,
        }

        # Add limit price validation
        if price:
            order_args["price"] = price
        elif order_type == "Limit":
            return {"status": "FAILED", "error": "Limit Order requires a 'price' argument."}

        # Send to Bybit
        logger.info(f"Closing position: {symbol} {side} qty={qty}")
        response = session.place_order(**order_args)

        # Handle API Errors
        if response['retCode'] != 0:
            return {"status": "FAILED", "error": response['retMsg']}

        result = response['result']
        return {
            "status": "SUCCESS",
            "order_id": result['orderId'],
            "symbol": symbol,
            "closed_side": side,
            "closed_qty": qty
        }

    except Exception as e:
        logger.error(f"Error closing position for {symbol}: {e}")
        return {"status": "FAILED", "error": str(e)}


@tool
def close_all_positions(symbol: str) -> Dict[str, Any]:
    """
    emergency tool: Identifies the current position size and side, 
    then immediately closes 100% of it at Market Price.
    
    Args:
        symbol (str): The trading pair symbol (e.g., 'BTCUSDT').

    Returns:
        Dict[str, Any]: Result of the closure.
    """
    try:
        logger.info(f"Emergency close all positions for {symbol}")
        # 1. Fetch current position info to get exact size
        pos_res = session.get_positions(category="linear", symbol=symbol)
        
        if pos_res['retCode'] != 0:
            return {"status": "FAILED", "error": pos_res['retMsg']}
            
        positions = pos_res['result']['list']
        if not positions:
            return {"status": "FAILED", "error": f"No active position found for {symbol}"}
            
        # Linear perps usually return a list, we take the first one
        position = positions[0]
        size = float(position['size'])
        current_side = position['side'] # "Buy" (Long) or "Sell" (Short)
        
        if size == 0:
            return {"status": "SUCCESS", "message": "Position size is already 0."}

        # 2. Determine Closing Side
        # If we hold Long (Buy), we must Sell to close.
        # If we hold Short (Sell), we must Buy to close.
        closing_side = "Sell" if current_side == "Buy" else "Buy"

        # 3. Execute Market Close
        # We reuse the logic from the standard close, but forced to Market
        order_args = {
            "category": "linear",
            "symbol": symbol,
            "side": closing_side,
            "orderType": "Market",
            "qty": str(size), # Close 100%
            "timeInForce": "GoodTillCancel",
            "reduceOnly": True,
            "positionIdx": 0,
        }
        
        response = session.place_order(**order_args)
        
        if response['retCode'] != 0:
            return {"status": "FAILED", "error": response['retMsg']}

        return {
            "status": "SUCCESS",
            "message": f"Closed 100% of {symbol} ({current_side})",
            "closed_qty": str(size),
            "order_id": response['result']['orderId']
        }

    except Exception as e:
        logger.error(f"Error in emergency close for {symbol}: {e}")
        return {"status": "FAILED", "error": str(e)}