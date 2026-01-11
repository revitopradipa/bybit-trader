from app.agents.root.agent import root_agent
from app.utils import load_checkpoint, save_checkpoint
from datetime import datetime
from dotenv import load_dotenv
import time

load_dotenv()

def main():
    while True:
        checkpoint = load_checkpoint()
        result = root_agent.invoke(checkpoint)
        if 'next_check_in_minutes' in result:
            print(f"Sleeping for {result['next_check_in_minutes']} minutes")
            time.sleep(result['next_check_in_minutes'] * 60)
        else:
            print("Sleeping for 1 hour")
            time.sleep(3600)


if __name__ == "__main__":
    main()
