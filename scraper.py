"""
book-scraper — A clean, real-world web scraping example in Python.

Scrapes book data (title, price, rating, availability, product URL) from
https://books.toscrape.com — a sandbox site built specifically for practicing
web scraping — and exports the results to CSV or JSON.

Author: Renato Rojas
Usage:
    python scraper.py --pages 3 --format csv --output books.csv
    python scraper.py --pages all --format json --output books.json
"""

import argparse
import csv
import json
import logging
import sys
import time
from dataclasses import dataclass, asdict
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/"
CATALOGUE_URL = "https://books.toscrape.com/catalogue/page-{}.html"

# Star ratings on the site are written as words in a CSS class ("Three").
RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-7s  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("book-scraper")


@dataclass
class Book:
    """One scraped book. Using a dataclass keeps the fields explicit and typed."""
    title: str
    price_gbp: float
    rating: int
    availability: str
    url: str


def get_soup(url: str, session: requests.Session, retries: int = 3) -> BeautifulSoup:
    """Fetch a URL and parse it, retrying a few times on network errors."""
    for attempt in range(1, retries + 1):
        try:
            response = session.get(url, timeout=15)
            response.raise_for_status()
            return BeautifulSoup(response.text, "html.parser")
        except requests.RequestException as exc:
            log.warning("Request failed (%d/%d) for %s: %s", attempt, retries, url, exc)
            if attempt == retries:
                raise
            time.sleep(2 * attempt)  # simple backoff


def parse_price(raw: str) -> float:
    """Turn a price string like '£51.77' into a float. Handles a stray char."""
    cleaned = raw.strip().lstrip("£Â").strip()
    try:
        return float(cleaned)
    except ValueError:
        log.warning("Could not parse price %r, storing 0.0", raw)
        return 0.0


def parse_book(article, base_url: str) -> Book:
    """Extract a single Book from one <article class='product_pod'> element."""
    title = article.h3.a["title"].strip()

    price_raw = article.select_one("p.price_color").get_text()
    price = parse_price(price_raw)

    rating_word = article.select_one("p.star-rating")["class"][1]
    rating = RATING_MAP.get(rating_word, 0)

    availability = article.select_one("p.instock.availability").get_text(strip=True)

    relative = article.h3.a["href"]
    url = urljoin(base_url, relative)

    return Book(title=title, price_gbp=price, rating=rating,
                availability=availability, url=url)


def scrape(pages: int | None, session: requests.Session) -> list[Book]:
    """
    Scrape catalogue pages. If `pages` is None, keep going until a page 404s,
    which is how the site signals there are no more pages.
    """
    books: list[Book] = []
    page = 1
    while True:
        if pages is not None and page > pages:
            break
        url = CATALOGUE_URL.format(page)
        try:
            soup = get_soup(url, session)
        except requests.HTTPError as exc:
            if exc.response is not None and exc.response.status_code == 404:
                log.info("Reached the last page at page %d.", page - 1)
                break
            raise

        articles = soup.select("article.product_pod")
        if not articles:
            log.info("No books found on page %d, stopping.", page)
            break

        for article in articles:
            books.append(parse_book(article, BASE_URL))

        log.info("Page %d scraped — %d books so far.", page, len(books))
        page += 1
        time.sleep(0.5)  # be polite: small pause between requests

    return books


def save_csv(books: list[Book], path: str) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(asdict(books[0]).keys()))
        writer.writeheader()
        for book in books:
            writer.writerow(asdict(book))


def save_json(books: list[Book], path: str) -> None:
    with open(path, "w", encoding="utf-8") as fh:
        json.dump([asdict(b) for b in books], fh, indent=2, ensure_ascii=False)


def main() -> int:
    parser = argparse.ArgumentParser(description="Scrape books from books.toscrape.com")
    parser.add_argument("--pages", default="1",
                        help="Number of pages to scrape, or 'all' (default: 1)")
    parser.add_argument("--format", choices=["csv", "json"], default="csv",
                        help="Output format (default: csv)")
    parser.add_argument("--output", default="books.csv",
                        help="Output file path (default: books.csv)")
    args = parser.parse_args()

    pages = None if args.pages.lower() == "all" else int(args.pages)

    with requests.Session() as session:
        session.headers.update({"User-Agent": "book-scraper/1.0 (educational demo)"})
        log.info("Starting scrape (pages=%s)...", args.pages)
        books = scrape(pages, session)

    if not books:
        log.error("No books scraped. Nothing to save.")
        return 1

    if args.format == "csv":
        save_csv(books, args.output)
    else:
        save_json(books, args.output)

    log.info("Done. Saved %d books to %s", len(books), args.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
