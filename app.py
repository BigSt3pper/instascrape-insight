import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from scraper import scrape_all

st.set_page_config(
    page_title="InstaScrape Insight",
    page_icon="📚",
    layout="wide",
)

st.title("📚 InstaScrape Insight")
st.caption("Live book data scraped from books.toscrape.com — cleaned, analysed, and ready to export.")

# ── Scrape / cache ──────────────────────────────────────────────────────────

@st.cache_data(show_spinner=False)
def load_data():
    status = st.empty()
    pages_done = []

    def progress(page, _url):
        pages_done.append(page)
        status.info(f"Scraping page {page}…")

    df = scrape_all(progress_callback=progress)
    status.empty()
    return df


with st.spinner("Fetching data from books.toscrape.com…"):
    df = load_data()

# ── Sidebar filters ─────────────────────────────────────────────────────────

st.sidebar.header("Filters")
min_price, max_price = st.sidebar.slider(
    "Price range (£)",
    float(df["price_gbp"].min()),
    float(df["price_gbp"].max()),
    (float(df["price_gbp"].min()), float(df["price_gbp"].max())),
)
rating_filter = st.sidebar.multiselect(
    "Minimum rating", options=[1, 2, 3, 4, 5], default=[1, 2, 3, 4, 5]
)
stock_filter = st.sidebar.checkbox("In stock only", value=False)

filtered = df[
    (df["price_gbp"] >= min_price)
    & (df["price_gbp"] <= max_price)
    & (df["rating"].isin(rating_filter))
]
if stock_filter:
    filtered = filtered[filtered["in_stock"]]

# ── KPI row ─────────────────────────────────────────────────────────────────

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Books", len(filtered))
k2.metric("Avg Price", f"£{filtered['price_gbp'].mean():.2f}")
k3.metric("Avg Rating", f"{filtered['rating'].mean():.1f} / 5")
k4.metric("In Stock", f"{filtered['in_stock'].sum()} ({filtered['in_stock'].mean()*100:.0f}%)")

st.divider()

# ── Charts ───────────────────────────────────────────────────────────────────

col1, col2 = st.columns(2)

with col1:
    st.subheader("Price Distribution")
    fig = px.histogram(
        filtered, x="price_gbp", nbins=30,
        labels={"price_gbp": "Price (£)", "count": "Books"},
        color_discrete_sequence=["#636EFA"],
    )
    fig.update_layout(showlegend=False, margin=dict(t=10))
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Ratings Breakdown")
    rating_counts = filtered["rating"].value_counts().sort_index()
    fig2 = px.bar(
        x=rating_counts.index,
        y=rating_counts.values,
        labels={"x": "Star Rating", "y": "Number of Books"},
        color=rating_counts.index,
        color_continuous_scale="Blues",
    )
    fig2.update_layout(showlegend=False, margin=dict(t=10))
    st.plotly_chart(fig2, use_container_width=True)

col3, col4 = st.columns(2)

with col3:
    st.subheader("Price Tier Breakdown")
    tier_counts = filtered["price_tier"].value_counts()
    fig3 = px.pie(
        values=tier_counts.values,
        names=tier_counts.index,
        color_discrete_sequence=px.colors.sequential.Blues_r,
    )
    fig3.update_layout(margin=dict(t=10))
    st.plotly_chart(fig3, use_container_width=True)

with col4:
    st.subheader("Rating vs Price")
    fig4 = px.box(
        filtered, x="rating", y="price_gbp",
        labels={"rating": "Star Rating", "price_gbp": "Price (£)"},
        color="rating",
        color_discrete_sequence=px.colors.qualitative.Pastel,
    )
    fig4.update_layout(showlegend=False, margin=dict(t=10))
    st.plotly_chart(fig4, use_container_width=True)

# ── Data table + export ──────────────────────────────────────────────────────

st.subheader("Raw Data")
st.dataframe(
    filtered[["title", "price_gbp", "rating", "availability", "price_tier"]],
    use_container_width=True,
    hide_index=True,
)

csv = filtered.to_csv(index=False).encode("utf-8")
st.download_button(
    label="⬇️ Download CSV",
    data=csv,
    file_name="books_scraped.csv",
    mime="text/csv",
)
