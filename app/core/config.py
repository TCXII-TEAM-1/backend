from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    SECRET_KEY: str = "votre_cle_secrete_super_longue_et_complexe_changez_moi_en_production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    DATABASE_URL: str = "sqlite:///./call_center.db"
    
    class Config:
        env_file = ".env"

settings = Settings()