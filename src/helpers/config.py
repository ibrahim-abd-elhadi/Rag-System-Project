from pydantic_settings import BaseSettings ,SettingsConfigDict

class Settings(BaseSettings):

    APP_NAME :str
    APP_VERSION:str
    
    FILE_ALLOWED_EXTENSIONS: list
    FILE_MAXIMUM_SIZE: int

    MAXIMUM_CHUNK_SIZE : int

    MONGODB_URL: str
    MONGODB_DATABASE : str

    GENERATION_BACKEND :str
    EMBEDDING_BACKEND :str

    OPENAI_API_KEY: str= None
    OPENAI_API_URL: str=None
    COHERE_API_KEY :str=None

    GENERATION_MODE_ID: str=None
    EMBEDDING_MODEL_ID: str=None
    EMBEDDING_MODEL_SIZE: int=None

    DEFAULT_MAX_INPUT_CHARACTER: int=None
    DEFAULT_MAX_OUTPT_TOKENS: int=None
    DEFAULT_TEMPERATUER: float=None


    
    DISTANCE_METHOD:str
    VECTORDB_PROVIDER: str
    VECTORDB_PATH :str

    DEFAULT_LANGUAGE : str
    PRIMARY_LANGUAGE: str

    model_config = SettingsConfigDict(env_file=".env",extra="ignore")

def get_settings():
    return Settings()