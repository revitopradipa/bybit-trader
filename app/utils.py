from pybit.unified_trading import HTTP
from app.logging_config import get_logger
import json

logger = get_logger(__name__)

session = HTTP(
    testnet=False,
    demo=True,
    api_key="KpzYkJAaaqG85OsQ5W",
    api_secret="TGjIkL1kZuatdyUwl9z11VhCWJwpyYlri86P",
)


def load_checkpoint():
    logger.info("Loading checkpoint...")
    with open("app/memory/checkpoint.json", "r") as f:
        return json.load(f)


def save_checkpoint(checkpoint):
    logger.info("Saving checkpoint...")
    with open("app/memory/checkpoint.json", "w") as f:
        json.dump(checkpoint, f)

    