from fastapi import APIRouter
from pydantic import BaseModel
import httpx

class LogsCreate(BaseModel):
    request_id:str
    method: str
    endpoint: str
    ip: str|None = None

router = APIRouter()

@router.get("/status_Payment_service")
async def get_user():
    # Создаём асинхронный клиент
    async with httpx.AsyncClient() as client:
        # Отправляем GET-запрос к внешнему API
        response = await client.get("http://payment_service:8000/health")
        # Возвращаем JSON-ответ, преобразованный в Python-объект
        return response.json()

@router.post ("/logs")
async def post_logs(data: LogsCreate):
    print (data.model_dump(),flush=True)
    return "Log ok"