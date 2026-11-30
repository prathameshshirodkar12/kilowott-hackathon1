from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "WooCRM AI"
    database_url: str = "sqlite:///./woocrm.db"
    secret_key: str = "change-this-development-secret-before-deployment"
    access_token_minutes: int = 480
    cors_origins: str = "http://localhost:5173"
    demo_mode: bool = True
    demo_email: str = "admin@woocrm.ai"
    demo_password: str = "DemoPass123!"
    woo_url: str = ""
    woo_consumer_key: str = ""
    woo_consumer_secret: str = ""
    llm_api_key: str = ""
    llm_base_url: str = "https://api.openai.com/v1"
    llm_model: str = "gpt-4o-mini"
    high_value_threshold: float = 500.0
    inactive_days: int = 90
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()
