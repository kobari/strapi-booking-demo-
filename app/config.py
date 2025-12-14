from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """アプリケーション設定"""
    strapi_url: str = "http://localhost:1337"
    strapi_api_token: str = ""
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

