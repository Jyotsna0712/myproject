<<<<<<< HEAD
# ecommerce_price_comaprison
=======
# Smart Price Comparator

Smart Price Comparator is a Django + Django REST Framework web application that searches for a product and compares prices from Amazon and Flipkart.

## Features

- Product search across multiple websites
- Separate scraper modules:
  - `comparator/services/amazon_scraper.py`
  - `comparator/services/flipkart_scraper.py`
- Price comparison table with:
  - Lowest price highlight
  - Best deal badge
  - Price difference calculation
- Offers display (bank discount / exchange / coupon style notes)
- Data persistence:
  - `Product` model for searches
  - `PriceEntry` model for historical records
- API endpoints:
  - `GET /api/search/?query=<product_name>`
  - `GET /api/recent-searches/`
- Sorting and filtering in UI
- Graceful error handling and demo fallback data when scraping fails

## Project Structure

```text
smart_price_comparator/
├── comparator/
│   ├── services/
│   │   ├── amazon_scraper.py
│   │   ├── flipkart_scraper.py
│   │   └── comparator_service.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── forms.py
│   └── serializers.py
├── smart_price_comparator/
│   ├── settings.py
│   └── urls.py
├── templates/comparator/search.html
├── manage.py
└── requirements.txt
```

## Installation

1. Create and activate virtual environment (recommended):

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\activate
   ```

2. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

3. Apply migrations:

   ```powershell
   python manage.py makemigrations
   python manage.py migrate
   ```

4. Run server:

   ```powershell
   python manage.py runserver
   ```

5. Open browser:
   - UI: <http://127.0.0.1:8000/search/>
   - API Search: <http://127.0.0.1:8000/api/search/?query=iphone>

## Notes on Scraping

- E-commerce websites may block scraping requests.
- The app uses request headers/user-agent to reduce immediate blocking.
- If live scraping fails, the app returns sample demo data so UI/API remains functional.

## Sample Working Demo Data

When live scrape is blocked, demo results include:

- Amazon listing with discounted price and bank offer
- Flipkart listing with discounted price and exchange offer

This ensures comparison, best deal badge, and price difference logic can be tested consistently.
>>>>>>> f61fbd3 (Initial commit)
