from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine, AsyncSession
from sqlalchemy.ext.declarative import declarative_base
from .config import settings

DATABASE_URL = (f'postgresql+asyncpg://{settings.database_username}:'
                f'{settings.database_password}@{settings.database_hostname}:'
                f'{settings.database_port}/{settings.database_name}')

engine = create_async_engine(DATABASE_URL, echo=True)

AsyncSession = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

Base = declarative_base()


async def get_db():
    async with AsyncSession() as session:
        yield session




