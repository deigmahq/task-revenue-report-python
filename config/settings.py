"""Settings the pipeline reads when it starts."""

import os

# Warehouse
WAREHOUSE_PATH = os.environ.get("WAREHOUSE_PATH", "warehouse.db")

# Loading
# When a batch is loaded, each event is checked against the rows already stored for the days in
# this window, counted back from the day being loaded, so the check reads a handful of days
# instead of the whole table. 0 means the day being loaded only.
DEDUP_LOOKBACK_DAYS = 0

# Warehouse sync (the daily revenue summary the finance dashboards read)
WAREHOUSE_SYNC_URL = os.environ.get(
    "WAREHOUSE_SYNC_URL", "https://sync.warehouse-vendor.example/v1"
)
WAREHOUSE_SYNC_KEY = "wdk_7e1b3a90c5d"
