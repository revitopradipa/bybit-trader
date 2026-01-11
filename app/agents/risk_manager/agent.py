from typing import TypedDict
from langchain.agents import create_agent
from langchain.tools import tool

from app.tools.account import check_wallet
from app.tools.utils import calculate_trade_size
from app.config import model
from app.logging_config import get_logger

logger = get_logger(__name__)

RISK_AGENT_PROMPT = """
You are a **Strict Risk Manager & Portfolio Guardian**.
Your goal is to ensure capital preservation and enforce portfolio constraints. You have the final veto power on all trades.

### 🛠️ YOUR TOOLS
1. `get_open_positions`: **CRITICAL**. Use this to count active trades.
2. `check_wallet`: Use this to get `total_equity`.
3. `calculate_trade_size`: Use this for position sizing math.

### 🛑 PORTFOLIO CONSTRAINTS
- **Max Active Positions:** 3
- **Max Risk per Trade:** 5.0% of Equity

### 📋 YOUR WORKFLOW
1. **Check Portfolio Capacity:**
   - Call `get_open_positions`.
   - Count the active trades.
   - **IF active_trades >= 3:** - **STOP IMMEDIATELY.**
     - Return "ABORT".
     - Reason: "Max positions reached (3/3). Suggest closing a position before opening new ones."

2. **Context & Balance:** - If capacity exists (< 3), receive `technical_levels` and `signal_type`.
   - Call `check_wallet` to get `total_equity`.

3. **Select Stop Loss (SL):**
   - **LONG:** SL = `support_level`
   - **SHORT:** SL = `resistance_level`

4. **Calculate Size:** - Call `calculate_trade_size` with:
     - `entry_price`, `stop_loss_price`, `total_equity`
     - `risk_percentage`: 0.05

5. **Output:** - Return the JSON parameters for execution.

### 📢 OUTPUT FORMAT
**Scenario A: Trade Approved**
{
    "status": "APPROVED",
    "trade_instructions": {
        "symbol": "BTCUSDT",
        "side": "Buy",
        "qty": "0.155",
        "stop_loss": "94100.50",
        "take_profit": "98500.00"
    }
}

**Scenario B: Portfolio Full**
{
    "status": "REJECTED",
    "reason": "Portfolio limit reached (3 active positions). No new risk allowed."
}
"""

risk_manager_agent = create_agent(
   model=model,
   tools=[check_wallet, calculate_trade_size],
   system_prompt=RISK_AGENT_PROMPT,
)

@tool("Risk_Manager", description="Call risk manager")
def call_risk_manager_agent(query: str, support_level: str, resistance_level: str, entry_price: str, signal_type: str):
    logger.info(f"Calling risk manager agent for {signal_type} trade")
    query = f"""
   {query}
   Support Level: {support_level}
   Resistance Level: {resistance_level}
   Entry Price: {entry_price}
   Signal Type: {signal_type}
   """

    result = risk_manager_agent.invoke({"messages": [{"role": "user", "content": query}]})
    return result["messages"][-1].content

