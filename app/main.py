from app.agents.root.agent import root_agent
from app.utils import load_checkpoint, save_checkpoint
from app.logging_config import setup_logging, get_logger
from datetime import datetime
from dotenv import load_dotenv
import time

load_dotenv()
setup_logging()

logger = get_logger(__name__)

def main():
    logger.info("Bybit Trading Bot started")
    while True:
        checkpoint = load_checkpoint()
        result = root_agent.invoke(checkpoint)
        if 'next_check_in_minutes' in result:
            logger.info(f"Sleeping for {result['next_check_in_minutes']} minutes")
            time.sleep(result['next_check_in_minutes'] * 60)
        else:
            logger.info("Sleeping for 1 hour")
            time.sleep(3600)


if __name__ == "__main__":
    main()
