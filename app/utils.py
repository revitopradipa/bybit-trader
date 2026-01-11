from pybit.unified_trading import HTTP
import json

session = HTTP(
    testnet=False,
    demo=True,
    api_key="KpzYkJAaaqG85OsQ5W",
    api_secret="TGjIkL1kZuatdyUwl9z11VhCWJwpyYlri86P",
)


def load_checkpoint():
    print("Loading checkpoint...")
    with open("app/memory/checkpoint.json", "r") as f:
        return json.load(f)


def save_checkpoint(checkpoint):
    print("Saving checkpoint...")
    with open("app/memory/checkpoint.json", "w") as f:
        json.dump(checkpoint, f)
    