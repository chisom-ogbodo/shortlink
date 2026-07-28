

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncEngine, AsyncSession
import redis

from src.config import settings

DATABASE_URL = f"postgresql+psycopg://{settings.DB_USERNAME}:{settings.DB_PASSWORD}@{settings.DB_HOSTNAME}:\
    {settings.DB_PORT}/{settings.DB_NAME}"

engine: AsyncEngine = create_async_engine(DATABASE_URL)

redis_client = redis.Redis(
    decode_responses=True
)

async def get_session():
    async_session: async_sessionmaker[AsyncSession] = async_sessionmaker(engine, expire_on_commit=False)
    async with async_session() as session:
        try:
            yield  session
            await session.commit()
        except Exception as  e: 
            await session.rollback()
            # await engine.dispose()
            raise e
        finally:
            await session.close()

