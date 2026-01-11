from app.tools.market.get_sniper_signals import get_layer_one_signals
from app.logging_config import get_logger

logger = get_logger(__name__)

def alert():
    # 1. Run the Layer 1 Scanner
    targets = get_layer_one_signals(min_score=75)

    # 2. Process and Format for Telegram
    if targets:
        logger.info(f"🚀 Layer 1 Scan Complete: {len(targets)} Opportunities Found")

        for t in targets:
            sig = t['signal']
            mkt = t['market_data']

            # --- Dynamic Visuals ---
            # 1. Side Icon
            side_icon = "🟢" if sig['type'] == "LONG" else "🔴"

            # 2. Confidence Bar Generation (e.g., Score 85 -> ▓▓▓▓░)
            score = sig['confidence']
            bar_count = int(score / 20)  # 5 segments max
            visual_bar = "▓" * bar_count + "░" * (5 - bar_count)

            # 3. Setup Header Icon
            if "Nuclear" in sig['setup']: header_icon = "☢️"
            elif "Mega" in sig['setup']:  header_icon = "💎"
            elif "Crisis" in sig['reason']: header_icon = "💣"
            else: header_icon = "⚡"

            # --- TELEGRAM MESSAGE FORMAT ---
            telegram_msg = (
                f"{header_icon} SNIPER SIGNAL: {t['symbol']}\n"
                f"━━━━━━━━━━━━━━━━━━\n"
                f"{side_icon} ACTION: {sig['type']}   ({sig['setup']})\n"
                f"🛡️ Score:  {visual_bar} {score}/100\n\n"

                f"📊 Market Data:\n"
                f"• Price:   ${mkt['price']}\n"
                f"• Change:  {mkt['change_24h']}\n"
                f"• Funding: {mkt['funding_rate']} ⚠️\n"
                f"• Volume:  {mkt['volume_24h_usd']}\n\n"

                f"🧠 Analysis:\n"
                f"{sig['reason']}\n\n"
            )

            # Log telegram message (simulating the bot message)
            logger.debug(f"Telegram message:\n{telegram_msg}")

    else:
        logger.info("Layer 1: Market is quiet. No high-probability setups found.")

if __name__ == "__main__":
    alert()

