from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

HERE = Path(__file__).parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=HERE / ".env")

    model_path: Path
    model_card_path: Path
    onnx_threads: int
    min_confidence: float
    default_confidence: float
    max_upload_mb: int
    static_dir: Path


@lru_cache
def get_settings() -> Settings:
    return Settings()
