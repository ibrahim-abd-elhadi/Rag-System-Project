from enum import Enum

class LLMenums(str, Enum):
    OPENAI= "OPENAI"
    COHERE= "COHERE"

class OpenAIenmu(str,Enum):
    SYSTEM="system"
    USER="user"
    ASSISTANT="assistant"   
