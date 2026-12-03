import pandas as pd

RAW_FILE = "data/raw/stock_prices_raw.csv"
CLEAN_FILE = "data/processed/stock_prices_clean.csv"
PRICE_COLS = ["Close_Price", "Open_Price", "High_Price", "Low_Price"]

df = pd.read_csv(RAW_FILE)
print("Rows before cleaning:", len(df))

# 1. Remove rows with any missing value
before = len(df)
df = df.dropna()
print("Removed rows with missing values:", before - len(df))

# 2. Remove duplicate Date + Ticker rows
before = len(df)
df = df.drop_duplicates(subset=["Date", "Ticker"])
print("Removed duplicate rows:", before - len(df))

# 3. Convert types to match the BigQuery table
df["Date"] = pd.to_datetime(df["Date"]).dt.date
df[PRICE_COLS] = df[PRICE_COLS].astype(float)

# 4. Sort for tidy, predictable ordering
df = df.sort_values(["Ticker", "Date"]).reset_index(drop=True)

# 5. Validation checks (report only)
print("\n--- Validation ---")
print("Non-positive prices:", int((df[PRICE_COLS] <= 0).sum().sum()))
print("High below Low:", int((df["High_Price"] < df["Low_Price"]).sum()))
print("Close outside High/Low range:",
      int(((df["Close_Price"] > df["High_Price"] + 0.01) |
           (df["Close_Price"] < df["Low_Price"] - 0.01)).sum()))

print("\nRows per ticker:")
print(df["Ticker"].value_counts())

dates_per_ticker = df.groupby("Ticker")["Date"].apply(set)
same_dates = all(dates_per_ticker.iloc[0] == s for s in dates_per_ticker)
print("All tickers share identical dates:", same_dates)

print("Date range:", df["Date"].min(), "to", df["Date"].max())
print("Total rows after cleaning:", len(df))

df.to_csv(CLEAN_FILE, index=False)
print("\nSaved to", CLEAN_FILE)