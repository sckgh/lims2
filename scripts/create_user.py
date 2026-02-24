"""Create an admin user directly in the database."""
import asyncio
import bcrypt
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select
from lims.config import settings
from lims.models.auth import User

async def main():
    engine = create_async_engine(settings.database_url)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    hashed = bcrypt.hashpw(b"admin2024", bcrypt.gensalt()).decode()
    async with async_session() as session:
        result = await session.execute(select(User).where(User.username == "admin"))
        if result.scalar_one_or_none():
            print("User 'admin' already exists")
            return
        user = User(
            username="admin",
            email="admin@lims.local",
            hashed_password=hashed,
            full_name="Admin User",
        )
        session.add(user)
        await session.commit()
        print("User 'admin' created successfully!")
    await engine.dispose()

asyncio.run(main())
