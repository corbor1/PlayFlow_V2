# import bcrypt
from app.core.db import engine
from app.models.models import Base


# salt = bcrypt.gensalt()
# print (salt)
# password_bytes = "test".encode("utf-8")   # plain-text пароль
# print (f"Переменная password_bytes = {password_bytes}")
# hashed = bcrypt.hashpw(password_bytes, salt)
# print (f"Переменная hashed = {hashed}")

# password_hash_str = hashed.decode("utf-8")
# print (f"Переменная password_hash_str = {password_hash_str}")

async def dr_table ():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    return {"status": "tables drop_all"}


async def cr_table ():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    return {"status": "tables created"}

async def reset_tables():
    await dr_table()
    await cr_table()

if __name__ == "__main__":
    import asyncio
    asyncio.run(reset_tables())