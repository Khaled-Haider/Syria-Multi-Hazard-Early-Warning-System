import json
import tempfile
from pathlib import Path

from django.core.cache import cache
from django.core.management import call_command
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from . import boundaries, drought_knowledge as dk, flood_knowledge as fk
from .catalog import ADM1_PCODES, GOVERNORATES
from .models import Alert, Governorate, SubHazard
from .services.cache import invalidate
from .services.levels import classify


class LevelTests(TestCase):
    def test_high_direction(self):
        self.assertEqual(classify(10, "high", (20, 40, 70)), 1)
        self.assertEqual(classify(20, "high", (20, 40, 70)), 2)
        self.assertEqual(classify(75, "high", (20, 40, 70)), 4)

    def test_low_direction(self):
        self.assertEqual(classify(0.5, "low", (-1, -1.5, -2)), 1)
        self.assertEqual(classify(-1.6, "low", (-1, -1.5, -2)), 3)
        self.assertEqual(classify(-2.4, "low", (-1, -1.5, -2)), 4)


class EmptyDatabaseTests(TestCase):
    def test_dashboard_loads_empty(self):
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 200)

    def test_health(self):
        self.assertEqual(self.client.get(reverse("healthz")).status_code, 200)


class SeededTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", "--days", "3", verbosity=0)

    def setUp(self):
        cache.clear()

    def test_pages(self):
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 200)
        for code in ("drought", "flood", "road-traffic"):
            self.assertEqual(self.client.get(reverse("hazard_detail", args=[code])).status_code, 200)
        self.assertEqual(self.client.get(reverse("hazard_detail", args=["nope"])).status_code, 404)

    def test_drought_pages_show_indicators_and_actions(self):
        for sub in dk.DROUGHT_TYPES:
            r = self.client.get(reverse("hazard_detail", args=["drought"]) + f"?sub={sub}")
            self.assertContains(r, "Drought indicators and monitoring")
            self.assertContains(r, "Risk knowledge: causes, impacts and targeting")
            self.assertNotContains(r, "Triggers and pre-agreed actions")
        r = self.client.get(reverse("hazard_detail", args=["road-traffic"]))
        self.assertNotContains(r, "indicators and monitoring")

    def test_flood_pages_show_indicators(self):
        for sub in fk.FLOOD_TYPES:
            r = self.client.get(reverse("hazard_detail", args=["flood"]) + f"?sub={sub}")
            self.assertContains(r, "Risk knowledge: causes, impacts and targeting")
            self.assertContains(r, "Flood indicators and monitoring")
        r = self.client.get(reverse("hazard_detail", args=["flood"]) + "?sub=drainage-flood")
        self.assertNotContains(r, "Flood indicators and monitoring")

    def test_api(self):
        r = self.client.get(reverse("api_map"))
        self.assertEqual(len(r.json()["governorates"]), Governorate.objects.count())
        self.assertEqual(self.client.get(reverse("api_timeseries") + "?sub=nope").status_code, 404)
        self.assertEqual(self.client.get(reverse("api_timeseries") + "?sub=flash-flood").status_code, 200)

    def test_manual_alert_appears_after_invalidate(self):
        sub, gov = SubHazard.objects.get(code="seismic-activity"), Governorate.objects.get(code="homs")
        Alert.objects.filter(subhazard=sub, governorate=gov).update(is_active=False)
        invalidate()
        url = reverse("api_map") + "?sub=seismic-activity"
        before = next(g for g in self.client.get(url).json()["governorates"] if g["code"] == "homs")
        self.assertEqual(before["level"], 1)
        Alert.objects.create(subhazard=sub, governorate=gov, level=4, message="Test", origin="manual")
        invalidate()
        after = next(g for g in self.client.get(url).json()["governorates"] if g["code"] == "homs")
        self.assertEqual(after["level"], 4)

    def test_csv_connector(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8") as f:
            f.write("subhazard,governorate,observed_at,value\nflash-flood,damascus,2030-01-01T00:00:00,90\n")
        call_command("ingest", "csv", "--path", f.name, verbosity=0)
        call_command("ingest", "csv", "--path", f.name, verbosity=0)  # idempotent
        from .models import Observation
        self.assertEqual(Observation.objects.filter(observed_at__year=2030).count(), 1)


class BoundaryFileTests(SimpleTestCase):
    def test_default_location_is_inside_the_project(self):
        from django.conf import settings
        self.assertEqual(Path(settings.EWS_BOUNDARY_DIR).parent, Path(settings.BASE_DIR))

    def test_every_governorate_has_a_pcode(self):
        self.assertEqual(set(ADM1_PCODES.values()), {g[0] for g in GOVERNORATES})

    def test_installed_files_link_to_governorates(self):
        """Every admin-1/2/3 feature's adm1_pcode must be one the dashboard knows."""
        for level in (1, 2, 3):
            path = boundaries.layer_path(level)
            if not path.is_file():
                self.skipTest(f"{path.name} not installed")
            feats = json.loads(path.read_text(encoding="utf-8"))["features"]
            self.assertTrue(feats)
            for f in feats:
                self.assertIn(f["properties"]["adm1_pcode"], ADM1_PCODES)


class BoundaryApiTests(SimpleTestCase):
    def test_missing_or_invalid_level_is_404(self):
        with tempfile.TemporaryDirectory() as d, override_settings(EWS_BOUNDARY_DIR=d):
            self.assertEqual(self.client.get(reverse("api_boundaries") + "?level=1").status_code, 404)
        self.assertEqual(self.client.get(reverse("api_boundaries") + "?level=9").status_code, 404)
        self.assertEqual(self.client.get(reverse("api_boundaries")).status_code, 404)

    def test_serves_installed_layer(self):
        fc = {"type": "FeatureCollection", "features": []}
        with tempfile.TemporaryDirectory() as d, override_settings(EWS_BOUNDARY_DIR=d):
            (Path(d) / "syr_admin2.geojson").write_text(json.dumps(fc))
            r = self.client.get(reverse("api_boundaries") + "?level=2")
            self.assertEqual(r.status_code, 200)
            self.assertEqual(json.loads(b"".join(r.streaming_content)), fc)
            self.assertIn("max-age=3600", r["Cache-Control"])


class DroughtKnowledgeTests(SimpleTestCase):
    def test_every_type_has_content(self):
        for code in dk.DROUGHT_TYPES:
            for table in (dk.INDICATORS, dk.PRODUCTS, dk.LADDER, dk.MESSAGES, dk.CONTEXT):
                self.assertIn(code, table)
            self.assertEqual(sum(i["drives_alert"] for i in dk.INDICATORS[code]), 1)

    def test_catalogue_matches(self):
        from .catalog import HAZARDS
        drought = next(h for h in HAZARDS if h["code"] == "drought")
        self.assertEqual({s["code"] for s in drought["subs"]}, set(dk.DROUGHT_TYPES))

    def test_every_alert_level_opens_a_step(self):
        for code in dk.DROUGHT_TYPES:
            for level in (2, 3, 4):
                ctx = dk.for_subhazard(code, level)
                self.assertTrue(any(r["active"] for r in ctx["ladder"]), (code, level))
                self.assertTrue(any(m["active"] for m in ctx["messages"]), (code, level))
            self.assertFalse(any(r["active"] for r in dk.for_subhazard(code, 1)["ladder"]))

    def test_other_hazards_get_nothing(self):
        self.assertIsNone(dk.for_subhazard("flash-flood"))

    def test_exposure_rows_match_the_template(self):
        """hazard_knowledge.html unpacks exactly (name, unit, why) for every hazard."""
        for ctx in (dk.for_subhazard("meteorological-drought"), fk.for_subhazard("flash-flood")):
            self.assertTrue(ctx["exposure"])
            for row in ctx["exposure"]:
                self.assertEqual(len(row), 3, row)
            for label, text in ctx["context"]:
                self.assertTrue(label and text)

    def test_shared_data_is_not_mutated(self):
        dk.for_subhazard("meteorological-drought", 3)
        self.assertNotIn("active", dk.LADDER["meteorological-drought"][0])


class FloodKnowledgeTests(SimpleTestCase):
    def test_types_match_catalogue(self):
        from .catalog import HAZARDS
        flood = next(h for h in HAZARDS if h["code"] == "flood")
        self.assertTrue(set(fk.FLOOD_TYPES) <= {s["code"] for s in flood["subs"]})

    def test_indicators_are_filtered_by_type(self):
        river = fk.for_subhazard("fluvial-flood")["indicators"]
        flash = fk.for_subhazard("flash-flood")["indicators"]
        self.assertEqual({i["type"] for i in river}, {"Riverine", "Both"})
        self.assertEqual({i["type"] for i in flash}, {"Flash", "Both"})
        self.assertEqual(sum(i["drives_alert"] for i in river), 1)
        self.assertEqual(sum(i["drives_alert"] for i in flash), 1)

    def test_other_sub_hazards_get_nothing(self):
        self.assertIsNone(fk.for_subhazard("drainage-flood"))
