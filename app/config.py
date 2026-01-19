"""Application configuration"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # App
    app_name: str = "QA Control System"
    secret_key: str = "change-this-secret-key-in-production"
    debug: bool = False
    
    # Database
    database_url: str = "sqlite:///./qa_control.db"
    
    # Directory Scanning
    dir_aesa: str = ""
    dir_pesos: str = ""
    
    # Session/Auth
    session_expire_minutes: int = 480
    
    # Default admin (for initial setup)
    default_admin_username: str = "admin"
    default_admin_password: str = "admin123"
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )


settings = Settings()
