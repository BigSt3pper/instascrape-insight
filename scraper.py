import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

BASE_URL = "https://books.toscrape.com/catalogue/"
START_URL = "https://books.toscrape.com/catalogue/page-1.html"

RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


def get_soup(url: str) -> BeautifulSoup:
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return BeautifulSoup(response.text, "html.parser")


def parse_books(soup: BeautifulSoup) -> list[dict]:
    books = []
    for article in soup.select("article.product_pod"):
        title = article.h3.a["title"]
        price = float(article.select_one("p.price_color").text.strip().replace("£", "").replace("Â", ""))
        rating_word = article.p["class"][1]
        rating = RATING_MAP.get(rating_word, 0)
        availability = article.select_one("p.availability").text.strip()
        books.append({
            "title": title,
            "price_gbp": price,
            "rating": rating,
            "availability": availability,
        })
    return books


def get_next_page(soup: BeautifulSoup) -> str | None:
    next_btn = soup.select_one("li.next a")
    if next_btn:
        return BASE_URL + next_btn["href"]
    return None


def scrape_all(max_pages: int = 50, progress_callback=None) -> pd.DataFrame:
    all_books = []
    url = START_URL
    page = 1

    while url and page <= max_pages:
        if progress_callback:
            progress_callback(page, url)
        soup = get_soup(url)
        all_books.extend(parse_books(soup))
        url = get_next_page(soup)
        page += 1
        time.sleep(0.3)  # polite delay

    df = pd.DataFrame(all_books)
    df = clean_data(df)
    return df


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop_duplicates(subset="title").copy()
    df["price_gbp"] = df["price_gbp"].round(2)
    df["in_stock"] = df["availability"].str.contains("In stock", case=False)
    df["price_tier"] = pd.cut(
        df["price_gbp"],
        bins=[0, 10, 25, 50, float("inf")],
        labels=["Budget (<£10)", "Mid (£10–25)", "Premium (£25–50)", "Luxury (£50+)"],
    )
    return df


if __name__ == "__main__":
    print("Scraping books.toscrape.com...")
    df = scrape_all(progress_callback=lambda p, u: print(f"  Page {p}: {u}"))
    df.to_csv("books_data.csv", index=False)
    print(f"\nDone. {len(df)} books saved to books_data.csv")
