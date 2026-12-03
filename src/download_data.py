import pandas as pd
import yfinance as yf

TICKERS = ["AAPL", "MSFT", "NVDA"]
OUTPUT_FILE = "data/raw/stock_prices_raw.csv"

COLUMN_MAP = {
    "Close": "Close_Price",
    "Open": "Open_Price",
    "High": "High_Price",
    "Low": "Low_Price",
}
FINAL_COLUMNS = ["Date", "Ticker", "Close_Price",
                 "Open_Price", "High_Price", "Low_Price"]

frames = []
for ticker in TICKERS:
    df = yf.Ticker(ticker).history(period="5y", auto_adjust=True)
    df = df.reset_index()
    df["Date"] = pd.to_datetime(df["Date"]).dt.tz_localize(None).dt.date
    df["Ticker"] = ticker
    df = df.rename(columns=COLUMN_MAP)
    frames.append(df[FINAL_COLUMNS])
    print(f"Downloaded {ticker}: {len(df)} rows")

data = pd.concat(frames, ignore_index=True)
data.to_csv(OUTPUT_FILE, index=False)

print("\nSaved to", OUTPUT_FILE)
print("Total rows:", len(data))
print("Date range:", data["Date"].min(), "to", data["Date"].max())
print("Rows per ticker:")
print(data["Ticker"].value_counts())
print("Missing values per column:")
print(data.isna().sum())
print("\nFirst rows:")
print(data.head())