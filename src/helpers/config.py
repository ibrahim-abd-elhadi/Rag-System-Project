from pydantic_settings import BaseSettings ,SettingsConfigDict

class Settings(BaseSettings):

    APP_NAME :str
    APP_VERSION:str
    
    FILE_ALLOWED_EXTENSIONS: list
    FILE_MAXIMUM_SIZE: int

    MAXIMUM_CHUNK_SIZE : int

    MONGODB_URL: str
    MONGODB_DATABASE : str

    model_config = SettingsConfigDict(env_file=".env",extra="ignore")

def get_settings():
    return Settings()