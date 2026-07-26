from pydantic import ConfigDict
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "Rango Meal & Grocery Planner"
    VERSION: str = "0.1.0"
    API_V1_STR: str = "/api"
    DATABASE_URL: str = "sqlite:///./rango.db"

    model_config = ConfigDict(case_sensitive=True)


settings = Settings()
