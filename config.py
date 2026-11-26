from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="API_START_")

    operations_file: Path = Path(__file__).resolve().parent / "data" / "operations.json"


settings = Settings()
