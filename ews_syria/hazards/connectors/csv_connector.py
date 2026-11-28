"""CSV connector. Columns: subhazard, governorate, observed_at (ISO 8601), value."""
import csv
from datetime import datetime

from django.utils import timezone

from .base import BaseConnector


class CsvConnector(BaseConnector):
    name = "csv"

    def fetch(self, path=None, **options):
        if not path:
            raise ValueError("The csv connector needs --path")
        with open(path, newline="", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                ts = datetime.fromisoformat(row["observed_at"].strip())
                if timezone.is_naive(ts):
                    ts = timezone.make_aware(ts)
                yield {"subhazard": row["subhazard"].strip(), "governorate": row["governorate"].strip(),
                       "observed_at": ts, "value": row["value"]}
