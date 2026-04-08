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


def scrape_flipkart(query):
    query = (query or "").strip()
    if not query:
        return []

    search_url = f"https://www.flipkart.com/search?q={quote_plus(query)}"
    try:
        response = requests.get(search_url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        query_tokens = [token.lower() for token in query.split() if token.strip()]
        results = []
        cards = soup.select("div._1AtVbE") or soup.select("div._13oc-S")

        for card in cards:
            title_el = card.select_one("div.KzDlHZ") or card.select_one("a.s1Q9rs") or card.select_one("a.WKTcLC")
            price_el = card.select_one("div.Nx9bqj") or card.select_one("div._30jeq3")
            original_el = card.select_one("div.yRaY8j") or card.select_one("div._3I9_wc")
            discount_el = card.select_one("div.UkUFwK span")
            link_el = card.select_one("a.CGtC98") or card.select_one("a._1fQZEK") or card.select_one("a.s1Q9rs") or card.select_one("a.WKTcLC")

            if not title_el or not price_el or not link_el:
                continue

            title = title_el.get_text(strip=True)
            title_lower = title.lower()
            if query_tokens and not any(token in title_lower for token in query_tokens):
                continue

            price = _to_decimal(price_el.get_text(strip=True))
            if price is None:
                continue

            original_price = _to_decimal(original_el.get_text(strip=True)) if original_el else None
            discount = None
            if discount_el:
                raw = "".join(ch for ch in discount_el.get_text(strip=True) if ch.isdigit())
                discount = int(raw) if raw else None
            elif original_price and original_price > price:
                discount = int(((original_price - price) / original_price) * 100)

            product_link = link_el.get("href", "")
            if product_link.startswith("/"):
                product_link = f"https://www.flipkart.com{product_link}"
            if not product_link:
                continue

            results.append(
                {
                    "website": "Flipkart",
                    "product_name": title,
                    "price": price,
                    "original_price": original_price,
                    "discount_percentage": discount,
                    "product_link": product_link,
                    "offers": "Exchange and card offers available on selected listings.",
                }
            )
            if len(results) >= 3:
                break

        return results
    except (requests.RequestException, ValueError):
        return []
