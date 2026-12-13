import structlog
import uuid
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import FastAPI, Request, Response
from app.api.auth import router as auth 
from app.api.tranzaction import router as transaction 
from app.api.CT_DT import router_db as router_db
from app.api.status_service import router as status_service
from contextlib import asynccontextmanager
from app.integrations.structlog.funct_log import loging_middleware

class RequestIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())

        request.state.request_id = request_id
        request.state.logger = structlog.get_logger().bind(
            request_id=request_id
        )

        response = await call_next(request)

        response.headers["X-Request-ID"] = request_id

        return response

    
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🌐 Server started at http://127.0.0.1:8000/docs")
    yield
    print("Приложение останавливается: освобождаем ресурсы")

app = FastAPI(lifespan=lifespan)
app.middleware("http")(loging_middleware)

app.add_middleware(RequestIDMiddleware)
app.include_router(status_service)
app.include_router(auth)
app.include_router(router_db)
app.include_router(transaction)