import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Database
    DB_TYPE = os.getenv("DB_TYPE", "sqlite")
    DB_NAME = os.getenv("DB_NAME", "finanzas_personales")

    # MySQL Config
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", 3306))
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    DB_DATABASE = os.getenv("DB_DATABASE", "finanzas_db")

    # App
    APP_TITLE = os.getenv("APP_TITLE", "Gestor de Finanzas")
    APP_THEME = os.getenv("APP_THEME", "light")
    DEBUG = os.getenv("DEBUG", "True").lower() == "true"

    @classmethod
    def get_db_url(cls):
        if cls.DB_TYPE == "sqlite":
            return f"sqlite:///data/{cls.DB_NAME}.db"
        elif cls.DB_TYPE == "mysql":
            return f"mysql+mysqlconnector://{cls.DB_USER}:{cls.DB_PASSWORD}@{cls.DB_HOST}:{cls.DB_PORT}/{cls.DB_DATABASE}"
        else:
            raise ValueError(f"Tipo de BD no soportado: {cls.DB_TYPE}")
