"""Base class for data connectors.

To add a new data source (rain-gauge API, FIRMS fire feed, USGS earthquakes,
IOM displacement table ...) subclass BaseConnector, implement `fetch()` to yield
dicts {subhazard, governorate, observed_at, value}, and register it in
connectors/__init__.py. Nothing else in the system needs to change.
"""
from ..models import Governorate, Observation, SubHazard


class BaseConnector:
    name = ""

    def fetch(self, **options):
        raise NotImplementedError

    def run(self, **options):
        subs = {s.code: s for s in SubHazard.objects.all()}
        govs = {g.code: g for g in Governorate.objects.all()}
        objs, skipped = [], 0
        for rec in self.fetch(**options):
            sub, gov = subs.get(rec["subhazard"]), govs.get(rec["governorate"])
            try:
                value = float(rec["value"])
            except (TypeError, ValueError):
                value = None
            if not sub or not gov or value is None:
                skipped += 1
                continue
            objs.append(Observation(subhazard=sub, governorate=gov, observed_at=rec["observed_at"],
                                    value=value, source=self.name))
        # Re-running the same file is safe: duplicates are ignored (unique constraint).
        Observation.objects.bulk_create(objs, batch_size=1000, ignore_conflicts=True)
        return len(objs), skipped
