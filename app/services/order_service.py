import logging
import time
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy.future import select

from app.models import Order, OrderItem, OrderStatus
from app.schemas import OrderCreate
from app.services.inventory_service import deduct_stock
from app.utils.pricing import apply_discount, calculate_item_total

logger = logging.getLogger(__name__)


def generate_order_number() -> str:
    """Generate a unique order number based on current timestamp."""
    # BUG #8: second-level precision — orders created in the same second collide
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    return f"ORD-{timestamp}"


async def notify_order_created(order_id: int):
    """Send notification when order is created (e.g., email, webhook)."""
    logger.info(f"Sending notification for order {order_id}")
    # In production, this would call an external notification service
    await _send_notification(order_id)


async def _send_notification(order_id: int):
    """Internal notification sender."""
    logger.info(f"Notification sent for order {order_id}")


async def create_order(order_data: OrderCreate, db: AsyncSession) -> Order:
    order = Order(
        order_number=generate_order_number(),
        customer_name=order_data.customer_name,
        customer_email=order_data.customer_email,
        status=OrderStatus.PENDING,
        discount_rate=order_data.discount_rate,
    )
    db.add(order)
    await db.flush()

    total = 0.0
    for item_data in order_data.items:
        product = await deduct_stock(item_data.product_id, item_data.quantity, db)

        item_total = calculate_item_total(product.price, item_data.quantity)
        order_item = OrderItem(
            order_id=order.id,
            product_id=item_data.product_id,
            quantity=item_data.quantity,
            unit_price=product.price,
        )
        db.add(order_item)
        total += item_total

    if order_data.discount_rate > 0:
        total = apply_discount(total, order_data.discount_rate)

    order.total_amount = total
    await db.commit()

    # BUG #7a: forgot await — coroutine is created but never executed
    notify_order_created(order.id)

    # BUG #7b: using sync time.sleep in async context — blocks the event loop
    time.sleep(0.1)

    result = await db.execute(
        select(Order).options(selectinload(Order.items)).where(Order.id == order.id)
    )
    return result.scalar_one()
