from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    gemini_api_key: SecretStr
    supabase_db_url: SecretStr

    # best-p6
    gen_model: str = "gemini-3.8-flash"
    embed_model: str = "gemini-embedding-2"
    embed_dim: int = 768
    strategy: str = "headsent2-150-o0-tsection"
    top_k: int = 5
    gate_threshold: float = 0.631

    # all users together, per instance
    rate_limit_per_minute: int = 10
    rate_limit_per_day: int = 200


settings = Settings()
