from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.routes import router as api_router
from src.services.redis_client import redis_pool
from src.utils import load_env

load_env()

@asynccontextmanager
async def lifespan(_):
    yield
    await redis_pool.aclose()


app = FastAPI(
    title="Ujad Camisas API",
    description="API para o sistema de gerenciamento de camisas da Ujad.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)
