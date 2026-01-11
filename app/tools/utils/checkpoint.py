from datetime import datetime
from typing import Annotated
from langchain.tools import tool
from langchain_core.tools import InjectedToolCallId
from langgraph.types import Command
from langchain_core.messages import ToolMessage

from app.utils import save_checkpoint
from app.logging_config import get_logger

logger = get_logger(__name__)

@tool
def checkpoint(
    action: str,
    reason: str,
    tool_call_id: Annotated[str, InjectedToolCallId]
) -> Command:
    """Insert checkpoint."""
    logger.info(f"Saving checkpoint: action={action}, reason={reason}")
    # State update for LangGraph (needs ToolMessage)
    state_update = {
        "messages": [ToolMessage(content="Checkpoint", tool_call_id=tool_call_id)],
        "action": action,
        "reason": reason,
    }
    
    # Persistent storage (JSON serializable only)
    saved_data = {
        "action": action,
        "reason": reason,
        "last_check_in_time": datetime.now().isoformat(),
    }
    save_checkpoint(saved_data)
    
    return Command(update=state_update)

@tool
def sleep(
    duration: int,
    tool_call_id: Annotated[str, InjectedToolCallId]
) -> Command:
    """Insert sleep duration."""
    logger.info(f"Sleep requested: {duration} minutes")
    return Command(update={
        "messages": [ToolMessage(content="Sleep", tool_call_id=tool_call_id)], 
        "next_check_in_minutes": duration
    })