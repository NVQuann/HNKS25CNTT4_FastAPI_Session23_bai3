import logging
import time
import uuid
from fastapi import Request


logging.basicConfig(level=logging.INFO,format="%(asctime)s - %(levelname)s - %(message)s",)

async def request_middleware(request: Request, call_next):
    request_id = str(uuid.uuid4())
    start_time = time.perf_counter()
    response = await call_next(request)
    process_time = time.perf_counter() - start_time
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Process-Time"] = f"{process_time:.6f}"
    logging.info(
        "Request ID=%s | Method=%s | Path=%s | Status=%s | Time=%.6fs",
        request_id,
        request.method,
        request.url.path,
        response.status_code,
        process_time,
    )
    return response