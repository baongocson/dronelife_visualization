"""Run python -B -m unittest discover -s tests from repo root."""

from pathlib import Path
from types import SimpleNamespace
import os
import runpy
import sys
import unittest
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from validate_data import validate  # noqa: E402
from clean_rules import screen  # noqa: E402

clean = runpy.run_path(str(ROOT / "src/01_clean.py"))
measure = clean["measurement"]


def metric(value, unit, evidence="", kind="flight_time"):
    return SimpleNamespace(
        value_original=value,
        unit_original=unit,
        evidence_text=evidence,
        metric_type=kind,
    )


class CleaningTests(unittest.TestCase):
    def test_units(self):
        for value, unit, kind, expected in [
            ("2", "pounds", "payload", 0.90718474),
            ("one", "nautical mile", "flight_range", 1.852),
            ("1", "mile", "flight_range", 1.609344),
            ("five", "hours", "flight_time", 300),
            ("500", "g", "payload", 0.5),
        ]:
            with self.subTest(unit=unit):
                self.assertAlmostEqual(
                    measure(metric(value, unit, kind=kind))[2], expected
                )

    def test_cost_denominators(self):
        for unit, dest in [
            ("USD per hour", "USD_per_hour"),
            ("USD per flight hour", "USD_per_hour"),
            ("USD per mile", "USD_per_mile"),
            ("USD per delivery", "USD_per_delivery"),
        ]:
            self.assertEqual(
                measure(metric("10", unit, kind="operating_cost"))[3], dest
            )

    def test_bad_numeric(self):
        for v in ["0", "8–5", "-1", "a lot"]:
            self.assertEqual(measure(metric(v, "minutes"))[-1], "invalid")
        self.assertEqual(measure(metric("4", "kg"))[-1], "invalid")
        self.assertEqual(
            measure(metric("00", "minutes", "2:00 minutes of flight time left"))[-1],
            "invalid",
        )
        self.assertEqual(
            measure(
                metric("8- 100", "pound", "8- 100 pound anti-tank missiles", "payload")
            )[-1],
            "invalid",
        )

    def test_ranges(self):
        self.assertEqual(measure(metric("4 – 4.5", "hours"))[:3], (240, 270, 255))
        self.assertEqual(
            measure(metric("eight", "hour", "six- to eight-hour flight endurance"))[:3],
            (360, 480, 420),
        )
        self.assertEqual(
            measure(
                metric(
                    "90", "minutes", "within 90 minutes to three hours", "delivery_time"
                )
            )[:3],
            (90, 180, 135),
        )
        self.assertNotEqual(
            measure(metric("2-6", "minutes"))[:2], measure(metric("3-5", "minutes"))[:2]
        )

    def test_qualifiers(self):
        for text, relation in [
            ("more than", "gt"),
            ("at least", "ge"),
            ("under", "lt"),
            ("up to", "le"),
            ("approximately", "approx"),
        ]:
            self.assertEqual(
                measure(metric("60", "minutes", text + " 60 minutes"))[-1], relation
            )
        self.assertEqual(
            measure(
                metric("10", "USD per hour", "under $10 per hour", "operating_cost")
            )[-1],
            "lt",
        )

    def test_delivery(self):
        for text, kind in [
            ("would likely be delivered", "forecast"),
            ("an average delivery time", "mean"),
            ("promises to deliver", "promise"),
            ("during the tests", "trial"),
            ("reports delivery times", "reported"),
            ("consumers currently expect", "survey"),
            ("in as little as", "best_case"),
        ]:
            self.assertEqual(clean["delivery_basis"](text), kind)

    def test_scope(self):
        f = clean["military_scope"]
        for text in [
            "Swiss Army Knife",
            "combat wildfires",
            "non-military",
            "army of drones",
        ]:
            self.assertEqual(f(text, "", ""), "unflagged")
        self.assertEqual(f("Army training", "Fire", ""), "explicit")
        self.assertEqual(f("In civilian work", "Army training", ""), "civil_evidence")
        self.assertEqual(f("Flight time", "Military applications", ""), "article_only")

    def test_classification(self):
        self.assertTrue(
            screen("Drone update", "Police drones map a vehicle crash on a road.")[0]
        )
        self.assertTrue(screen("Drone delivery in Norway", "")[4])
        self.assertTrue(screen("Highway maintenance by drone", "")[1])
        self.assertFalse(screen("Drone highways", "Air traffic control for drones.")[0])
        self.assertFalse(
            screen("Drone snapshot", "Accident scene involving a crane or train.")[0]
        )
        flags = screen("Air taxis", "Watching traffic jams from above.")
        self.assertTrue(flags[2] and flags[3] and not flags[0])

    def test_model(self):
        self.assertNotEqual(
            clean["device_key"]("Walkera QR X350"), clean["device_key"]("Phantom 2")
        )
        self.assertEqual(clean["repeated_model"]("X350, Phantom 2 and Phantom 3"), "")
        self.assertEqual(clean["repeated_model"]("HT-100 and HT-100"), "ht-100")


class SnapshotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = Path(os.environ.get("CLEAN_DIR", ROOT / "data/clean"))
        a, m = validate(cls.out)
        cls.a = a.set_index("post_id")
        cls.m = m.set_index("metric_id")

    def test_known_cases(self):
        self.assertEqual(self.a.at["95768", "is_delivery_cargo"], "1")
        self.assertEqual(self.a.at["95768", "source_delivery_cargo"], "0")
        self.assertEqual(self.m.at["M_68422_01", "is_military"], "False")
        self.assertEqual(self.m.at["M_88001_01", "value_context"], "non_drone")
        self.assertEqual(self.m.at["M_108760_01", "is_valid"], "True")
        for key in ["M_56318_01", "M_99456_01", "M_87650_02"]:
            self.assertEqual(self.m.at[key, "normalized_value"], "")
        for pid in ["30425", "32444", "51605", "92564", "12383", "94455"]:
            self.assertEqual(self.a.at[pid, "is_road_traffic"], "True")
        for pid in ["79416", "49055", "7503", "102891", "13016"]:
            self.assertEqual(self.a.at[pid, "is_road_traffic"], "False")

    def test_source_groups(self):
        self.assertEqual(self.m.at["M_81041_02", "source_count"], "3")
        for key in ["M_8399_01", "M_8399_03"]:
            self.assertEqual(self.m.at[key, "source_count"], "1")
        self.assertTrue(
            self.m.loc[self.m.metric_type == "operating_cost", "is_valid"]
            .eq("False")
            .all()
        )

    def test_generated_sample(self):
        d = pd.read_csv(self.out / "review_generated.csv", keep_default_na=False)
        self.assertEqual(
            d.review_type.value_counts().to_dict(), {"metric": 35, "article": 15}
        )
        self.assertTrue(
            d[["manual_context", "manual_road", "notes"]].eq("").all().all()
        )
