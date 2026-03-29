import pytest
import pytest_asyncio

from app.models import OrderStatus


@pytest.mark.asyncio
class TestCreateOrder:
    async def test_create_order_success(self, client, sample_products):
        response = await client.post(
            "/api/orders",
            json={
                "customer_name": "Alice",
                "customer_email": "alice@example.com",
                "items": [
                    {"product_id": sample_products[0].id, "quantity": 1},
                    {"product_id": sample_products[1].id, "quantity": 2},
                ],
                "discount_rate": 0.0,
            },
        )
        assert response.status_code == 201  # Will FAIL due to BUG #2: returns 200
        data = response.json()
        assert data["customer_name"] == "Alice"
        assert data["status"] == "pending"
        assert len(data["items"]) == 2

    async def test_create_order_with_discount(self, client, sample_products):
        response = await client.post(
            "/api/orders",
            json={
                "customer_name": "Bob",
                "customer_email": "bob@example.com",
                "items": [
                    {"product_id": sample_products[0].id, "quantity": 1},
                ],
                "discount_rate": 0.1,
            },
        )
        data = response.json()
        # BUG #1 makes discount increase the price instead of decreasing
        expected_total = 999.99 * 0.9  # should be ~899.99
        assert data["total_amount"] == pytest.approx(expected_total, abs=0.01)  # Will FAIL

    async def test_create_order_insufficient_stock(self, client, sample_products):
        response = await client.post(
            "/api/orders",
            json={
                "customer_name": "Charlie",
                "customer_email": "charlie@example.com",
                "items": [
                    {"product_id": sample_products[0].id, "quantity": 9999},
                ],
            },
        )
        assert response.status_code == 400

    async def test_create_order_empty_items(self, client):
        response = await client.post(
            "/api/orders",
            json={
                "customer_name": "Dave",
                "customer_email": "dave@example.com",
                "items": [],
            },
        )
        assert response.status_code == 422

    async def test_create_order_reduces_stock(self, client, sample_products):
        initial_stock = sample_products[1].stock  # Mouse: 200
        await client.post(
            "/api/orders",
            json={
                "customer_name": "Eve",
                "customer_email": "eve@example.com",
                "items": [
                    {"product_id": sample_products[1].id, "quantity": 5},
                ],
            },
        )
        # Check stock was reduced
        response = await client.get(f"/api/products/{sample_products[1].id}")
        data = response.json()
        assert data["stock"] == initial_stock - 5


@pytest.mark.asyncio
class TestGetOrder:
    async def test_get_order(self, client, sample_products):
        create_resp = await client.post(
            "/api/orders",
            json={
                "customer_name": "Frank",
                "customer_email": "frank@example.com",
                "items": [{"product_id": sample_products[0].id, "quantity": 1}],
            },
        )
        order_id = create_resp.json()["id"]
        response = await client.get(f"/api/orders/{order_id}")
        assert response.status_code == 200
        assert response.json()["id"] == order_id

    async def test_get_order_not_found(self, client):
        response = await client.get("/api/orders/99999")
        assert response.status_code == 404


@pytest.mark.asyncio
class TestConfirmOrder:
    async def test_confirm_order(self, client, sample_products):
        create_resp = await client.post(
            "/api/orders",
            json={
                "customer_name": "Grace",
                "customer_email": "grace@example.com",
                "items": [{"product_id": sample_products[0].id, "quantity": 1}],
            },
        )
        order_id = create_resp.json()["id"]
        response = await client.patch(f"/api/orders/{order_id}/confirm")
        assert response.status_code == 200
        assert response.json()["status"] == "confirmed"

    async def test_confirm_already_confirmed(self, client, sample_products):
        create_resp = await client.post(
            "/api/orders",
            json={
                "customer_name": "Heidi",
                "customer_email": "heidi@example.com",
                "items": [{"product_id": sample_products[0].id, "quantity": 1}],
            },
        )
        order_id = create_resp.json()["id"]
        await client.patch(f"/api/orders/{order_id}/confirm")
        response = await client.patch(f"/api/orders/{order_id}/confirm")
        assert response.status_code == 400


@pytest.mark.asyncio
class TestOrderNumber:
    async def test_order_has_order_number(self, client, sample_products):
        response = await client.post(
            "/api/orders",
            json={
                "customer_name": "Mallory",
                "customer_email": "mallory@example.com",
                "items": [{"product_id": sample_products[0].id, "quantity": 1}],
            },
        )
        data = response.json()
        assert "order_number" in data
        assert data["order_number"].startswith("ORD-")

    async def test_concurrent_orders_have_unique_numbers(self, client, sample_products):
        """Two orders created quickly should have different order numbers.
        BUG #8: timestamp-based generator produces duplicates within the same second.
        """
        resp1 = await client.post(
            "/api/orders",
            json={
                "customer_name": "User A",
                "customer_email": "a@example.com",
                "items": [{"product_id": sample_products[1].id, "quantity": 1}],
            },
        )
        resp2 = await client.post(
            "/api/orders",
            json={
                "customer_name": "User B",
                "customer_email": "b@example.com",
                "items": [{"product_id": sample_products[1].id, "quantity": 1}],
            },
        )
        order_number_1 = resp1.json()["order_number"]
        order_number_2 = resp2.json()["order_number"]
        # Will FAIL: both get the same timestamp-based order number
        assert order_number_1 != order_number_2


