from pydantic import BaseModel
from typing import Optional, List
from enum import Enum

class CommandType(str, Enum):
    TEXT = "text"
    VOICE = "voice"
    SYSTEM = "system"

class JarvisRequest(BaseModel):
    command: str
    command_type: CommandType = CommandType.TEXT
    user_id: str = "default_user"

class JarvisResponse(BaseModel):
    reply: str
    action_taken: Optional[str] = None
    confidence: float = 0.0
    is_success: bool = True