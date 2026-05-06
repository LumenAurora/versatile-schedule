import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Application settings."""

    # App
    APP_NAME: str = "Personal Efficiency System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./efficiency.db")

    # Email (for notifications)
    SMTP_SERVER: str = os.getenv("SMTP_SERVER", "")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USERNAME: str = os.getenv("SMTP_USERNAME", "")
    SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "")
    EMAIL_FROM: str = os.getenv("EMAIL_FROM", "")

    # Sync
    SYNC_DEVICE_ID: str = os.getenv("SYNC_DEVICE_ID", "local-device")


settings = Settings()
