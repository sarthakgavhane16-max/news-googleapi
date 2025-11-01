import streamlit as st
import pandas as pd
from gnews import GNews
from datetime import datetime, timedelta

# -----------------------------------------------
# CONFIG
# -----------------------------------------------
st.set_page_config(page_title="F&O Stocks News Tracker", layout="wide")

st.title("📈 F&O Stocks News Tracker (Google News API)")
st.markdown("Get recent Google News for all NSE F&O stocks for different time ranges.")

# Predefined F&O stock list (you can update or fetch dynamically)
fno_stocks = [
    "Reliance Industries", "HDFC Bank", "Infosys", "ICICI Bank", "Tata Motors",
    "State Bank of India", "Axis Bank", "Bharti Airtel", "Tata Steel", "Bajaj Finance",
    "Maruti Suzuki", "Larsen & Toubro", "ITC", "HCL Technologies", "HDFC Life",
    "Sun Pharma", "Tech Mahindra", "NTPC", "Power Grid", "UltraTech Cement"
]

# -----------------------------------------------
# Sidebar Filters
# -----------------------------------------------
timeframe = st.sidebar.selectbox(
    "Select Time Range:",
    ["1 Week", "1 Month", "1 Year"]
)

limit = st.sidebar.slider("Number of articles per stock:", 1, 10, 3)

# Determine time range
today = datetime.now()
if timeframe == "1 Week":
    start_date = today - timedelta(weeks=1)
elif timeframe == "1 Month":
    start_date = today - timedelta(days=30)
else:
    start_date = today - timedelta(days=365)

# -----------------------------------------------
# Fetch News Function
# -----------------------------------------------
google_news = GNews(language='en', country='IN', period=None, max_results=limit)

def fetch_news(stock):
    try:
        news = google_news.get_news(stock + " stock India")
        df = pd.DataFrame(news)
        df["Stock"] = stock
        df["published date"] = pd.to_datetime(df["published date"], errors='coerce')
        df = df[df["published date"] >= start_date]
        return df
    except Exception as e:
        st.warning(f"Failed to fetch news for {stock}: {e}")
        return pd.DataFrame()

# -----------------------------------------------
# Fetch News for All F&O Stocks
# -----------------------------------------------
st.info(f"Fetching Google News for F&O stocks since {start_date.date()}...")

all_news = pd.DataFrame()
for stock in fno_stocks:
    data = fetch_news(stock)
    if not data.empty:
        all_news = pd.concat([all_news, data])

# -----------------------------------------------
# Display Results
# -----------------------------------------------
if all_news.empty:
    st.warning("No recent news found for the selected time frame.")
else:
    all_news = all_news.sort_values(by="published date", ascending=False)
    st.success(f"Fetched {len(all_news)} news articles.")
    st.dataframe(all_news[["Stock", "title", "published date", "publisher", "url"]])

    # Option to download
    csv = all_news.to_csv(index=False)
    st.download_button(
        label="📥 Download News as CSV",
        data=csv,
        file_name=f"FNO_News_{timeframe.replace(' ', '_')}.csv",
        mime="text/csv"
    )
