from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration loaded from environment variables or ``.env``."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    project_root: Path = Path(__file__).resolve().parents[2]
    database_url: str = "postgresql+psycopg://spi:spi-local-only@localhost:5432/spi"
    s3_endpoint_url: str = "http://localhost:9000"
    s3_access_key: str = "spiadmin"
    s3_secret_key: str = "spi-local-secret"
    s3_bucket: str = "spi"
    aws_region: str = "ap-southeast-3"
    dask_scheduler_address: str | None = None
    api_cors_origins: str = "http://localhost:5173"

    @property
    def raw_dir(self) -> Path:
        return self.project_root / "data" / "raw"

    @property
    def curated_dir(self) -> Path:
        return self.project_root / "data" / "curated"

    @property
    def catalog_dir(self) -> Path:
        return self.project_root / "catalog"


@lru_cache
def get_settings() -> Settings:
    return Settings()
