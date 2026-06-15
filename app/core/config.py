from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_ignore_empty=True)

    app_env: str = "dev"
    database_url: str = "postgresql+psycopg://auditflow:auditflow@localhost:5432/auditflow"
    redis_url: str = "redis://localhost:6379/0"
    rate_limit_per_minute: int = 60


rate_limit_per_minute: int = 60

settings = Settings()
