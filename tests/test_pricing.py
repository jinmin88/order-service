import pytest

from app.utils.pricing import apply_discount, calculate_item_total, calculate_order_total


class TestApplyDiscount:
    def test_20_percent_discount(self):
        """A 20% discount on $100 should yield $80."""
        result = apply_discount(100.0, 0.2)
        assert result == 80.0  # Will FAIL due to BUG #1: returns 120.0

    def test_no_discount(self):
        result = apply_discount(100.0, 0.0)
        assert result == 100.0

    def test_50_percent_discount(self):
        result = apply_discount(200.0, 0.5)
        assert result == 100.0  # Will FAIL due to BUG #1: returns 300.0

    def test_full_discount(self):
        result = apply_discount(100.0, 1.0)
        assert result == 0.0  # Will FAIL due to BUG #1: returns 200.0


class TestCalculateItemTotal:
    def test_single_item(self):
        assert calculate_item_total(10.0, 1) == 10.0

    def test_multiple_items(self):
        assert calculate_item_total(25.50, 3) == 76.50


class TestCalculateOrderTotal:
    def test_simple_order(self):
        items = [
            {"unit_price": 10.0, "quantity": 2},
            {"unit_price": 5.0, "quantity": 3},
        ]
        assert calculate_order_total(items) == 35.0

    def test_floating_point_precision(self):
        """This test exposes float precision issues (BUG #3).
        With proper Decimal arithmetic, this should be exact.
        """
        items = [
            {"unit_price": 0.1, "quantity": 1},
            {"unit_price": 0.2, "quantity": 1},
        ]
        result = calculate_order_total(items)
        # This specific case passes due to round(), but demonstrates the issue
        assert result == 0.3

    def test_precision_edge_case(self):
        """A more aggressive precision test that round(2) cannot save."""
        items = [
            {"unit_price": 33.33, "quantity": 3},  # 99.99
            {"unit_price": 0.01, "quantity": 1},    # 0.01
        ]
        result = calculate_order_total(items)
        assert result == 100.0  # Will FAIL: float gives 99.99999...97 -> rounds to 100.0? Actually let's use a worse case

    def test_many_small_amounts(self):
        """Accumulating many small float values causes drift."""
        items = [{"unit_price": 0.01, "quantity": 1} for _ in range(1000)]
        result = calculate_order_total(items)
        assert result == 10.0  # May fail due to accumulated float error
