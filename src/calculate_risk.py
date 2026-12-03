import numpy as np
import pandas as pd
from google.cloud import bigquery

PROJECT_ID = "emerald-bastion-516419-v2"
DATASET_ID = "finacial_risk"
SOURCE_TABLE = f"{PROJECT_ID}.{DATASET_ID}.stock_prices"
TARGET_TABLE = f"{PROJECT_ID}.{DATASET_ID}.risk_daily"

TRADING_DAYS = 252
WINDOW = 30
STOCKS = ["AAPL", "MSFT", "NVDA"]

client = bigquery.Client(project=PROJECT_ID)

# 1. Read prices from BigQuery
prices = client.query(
    f"SELECT Date, Ticker, Close_Price FROM `{SOURCE_TABLE}` ORDER BY Ticker, Date"
).to_dataframe()
prices["Date"] = pd.to_datetime(prices["Date"])

# 2. Daily returns (one column per stock) plus an equal-weight portfolio
wide = prices.pivot(index="Date", columns="Ticker", values="Close_Price").sort_index()
returns = wide.pct_change().dropna()
returns["PORTFOLIO"] = returns[STOCKS].mean(axis=1)

# 3. Risk series for each stock and the portfolio
frames = []
for name in returns.columns:
    r = returns[name]
    wealth = (1 + r).cumprod()
    peak = np.maximum(wealth.cummax(), 1.0)
    frames.append(pd.DataFrame({
        "Date": r.index.date,
        "Asset": name,
        "Daily_Return": r.values,
        "Cumulative_Return": (wealth - 1).values,
        "Rolling_Vol_30d": (r.rolling(WINDOW).std() * np.sqrt(TRADING_DAYS)).values,
        "Drawdown": (wealth / peak - 1).values,
    }))
risk = pd.concat(frames, ignore_index=True)

# 4. Upload to a new BigQuery table
job_config = bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE")
client.load_table_from_dataframe(risk, TARGET_TABLE, job_config=job_config).result()
print(f"Uploaded {len(risk)} rows to risk_daily.")

# 5. Quick look at the latest values
print(risk.groupby("Asset").tail(1).round(4).to_string(index=False))