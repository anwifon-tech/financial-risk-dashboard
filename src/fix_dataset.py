import datetime
from google.cloud import bigquery

PROJECT_ID = "emerald-bastion-516419-v2"
DATASET_ID = "finacial_risk"
TABLE_ID = f"{PROJECT_ID}.{DATASET_ID}.stock_prices"
DAYS = 59
DAYS_MS = DAYS * 24 * 60 * 60 * 1000

client = bigquery.Client(project=PROJECT_ID)

# Show current settings
dataset = client.get_dataset(f"{PROJECT_ID}.{DATASET_ID}")
print("Dataset default table expiration (ms):", dataset.default_table_expiration_ms)
print("Dataset default partition expiration (ms):", dataset.default_partition_expiration_ms)
table = client.get_table(TABLE_ID)
print("Table expires:", table.expires)

# Apply sandbox-compatible settings
dataset.default_table_expiration_ms = DAYS_MS
dataset.default_partition_expiration_ms = DAYS_MS
client.update_dataset(
    dataset,
    ["default_table_expiration_ms", "default_partition_expiration_ms"],
)

if table.expires is None:
    table.expires = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=DAYS)
    client.update_table(table, ["expires"])

print("\nAfter fix:")
dataset = client.get_dataset(f"{PROJECT_ID}.{DATASET_ID}")
table = client.get_table(TABLE_ID)
print("Dataset default table expiration (ms):", dataset.default_table_expiration_ms)
print("Table expires:", table.expires)
