from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # -----------------------------------------------------
    # Application
    # -----------------------------------------------------
    APP_NAME: str = "MediAssist AI"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"

    # -----------------------------------------------------
    # API Keys
    # -----------------------------------------------------
    OPENAI_API_KEY: str = ""
    HF_TOKEN: str = ""

    # -----------------------------------------------------
    # Model Configuration
    # -----------------------------------------------------
    QA_MODEL: str = "gpt-4.1-mini"
    SUMMARIZATION_MODEL: str = "facebook/bart-large-cnn"
    CLASSIFICATION_MODEL: str = "distilbert-base-uncased"
    IMAGE_MODEL: str = "microsoft/resnet-50"

    # -----------------------------------------------------
    # Logging
    # -----------------------------------------------------
    LOG_LEVEL: str = "INFO"

    # -----------------------------------------------------
    # LLM Parameters
    # -----------------------------------------------------
    TEMPERATURE: float = 0.2
    MAX_TOKENS: int = 1024

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings():
    return Settings()