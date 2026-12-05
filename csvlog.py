"""Append one CSV row per good lookup."""

import csv
import os
from datetime import datetime, timezone

DEFAULT_PATH = "data/lookups.csv"
FIELDS = [
    "timestamp",
    "query_ip",
    "ipv4",
    "isp",
    "country",
    "city",
    "latitude",
    "longitude",
    "source",
]


def log_lookup(card, path=None):
    # A card with a notice is a failed or partial lookup. It gets no row.
    if card.notice:
        return False
    path = path or os.environ.get("LOOKUP_LOG_PATH") or DEFAULT_PATH
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    is_new = not os.path.exists(path) or os.path.getsize(path) == 0
    with open(path, "a", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        if is_new:
            writer.writerow(FIELDS)
        writer.writerow(
            [
                datetime.now(timezone.utc).isoformat(timespec="seconds"),
                card.query_ip,
                card.ipv4,
                card.isp,
                card.country,
                card.city,
                card.latitude,
                card.longitude,
                card.source,
            ]
        )
    return True
