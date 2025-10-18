from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # API
    PROJECT_NAME: str = "Read AI API"
    VERSION: str = "1.0.0"
    
    # OpenAI
    OPENAI_API_KEY: str
    
    # Fayllar
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    UPLOAD_DIR: str = "uploads"
    
    class Config:
        env_file = ".env"

settings = Settings()