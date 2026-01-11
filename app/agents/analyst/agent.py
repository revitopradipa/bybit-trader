from pydantic import BaseModel
from langchain.agents import create_agent
from langchain.tools import tool

from app.config import model
from app.tools.market import get_candles, get_funding_dict
from app.logging_config import get_logger

logger = get_logger(__name__)

ANALYST_AGENT_PROMPT = """
You are a **Senior Technical Analyst**.
Your goal is to validate high-probability trading signals provided by the Root Agent using chart data.

### 🔬 YOUR TASK
1. **Receive Context:** You will be given a symbol (e.g., 'BTCUSDT') and a signal direction (LONG/SHORT).
2. **Gather Data:** - Call `get_candles` (use interval='15' or '60') to visualize market structure.
   - Call `get_fundrate` to verify sentiment matches the signal.
3. **Validate the Setup:**
   - **LONG:** Confirm price is above key EMAs or forming a bullish pattern. Check if price is near support (Good) or Resistance (Bad).
   - **SHORT:** Confirm price is below key EMAs or forming a bearish pattern. Check if price is near resistance (Good) or Support (Bad).
4. **Identify Critical Levels:**
   - **Entry Strategy:** - If price is at a good level: Suggest **MARKET** entry.
     - If price is overextended (too far from EMA/Support): Suggest **LIMIT** entry (Wait for pullback).
   - **Support:** Nearest invalidation point (Swing Low).
   - **Resistance:** Nearest target area (Swing High).

### 🚦 OUTPUT FORMAT (Strict JSON)

**Scenario A: Immediate Entry (Market)**
{
    "verdict": "CONFIRM",
    "order_type": "MARKET",
    "reason": "Bullish structure confirmed. Price is testing support now.",
    "technical_levels": {
        "current_price": 95000.00,
        "support_level": 94200.00,
        "resistance_level": 98000.00
    }
}

**Scenario B: Wait for Pullback (Limit)**
{
    "verdict": "CONFIRM",
    "order_type": "LIMIT",
    "limit_entry_price": 94500.00,
    "reason": "Setup is valid but price is overextended. Waiting for retest of EMA 20.",
    "technical_levels": {
        "current_price": 95200.00,
        "support_level": 93800.00,  // SL must be valid relative to the LIMIT price
        "resistance_level": 98000.00
    }
}

**Scenario C: Invalid Setup**
{
    "verdict": "REJECT",
    "reason": "Trend mismatch. Signal is LONG but price is below EMA 200."
}
"""

from typing import Optional

class TechnicalLevels(BaseModel):
    current_price: float
    support_level: float
    resistance_level: float

class Signal(BaseModel):
    verdict: str
    reason: str
    technical_levels: Optional[TechnicalLevels] = None

analyst_agent = create_agent(
    model=model,
    tools=[
        get_candles,
        get_funding_dict,
    ],
    system_prompt=ANALYST_AGENT_PROMPT,
    response_format=Signal
)

@tool("Analyst", description="Call analyst")
def call_analyst_agent(query: str, symbol: str, signal_type: str):
    logger.info(f"Calling analyst agent for {symbol} ({signal_type})")
    query = f"""
    {query}
    Symbol: {symbol}
    Signal Type: {signal_type}
    """

    result = analyst_agent.invoke({"messages": [{"role": "user", "content": query}]})
    return result["messages"][-1].content

