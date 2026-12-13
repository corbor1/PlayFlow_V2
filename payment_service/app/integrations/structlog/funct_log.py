import time
import httpx
from fastapi import Request


async def loging_middleware(request: Request, call_next):
    request_id = request.state.request_id

    log = request.state.logger.bind(
        method=request.method,
        endpoint=request.url.path,
        ip=request.client.host if request.client else None
    )

    request.state.logger = log

    log.info("request_started")

    start = time.perf_counter()

    try:
        response = await call_next(request)
    except Exception:
        log.exception("request_failed")
        raise

    elapsed = time.perf_counter() - start

    data = {
        "request_id": request_id,
        "method": request.method,
        "endpoint": request.url.path,
        "ip": request.client.host if request.client else None
    }

    try:
        await data_send_log(data)
    except httpx.HTTPError:
        log.exception("log_send_failed")

    log.info(
        "request_finished",
        status_code=response.status_code,
        duration=round(elapsed, 4)
    )

    return response


async def data_send_log(data: dict):
    async with httpx.AsyncClient(timeout=3) as client:
        response = await client.post(
            "http://analitics_service:8001/logs",
            json=data
        )

        response.raise_for_status()
