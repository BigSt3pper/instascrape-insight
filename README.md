# 📚 InstaScrape Insight

A Python web scraper + data analysis dashboard that scrapes **books.toscrape.com**, cleans the data with pandas, and surfaces insights via an interactive Streamlit app.

## Features

- Scrapes all 1000 books across 50 pages using BeautifulSoup
- Cleans and enriches data with pandas (price tiers, stock status)
- Interactive filters (price range, rating, availability)
- 4 charts: price distribution, ratings breakdown, price tier pie, rating vs price box plot
- One-click CSV export

## Tech Stack

`Python` · `BeautifulSoup4` · `pandas` · `Streamlit` · `Plotly`

## Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Project Structure

```
instascrape-insight/
├── app.py            # Streamlit dashboard
├── scraper.py        # Scraping + cleaning logic
├── requirements.txt
└── README.md
```
