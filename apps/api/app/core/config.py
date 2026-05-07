from functools import lru_cache
from typing import Any

from pydantic import AliasChoices, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
	"""Application settings loaded from environment variables."""

	model_config = SettingsConfigDict(
		env_file=(".env", ".env.local"),
		env_file_encoding="utf-8",
		extra="ignore",
	)

	app_name: str = Field(
		default="Medicine Authentication API",
		validation_alias=AliasChoices("APP_NAME", "SERVICE_NAME"),
	)
	environment: str = Field(default="development", validation_alias="ENVIRONMENT")
	secret_key: str = Field(default="change-me", validation_alias="SECRET_KEY")
	database_url: str = Field(validation_alias="DATABASE_URL")
	redis_url: str | None = Field(
		default=None,
		validation_alias=AliasChoices("UPSTASH_REDIS_REST_URL", "REDIS_URL"),
	)
	redis_token: str | None = Field(
		default=None,
		validation_alias=AliasChoices("UPSTASH_REDIS_REST_TOKEN", "REDIS_TOKEN"),
	)
	nafdac_registry_url: str | None = Field(
		default=None,
		validation_alias=AliasChoices("NAFDAC_REGISTRY_URL", "NAFDAC_WEBSITE_URL"),
	)
	cors_origins: str | list[str] = Field(
		default_factory=lambda: ["http://localhost:5173", "http://127.0.0.1:5173"],
		validation_alias=AliasChoices("CORS_ORIGINS", "VITE_ALLOWED_ORIGINS"),
	)
	api_v1_prefix: str = Field(default="/api/v1", validation_alias="API_V1_PREFIX")
	cache_ttl_seconds: int = Field(default=3600, validation_alias="CACHE_TTL_SECONDS")

	@field_validator("cors_origins", mode="before")
	@classmethod
	def parse_cors_origins(cls, value: Any) -> list[str]:
		if value is None:
			return []
		if isinstance(value, str):
			return [origin.strip() for origin in value.split(",") if origin.strip()]
		if isinstance(value, (list, tuple, set)):
			return [str(origin).strip() for origin in value if str(origin).strip()]
		raise TypeError("cors_origins must be a string or a sequence of strings")

	@property
	def is_production(self) -> bool:
		return self.environment.lower() == "production"

	@property
	def is_debug(self) -> bool:
		return not self.is_production

	@property
	def redis_rest_url(self) -> str | None:
		return self.redis_url

	@property
	def redis_rest_token(self) -> str | None:
		return self.redis_token


@lru_cache(maxsize=1)
def get_settings() -> Settings:
	return Settings()


settings = get_settings()
