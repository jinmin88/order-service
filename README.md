# Order Management Service — Coding Assessment

## Overview

This is a FastAPI-based microservice for managing products and orders. The service includes product catalog management, order creation with inventory tracking, discount calculations, and Redis caching.

**Tech Stack:** Python 3.12 / FastAPI / SQLAlchemy (async) / Pydantic v2 / Redis / SQLite

---

## Getting Started

### Option A: Docker (Recommended)

```bash
docker-compose up --build
```

The API will be available at `http://localhost:8000`. Swagger docs at `http://localhost:8000/docs`.

### Option B: Local Setup

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Start Redis (required for caching)
# macOS: brew services start redis
# Linux: sudo systemctl start redis

uvicorn app.main:app --reload
```

### Running Tests

```bash
pytest -v
```

---

## Tasks

You are allowed and encouraged to use AI tools (e.g., Claude, Copilot, ChatGPT) to assist you.

### Task 1: Bug Fixing (60 min recommended)

This codebase contains **8 known issues** spanning multiple categories:

- Logic errors
- REST API design violations
- Data type / precision issues
- Concurrency bugs
- Security vulnerabilities
- Cache consistency problems
- Async programming mistakes
- ID / uniqueness issues

**Instructions:**

1. Run the test suite (`pytest -v`) and observe which tests fail
2. Investigate the codebase to identify all 8 issues
3. Fix each bug with a proper solution (not just a workaround)
4. Ensure all existing tests pass after your fixes
5. Note: some bugs may NOT be caught by existing tests — you need to find them through code review

### Task 2: Feature Implementation (60 min recommended)

You received the following message from your PM:

> **From:** PM Sarah
> **Subject:** Urgent — Order Cancellation Feature Request
>
> Hi team,
>
> We've been getting a lot of complaints from customers who can't cancel their orders. Management wants this shipped ASAP.
>
> Here's what we need:
> - Customers should be able to cancel confirmed orders
> - If they cancel early enough, full refund. If they wait too long, we charge a cancellation fee (you decide the exact policy — just make it reasonable)
> - Cancelled orders should restore the product inventory
>
> Heads up: billing team had an incident last quarter where refunds got processed multiple times for the same order. Please make sure that doesn't happen again.
>
> Thanks,
> Sarah

**Your task:**

Design and implement this feature. There is no predefined API spec — you decide the endpoint design, response format, and refund policy. Your implementation should integrate cleanly with the existing codebase.

Write tests for your implementation.

---

## Evaluation Criteria

| Category | Weight | Description |
|----------|--------|-------------|
| Bug Fix Quality | 35% | Completeness, correctness, and depth of fixes |
| Requirements Analysis & API Design | 25% | Can you distill a vague request into a sound technical design? |
| Feature Implementation & Integration | 25% | Does your code reuse existing services or reinvent the wheel? |
| Code Quality & Edge Cases | 15% | Readability, consistency, robustness |

---

## Project Structure

```
order-service/
├── app/
│   ├── main.py              # FastAPI app with lifespan
│   ├── config.py             # App configuration
│   ├── database.py           # Async SQLAlchemy setup
│   ├── models.py             # ORM models (Product, Order, OrderItem)
│   ├── schemas.py            # Pydantic request/response schemas
│   ├── dependencies.py       # Shared dependencies (DB, Redis)
│   ├── routers/
│   │   ├── orders.py         # Order endpoints
│   │   └── products.py       # Product endpoints
│   ├── services/
│   │   ├── order_service.py  # Order business logic
│   │   ├── inventory_service.py  # Stock management
│   │   └── cache_service.py  # Redis caching layer
│   └── utils/
│       └── pricing.py        # Pricing & discount calculations
├── tests/
│   ├── conftest.py           # Test fixtures
│   ├── test_orders.py        # Order endpoint tests
│   ├── test_products.py      # Product endpoint tests
│   └── test_pricing.py       # Pricing unit tests
├── requirements.txt
├── Dockerfile
└── docker-compose.yml
```

---

Good luck!
