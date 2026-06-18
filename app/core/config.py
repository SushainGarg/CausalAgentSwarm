from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # API Credentials - Server will throw validation errors if these are missing
    GEMINI_API_KEY: str
    TAVILY_API_KEY: str
    
    # Server Execution Configurations
    PORT: int = 8000
    HOST: str = "0.0.0.0"

    # Read configuration parameters from root-level file
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()