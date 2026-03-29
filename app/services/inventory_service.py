from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models import Product


# BUG #4: Race condition — no locking, read-then-write without SELECT FOR UPDATE
async def deduct_stock(product_id: int, quantity: int, db: AsyncSession) -> Product:
    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalar_one_or_none()

    if not product:
        raise HTTPException(status_code=404, detail=f"Product {product_id} not found")

    if not product.is_active:
        raise HTTPException(status_code=400, detail=f"Product {product_id} is no longer available")

    if product.stock < quantity:
        raise HTTPException(
            status_code=400,
            detail=f"Insufficient stock for product {product_id}: requested {quantity}, available {product.stock}",
        )

    product.stock -= quantity
    return product


async def restore_stock(product_id: int, quantity: int, db: AsyncSession) -> Product:
    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalar_one_or_none()

    if not product:
        raise HTTPException(status_code=404, detail=f"Product {product_id} not found")

    product.stock += quantity
    return product
