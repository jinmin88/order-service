from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import init_db
from app.dependencies import close_redis, init_redis
from app.routers import orders, products


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    await init_redis()
    yield
    await close_redis()


app = FastAPI(title="Order Management Service", lifespan=lifespan)

app.include_router(products.router, prefix="/api", tags=["products"])
app.include_router(orders.router, prefix="/api", tags=["orders"])


@app.get("/health")
async def health_check():
    return {"status": "ok"}
