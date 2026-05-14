# Scrap Product Data (Async Django REST)

A high-performance, fully asynchronous Django REST API designed to scrape product data from e-commerce websites, track price fluctuations, and provide deep analytics. Built with **Django 6.0** and **adrf**.

---

## Table of Contents
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Database Schema](#-database-schema)
- [Mandatory Requirements](#-mandatory-requirements)
- [Edge Cases Handled](#-edge-cases-handled)
- [Setup Instructions](#-setup-instructions)
- [API Documentation](#-api-documentation)

---

## Features
*   **Real-time Async Scraping:** Non-blocking scraping engine with timeout protection.
*   **Price History Tracking:** Automatically logs price changes and calculates drops.
*   **Advanced Analytics:** Reports on top price drops, cross-site duplicates, and stale data.
*   **Concurrency Control:** Prevents multiple simultaneous scrape requests for the same source.

---

## Tech Stack
*   **Framework:** Django 6.0
*   **API Engine:** Django REST Framework + `adrf` (Async DRF)
*   **Database:** SQLite (Async ORM utilized) 
*   **Server:** Uvicorn (ASGI)

---

## Database Schema
As required, here is the schema breakdown:

1. **Website**: Stores the source URL and the `is_scraping` lock flag.
2. **Product**: Stores the core data (SKU, Title, Price, Stock Status).
3. **PriceHistory**: Stores a timeline of price changes for every product.

---

## Mandatory Requirements
*   **Async Def & ORM:** All views use `async def` and Django async ORM methods (`aget`, `asave`, etc.).
*   **Status Codes:** Returns proper HTTP status codes (200, 400, 404, 409).
*   **404 Handling:** Robust error handling for non-existent records.
*   **Validation:** Input is strictly validated using DRF Serializers.
*   **Pure JSON:** Exclusively returns JSON responses.

---

## Edge Cases Handled
In compliance, the system handles:
*   **Website Timeout:** Wrapped in `asyncio.wait_for` to prevent hanging.
*   **Duplicate Products:** SKU-based deduplication before database entry.
*   **Concurrency:** Implemented a locking mechanism (`is_scraping`) to prevent race conditions during scrape requests.

---

## Setup Instructions

1. **Clone the repo:**
   ```bash
   git clone https://github.com/zaheerfarman/scrap_product.git
   cd funsol
   ```

2. **Setup Virtual Environment:**
   ```bash
    python -m venv env
    env\Scripts\activate
   ```

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Migrations:**
   ```bash
    python manage.py makemigrations
    python manage.py migrate
   ```

5. **Run ASGI Server:**
   ```bash
    uvicorn funsol.asgi:application --reload
    ```

---


## API Documentation

### 1. Trigger Scrape
**Endpoint:** `POST /api/scrape/`  
**Description:** Initiates an asynchronous scraping task for a specific website.  

**Request Body:**
```json
{
    "website_id": 1
}
```

**Success Response (200 OK):**
```json
{
    "status": "success",
    "summary": {
        "created": 20,
        "updated": 0
    }
}
```


### 2. Analytics Report (Custom Async View)
**Endpoint:** `GET /api/analytics/`  
**Description:** Returns complex data insights, including price drops, stale data, and cross-site duplicates.

**Example Request:**
`GET http://127.0.0.1:8000/api/analytics/`

**Example Response (JSON):**
```json
{
    "top_5_most_changed": [],
    "not_updated_24h": [],
    "website_avg_prices": [
        { "name": "Dummy Books", "average_price": 34.5576 }
    ],
    "price_drops_below_avg": [],
    "duplicate_titles_cross_site": []
}
```

### 3. Product CRUD Operations (Async)

The `ProductViewSet` inherits from `adrf.viewsets.ModelViewSet`, making all standard CRUD actions non-blocking and compatible with ASGI servers.

| Action | Method | Endpoint | Description |
| :--- | :--- | :--- | :--- |
| **List All** | `GET` | `/api/products/` | Returns a paginated list of all products. |
| **Create** | `POST` | `/api/products/` | Creates a new product record. |
| **Retrieve** | `GET` | `/api/products/{id}/` | Returns details of a specific product by ID. |
| **Update** | `PUT` | `/api/products/{id}/` | Updates all fields of an existing product. |
| **Partial Update**| `PATCH` | `/api/products/{id}/` | Updates specific fields of a product. |
| **Delete** | `DELETE` | `/api/products/{id}/` | Permanently removes a product from the database. |

---

#### Example: Create a Product (POST)
**Endpoint:** `/api/products/`  
**Payload:**
```json
{
    "sku": "sdbshbchcb",
    "title": "Dummy Product",
    "price": "4859.45",
    "stock_status": "In Stock",
    "website": 1
}
```

---