import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Load .env from the backend directory
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    DATABASE_URL: str = "mysql+pymysql://root:yourpassword@localhost:3306/track_your_artha"
    APP_NAME: str = "TrackYourArtha"
    DEBUG: bool = True

    class Config:
        env_file = ".env"


settings = Settings()
