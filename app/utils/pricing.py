from __future__ import annotations

from typing import List


def apply_discount(price: float, discount_rate: float) -> float:
    """Apply a discount to the given price.

    Args:
        price: Original price
        discount_rate: Discount as a decimal (e.g., 0.2 for 20% off)

    Returns:
        Discounted price
    """
    # BUG #1: should be (1 - discount_rate), currently INCREASES the price
    return price * (1 + discount_rate)


def calculate_item_total(unit_price: float, quantity: int) -> float:
    """Calculate total price for a line item."""
    return unit_price * quantity


def calculate_order_total(items: List[dict]) -> float:
    """Calculate the total for all items in an order.

    Args:
        items: List of dicts with 'unit_price' and 'quantity' keys
    """
    # BUG #3 (partial): using float arithmetic for money
    total = 0.0
    for item in items:
        total += item["unit_price"] * item["quantity"]
    return round(total, 2)
