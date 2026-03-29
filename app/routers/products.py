from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.database import get_db
from app.dependencies import get_redis
from app.models import Product
from app.schemas import ProductCreate, ProductResponse, ProductUpdate
from app.services.cache_service import get_product_cache, set_product_cache

router = APIRouter()


@router.post("/products", response_model=ProductResponse, status_code=201)
async def create_product(product: ProductCreate, db: AsyncSession = Depends(get_db)):
    db_product = Product(**product.model_dump())
    db.add(db_product)
    await db.commit()
    await db.refresh(db_product)
    return db_product


@router.get("/products", response_model=List[ProductResponse])
async def list_products(
    skip: int = 0,
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Product).offset(skip).limit(limit))
    return result.scalars().all()


@router.get("/products/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: int,
    db: AsyncSession = Depends(get_db),
    redis=Depends(get_redis),
):
    cached = await get_product_cache(redis, product_id)
    if cached:
        return cached

    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    await set_product_cache(redis, product_id, ProductResponse.model_validate(product).model_dump())
    return product


@router.put("/products/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: int,
    product_update: ProductUpdate,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    update_data = product_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(product, field, value)

    await db.commit()
    await db.refresh(product)
    # NOTE: no cache invalidation here — related to BUG #6
    return product


@router.get("/products/search/")
async def search_products(
    keyword: str,
    db: AsyncSession = Depends(get_db),
):
    # BUG #5: SQL injection — using f-string to build query
    query = f"SELECT * FROM products WHERE name LIKE '%{keyword}%'"
    result = await db.execute(text(query))
    rows = result.fetchall()
    return [dict(row._mapping) for row in rows]
