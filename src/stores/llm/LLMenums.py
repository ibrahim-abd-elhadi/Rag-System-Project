from enum import Enum

class LLMenums(str, Enum):
    OPENAI= "OPENAI"
    COHERE= "COHERE"

class OpenAIenmu(str,Enum):
    SYSTEM="system"
    USER="user"
    ASSISTANT="assistant"   

class CohereEnum(str, Enum):
    SYSTEM= "SYSTEM"
    USER= "USER"
    ASSISTANT= "CHATBOT"
    DOCUMENT= "search_document"
    QUERY=    "search_query"


class DocumentTypeEnum(str,Enum):
    DOCUMENT= "document"
    QUERY=    "query"