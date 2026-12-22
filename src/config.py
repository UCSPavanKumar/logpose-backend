from pathlib import Path
from pydantic_settings import BaseSettings,SettingsConfigDict

class Settings(BaseSettings):
    DATABASE_URL:str
    MENUS_URL:str
    JWT_SECRET_KEY:str
    JWT_ALGORITHM:str
    VERIFY_TOKEN:str
    RAZR_TEST_KEY_ID:str
    RAZR_TEST_KEY_SECRET:str
    PAYMENTS_JSON_PATH:str=str(Path(__file__).parent.parent / 'data' / 'payments.json')
    model_config = SettingsConfigDict(
        env_file  = Path(__file__).parent / '.env',
        extra="ignore"
    )

Config = Settings()
