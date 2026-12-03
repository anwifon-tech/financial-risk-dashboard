from google.cloud import bigquery

PROJECT_ID = "emerald-bastion-516419-v2"
TABLE_ID = f"{PROJECT_ID}.finacial_risk.stock_prices"

client = bigquery.Client(project=PROJECT_ID)

table = client.get_table(TABLE_ID)
print("Connected successfully.")
print(f"Table: {table.full_table_id}")
print(f"Rows: {table.num_rows}")
print("Columns:", [field.name for field in table.schema])