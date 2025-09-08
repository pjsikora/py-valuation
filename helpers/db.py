from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker, session
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from config import settings

class Base(DeclarativeBase):
    pass

engine = create_async_engine(
    url=settings.db_url
    )

async def get_session(): 
    async_session = async_sessionmaker(bind=engine, expire_on_commit=False)
    yield async_session
    
    
session = session
    
async def init_db():
    async with engine.begin() as conn:
        from helpers.models import Estimation
        await conn.run_sync(Base.metadata.create_all)
