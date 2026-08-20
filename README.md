# Book Scraper

A small, production-style **web scraper written in Python** that extracts book
data — title, price, star rating, availability, and product URL — from
[books.toscrape.com](https://books.toscrape.com) and exports it to **CSV or JSON**.

`books.toscrape.com` is a sandbox site built specifically for practicing web
scraping, so this project scrapes it legally and responsibly.

This is a portfolio project that demonstrates how I build scrapers: clean code,
typed data models, pagination handling, retries with backoff, polite request
pacing, logging, and a simple command-line interface.

## Features

- Scrapes one page, several pages, or the whole catalogue (`--pages all`)
- Handles pagination and stops automatically at the last page
- Retries failed requests with a simple backoff, so a flaky connection does not kill the run
- Pauses briefly between requests to avoid hammering the server
- Exports clean **CSV** or **JSON**
- Structured logging so you can see exactly what it is doing
- Typed `Book` data model using a Python dataclass

## Requirements

- Python 3.10 or newer
- Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

```bash
# Scrape the first page to CSV (default)
python scraper.py

# Scrape 3 pages to a named CSV file
python scraper.py --pages 3 --format csv --output books.csv

# Scrape the entire catalogue to JSON
python scraper.py --pages all --format json --output books.json
```

### Options

| Option | Description | Default |
|--------|-------------|---------|
| `--pages` | Number of pages to scrape, or `all` | `1` |
| `--format` | `csv` or `json` | `csv` |
| `--output` | Output file path | `books.csv` |

## Example output

`sample_output.csv` and `sample_output.json` in this repo show the exact format
the scraper produces:

```csv
title,price_gbp,rating,availability,url
The Grand Design,13.76,3,In stock,https://books.toscrape.com/catalogue/the-grand-design_405/index.html
Sapiens: A Brief History of Humankind,54.23,5,In stock,https://books.toscrape.com/catalogue/sapiens_87/index.html
```

## How it works

1. `get_soup()` fetches a page with `requests` (retrying on network errors) and parses it with BeautifulSoup.
2. `parse_book()` pulls the fields out of each `article.product_pod` card.
3. `scrape()` loops over catalogue pages until it hits the requested limit or the last page.
4. `save_csv()` / `save_json()` write the results to disk.

## Notes on responsible scraping

- This project only targets a site that explicitly permits scraping.
- It sends a descriptive `User-Agent` and paces its requests.
- Before scraping any other site, always check its `robots.txt` and terms of service.

## License

MIT — free to use, modify, and learn from.

---

Built by **Renato Rojas** — Python developer focused on web scraping, APIs, and data automation.
