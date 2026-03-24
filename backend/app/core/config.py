"""Application configuration."""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    APP_NAME: str = "NetBack"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Database (SQLite for testing, PostgreSQL for production)
    DATABASE_URL: str = "sqlite+aiosqlite:///./netback.db"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    
    # Backup settings
    BACKUP_ROOT_PATH: str = "/data/backups"
    MAX_BACKUP_HISTORY: int = 100  # Keep last N backups per device
    
    # Scheduler
    SCHEDULER_ENABLED: bool = True
    DEFAULT_BACKUP_SCHEDULE: str = "0 2 * * *"  # Daily at 2 AM
    
    # Network timeouts
    SSH_TIMEOUT: int = 30
    TELNET_TIMEOUT: int = 30
    
    # Alerts
    ALERT_EMAIL_ENABLED: bool = False
    ALERT_EMAIL_SMTP_HOST: Optional[str] = None
    ALERT_EMAIL_SMTP_PORT: int = 587
    ALERT_EMAIL_USERNAME: Optional[str] = None
    ALERT_EMAIL_PASSWORD: Optional[str] = None
    ALERT_EMAIL_FROM: Optional[str] = None
    ALERT_EMAIL_TO: Optional[str] = None
    
    # Webhook alerts
    ALERT_WEBHOOK_ENABLED: bool = False
    ALERT_WEBHOOK_URL: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()