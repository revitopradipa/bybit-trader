from typing import Dict, Any
from app.logging_config import get_logger

logger = get_logger(__name__)

def _calculate_sniper_score(change_pct: float, funding_rate: float, volume: float) -> Dict[str, Any]:
    """
    Evaluates a single coin against the Sniper Strategy with Price Extension logic.
    """
    # 1. Liquidity Filter
    if volume < 10_000_000:
        return None

    setup_type = "None"
    action = "WAIT"
    score = 0
    reason = "Normal market behavior"

    # --- SCENARIO A: Short Squeeze (LONG) ---
    if change_pct > 10.0 and funding_rate < 0:
        if funding_rate <= -0.75:
            action = "LONG"
            score = 95
            setup_type = "Mega Short Squeeze"
            reason = f"CRISIS: Funding {funding_rate}%. Shorts trapped."
        elif funding_rate <= -0.40:
            action = "LONG"
            score = 80
            setup_type = "Short Squeeze"
            reason = "High negative funding. Shorts paying to bleed."

    # --- SCENARIO B: Blow-off Top (SHORT) ---
    # UPDATED: Dynamic Scoring based on Price Extension
    elif change_pct > 25.0 and funding_rate > 0:
        
        # Step 1: Establish Base Score from Funding (Pain Level)
        base_score = 0
        fee_desc = ""
        
        if funding_rate >= 1.5:
            base_score = 90  # Crisis level fees
            fee_desc = "Crisis Fees (>4.5%/day)"
        elif funding_rate >= 0.75:
            base_score = 75  # High fees
            fee_desc = " unsustainable Fees"
        else:
            return None # Not expensive enough to short yet

        # Step 2: Apply "Parabolic Booster" (Price Extension)
        # Impact: If price is up >50%, the reversion probability is higher.
        
        if change_pct > 50.0:
            # BOOST: The rubber band is stretched max. Add +5 to +10 score.
            score = min(100, base_score + 10) 
            setup_type = "Nuclear Reversion ☢️" if score >= 95 else "Blow-off Top"
            reason = f"PARABOLIC (+{change_pct:.0f}%) + {fee_desc}. Crash imminent."
            
        else:
            # STANDARD (25% - 50%): Good setup, but relies heavily on fees.
            score = base_score
            setup_type = "Overheated"
            reason = f"Extended (+{change_pct:.0f}%) + {fee_desc}."

        action = "SHORT"

    # --- SCENARIO C: Bull Trap (AVOID) ---
    elif change_pct > 15.0 and funding_rate > 0.1:
        action = "AVOID"
        score = 50
        setup_type = "Bull Trap"
        reason = "Late entry + High fees."

    if score == 0:
        return None

    logger.debug(f"Sniper score calculated: action={action}, score={score}, setup={setup_type}")
    return {
        "action": action,
        "score": score,
        "setup": setup_type,
        "reason": reason
    }