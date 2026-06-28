from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from shared.config import settings
from shared.database import close_db, init_db
from user_service.api.v1 import v1_router
from user_service.core.exceptions import AppError


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    host = "localhost"
    port = 8000
    print(f"\nDocs:   http://{host}:{port}/docs")
    print(f"ReDoc:  http://{host}:{port}/redoc")
    yield
    await close_db()


app = FastAPI(
    title=settings.project_name,
    version="0.1.0",
    lifespan=lifespan,
)
app.include_router(v1_router)


@app.exception_handler(IntegrityError)
async def db_integrity_error_handler(request: Request, exc: IntegrityError) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": "Database constraint violation"})


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.message,
            "code": exc.code,
        },
    )


@app.exception_handler(Exception)
async def unhandled_error_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "code": "internal_error",
        },
    )


@app.get("/health")
async def health_check():
    return {"status": "ok"}
