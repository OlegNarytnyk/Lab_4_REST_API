from motor.motor_asyncio import AsyncIOMotorClient
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    mongo_url: str = "mongodb://mongo_admin:password@mongo_db:27017"
    mongo_db_name: str = "books"

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()

client = AsyncIOMotorClient(settings.mongo_url)
database = client[settings.mongo_db_name]


async def get_database():
    return database
