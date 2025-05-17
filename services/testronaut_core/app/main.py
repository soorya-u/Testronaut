from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
import logging

from testronaut_core.app.routes.webhook import webhook_router

logger = logging.getLogger(__name__)
app = FastAPI()

app.include_router(webhook_router)


@app.exception_handler(HTTPException)
async def custom_http_exception_handler(_: Request, exc: HTTPException):
    logger.error(f"Something went wrong: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": "Something went Wrong!"},
    )