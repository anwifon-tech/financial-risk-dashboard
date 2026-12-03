import numpy as np
import pandas as pd
from google.cloud import bigquery

PROJECT_ID = "emerald-bastion-516419-v2"
DATASET_ID = "finacial_risk"
RISK_TABLE = f"{PROJECT_ID}.{DATASET_ID}.risk_daily"
SUMMARY_TABLE = f"{PROJECT_ID}.{DATASET_ID}.risk_summary"
CORR_TABLE = f"{PROJECT_ID}.{DATASET_ID}.correlations"

TRADING_DAYS = 252
RISK_FREE_RATE = 0.03  # placeholder assumption, update before publishing
STOCKS = ["AAPL", "MSFT", "NVDA"]

client = bigquery.Client(project=PROJECT_ID)

risk = client.query(
    f"SELECT Date, Asset, Daily_Return, Drawdown FROM `{RISK_TABLE}` ORDER BY Asset, Date"
).to_dataframe()
risk["Date"] = pd.to_datetime(risk["Date"])
risk["Daily_Return"] = risk["Daily_Return"].astype(float)
risk["Drawdown"] = risk["Drawdown"].astype(float)

# Summary metrics per asset
daily_rf = RISK_FREE_RATE / TRADING_DAYS
rows = []
for asset, g in risk.groupby("Asset"):
    r = g["Daily_Return"]
    n = len(r)
    total = (1 + r).prod()
    ann_return = total ** (TRADING_DAYS / n) - 1
    ann_vol = r.std() * np.sqrt(TRADING_DAYS)
    downside = np.minimum(r - daily_rf, 0)
    downside_dev = np.sqrt((downside ** 2).mean()) * np.sqrt(TRADING_DAYS)
    rows.append({
        "Asset": asset,
        "Annualised_Return": ann_return,
        "Annualised_Volatility": ann_vol,
        "Sharpe_Ratio": (ann_return - RISK_FREE_RATE) / ann_vol,
        "Sortino_Ratio": (ann_return - RISK_FREE_RATE) / downside_dev,
        "Max_Drawdown": g["Drawdown"].min(),
        "VaR_95_1d": -np.percentile(r, 5),
        "VaR_99_1d": -np.percentile(r, 1),
        "Observations": n,
    })
summary = pd.DataFrame(rows)

# Correlation between the three stocks (long format for Looker Studio)
wide = risk.pivot(index="Date", columns="Asset", values="Daily_Return")[STOCKS]
corr = wide.corr()
corr.index.name = "Asset_A"
corr.columns.name = "Asset_B"
corr_long = corr.stack().rename("Correlation").reset_index()

# Upload both tables
cfg = bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE")
client.load_table_from_dataframe(summary, SUMMARY_TABLE, job_config=cfg).result()
client.load_table_from_dataframe(corr_long, CORR_TABLE, job_config=cfg).result()
print(f"Uploaded {len(summary)} rows to risk_summary and {len(corr_long)} rows to correlations.\n")

print(summary.round(4).to_string(index=False))

# Sanity check: the five largest daily moves per asset
print("\nLargest daily moves (check for data errors):")
for asset, g in risk.groupby("Asset"):
    top = g.reindex(g["Daily_Return"].abs().sort_values(ascending=False).index).head(5)
    print(f"\n{asset}")
    print(top[["Date", "Daily_Return"]].round(4).to_string(index=False))