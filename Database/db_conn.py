from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from .config import Settings
from .models import Base

settings = Settings()
DATABASE_URL = settings.database_url
engine = create_async_engine(DATABASE_URL, echo=True)

async_session_maker = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    )

async def get_session() -> AsyncSession:
    '''FastAPI Depends'''
    async with async_session_maker() as session:
        yield session


async def create_all_tables() -> None:
    '''
    Создает все таблицы
    '''
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)