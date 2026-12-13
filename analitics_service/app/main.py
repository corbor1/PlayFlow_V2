from contextlib import asynccontextmanager
from fastapi import FastAPI
import httpx
from app.api.provider import router as provider

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🌐 Server started at http://127.0.0.1:8000/docs")
    yield
    print("Приложение останавливается: освобождаем ресурсы")

app = FastAPI(lifespan=lifespan)

app.include_router(provider)
