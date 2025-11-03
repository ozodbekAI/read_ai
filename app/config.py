from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Read AI API"
    VERSION: str = "1.0.0"
    
    OPENAI_API_KEY: str
    
    MAX_FILE_SIZE: int = 10 * 1024 * 1024 * 1024
    UPLOAD_DIR: str = "uploads"
    
    class Config:
        env_file = ".env"

settings = Settings()