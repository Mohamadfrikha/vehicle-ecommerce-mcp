from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient
from models import all_models
import os

async def init_db():
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    client = AsyncIOMotorClient(MONGO_URI)
    await init_beanie(
        database=client["auto_agent_db"],
        document_models=all_models
    )
    return client