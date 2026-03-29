import pytest


@pytest.mark.asyncio
class TestCreateProduct:
    async def test_create_product(self, client):
        response = await client.post(
            "/api/products",
            json={
                "name": "Test Product",
                "description": "A test product",
                "price": 49.99,
                "stock": 100,
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Test Product"
        assert data["price"] == 49.99


@pytest.mark.asyncio
class TestGetProduct:
    async def test_get_product(self, client, sample_products):
        response = await client.get(f"/api/products/{sample_products[0].id}")
        assert response.status_code == 200
        assert response.json()["name"] == "Laptop"

    async def test_get_product_not_found(self, client):
        response = await client.get("/api/products/99999")
        assert response.status_code == 404


@pytest.mark.asyncio
class TestListProducts:
    async def test_list_products(self, client, sample_products):
        response = await client.get("/api/products")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 4

    async def test_list_products_with_pagination(self, client, sample_products):
        response = await client.get("/api/products?skip=0&limit=2")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2


@pytest.mark.asyncio
class TestSearchProducts:
    async def test_search_products(self, client, sample_products):
        response = await client.get("/api/products/search/?keyword=Laptop")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1

    async def test_search_no_results(self, client, sample_products):
        response = await client.get("/api/products/search/?keyword=NonExistent")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 0

    async def test_search_sql_injection_attempt(self, client, sample_products):
        """BUG #5: This test demonstrates SQL injection vulnerability.
        A safe implementation should handle this input without error.
        """
        # This payload attempts to break out of the LIKE clause
        malicious_input = "'; DROP TABLE products; --"
        response = await client.get(
            f"/api/products/search/?keyword={malicious_input}"
        )
        # A secure implementation should return 200 with no results
        # The buggy implementation may raise a 500 error
        assert response.status_code == 200


@pytest.mark.asyncio
class TestUpdateProduct:
    async def test_update_product(self, client, sample_products):
        response = await client.put(
            f"/api/products/{sample_products[0].id}",
            json={"price": 899.99},
        )
        assert response.status_code == 200
        assert response.json()["price"] == 899.99

    async def test_update_product_not_found(self, client):
        response = await client.put(
            "/api/products/99999",
            json={"price": 10.0},
        )
        assert response.status_code == 404
