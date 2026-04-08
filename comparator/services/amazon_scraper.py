from decimal import Decimal
from urllib.parse import quote_plus

import requests
from bs4 import BeautifulSoup


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}


def _to_decimal(value):
    digits = "".join(ch for ch in value if ch.isdigit() or ch == ".")
    if not digits:
        return None
    return Decimal(digits)


def scrape_amazon(query):
    query = (query or "").strip()
    if not query:
        return []

    search_url = f"https://www.amazon.in/s?k={quote_plus(query)}"
    try:
        response = requests.get(search_url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        query_tokens = [token.lower() for token in query.split() if token.strip()]
        results = []

        for item in soup.select("div[data-component-type='s-search-result']"):
            title_el = item.select_one("h2 span")
            price_whole = item.select_one("span.a-price-whole")
            price_frac = item.select_one("span.a-price-fraction")
            original_el = item.select_one("span.a-price.a-text-price span.a-offscreen")
            link_el = item.select_one("h2 a")

            if not title_el or not price_whole or not link_el:
                continue

            title = title_el.get_text(strip=True)
            title_lower = title.lower()
            if query_tokens and not any(token in title_lower for token in query_tokens):
                continue

            full_price = f"{price_whole.get_text(strip=True)}.{price_frac.get_text(strip=True) if price_frac else '00'}"
            price = _to_decimal(full_price)
            if price is None:
                continue

            original_price = _to_decimal(original_el.get_text(strip=True)) if original_el else None
            discount = None
            if original_price and original_price > price:
                discount = int(((original_price - price) / original_price) * 100)

            href = link_el.get("href", "")
            product_link = f"https://www.amazon.in{href}" if href.startswith("/") else href
            if not product_link:
                continue

            results.append(
                {
                    "website": "Amazon",
                    "product_name": title,
                    "price": price,
                    "original_price": original_price,
                    "discount_percentage": discount,
                    "product_link": product_link,
                    "offers": "Bank offers may apply at checkout.",
                }
            )
            if len(results) >= 3:
                break

        return results
    except (requests.RequestException, ValueError):
        return []
