import pandas as pd
from google.cloud import bigquery

PROJECT_ID = "emerald-bastion-516419-v2"
DATASET_ID = "finacial_risk"
TABLE_ID = f"{PROJECT_ID}.{DATASET_ID}.stock_prices"
CLEAN_FILE = "data/processed/stock_prices_clean.csv"

client = bigquery.Client(project=PROJECT_ID)

# 1. Safety check: do not upload twice
table = client.get_table(TABLE_ID)
print("Table expires on:", table.expires)
if table.num_rows > 0:
    print(f"Table already has {table.num_rows} rows. Upload cancelled.")
    raise SystemExit

# 2. Load the clean data
df = pd.read_csv(CLEAN_FILE)
df["Date"] = pd.to_datetime(df["Date"]).dt.date

job_config = bigquery.LoadJobConfig(write_disposition="WRITE_APPEND")
job = client.load_table_from_dataframe(df, TABLE_ID, job_config=job_config)
job.result()
print(f"Uploaded {len(df)} rows.")

# 3. Verify what is now in BigQuery
query = f"""
    SELECT Ticker, COUNT(*) AS row_count,
           MIN(Date) AS first_date, MAX(Date) AS last_date
    FROM `{TABLE_ID}`
    GROUP BY Ticker
    ORDER BY Ticker
"""
print(client.query(query).to_dataframe())