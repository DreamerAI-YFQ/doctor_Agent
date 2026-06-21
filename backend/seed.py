import asyncio
import bcrypt
from sqlalchemy import select, text
from app.database import async_session_maker, engine


async def seed_demo_users():
    password = "password123"
    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    async with async_session_maker() as session:
        result = await session.execute(
            text("SELECT id FROM users WHERE username = :username"),
            {"username": "doctor1"}
        )
        existing = result.fetchone()

        if existing:
            print("[Seed] demo user 'doctor1' already exists")
            return

        await session.execute(
            text("""
                INSERT INTO users (username, hashed_password, role, clinic_name, created_at, updated_at)
                VALUES (:username, :hashed_password, :role, :clinic_name, NOW(), NOW())
            """),
            {
                "username": "doctor1",
                "hashed_password": hashed,
                "role": "doctor",
                "clinic_name": "演示诊所",
            }
        )
        await session.commit()
        print("[Seed] demo user 'doctor1' created")


if __name__ == "__main__":
    asyncio.run(seed_demo_users())
