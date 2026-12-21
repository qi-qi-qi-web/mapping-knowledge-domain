from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATASETS_PATH = ROOT / "data" / "registry" / "datasets.json"
SOURCES_PATH = ROOT / "data" / "registry" / "sources.json"

HEX32 = re.compile(r"^[0-9a-f]{32}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")


class DatasetRegistryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = json.loads(DATASETS_PATH.read_text(encoding="utf-8"))
        cls.datasets = {item["id"]: item for item in cls.registry["datasets"]}
        cls.sources = {
            item["id"]: item
            for item in json.loads(SOURCES_PATH.read_text(encoding="utf-8"))["sources"]
        }
        cls.primekg = cls.datasets["ds.harvard.primekg"]

    def test_registry_has_expected_datasets_and_all_are_candidates(self) -> None:
        self.assertEqual(
            set(self.datasets),
            {
                "ds.harvard.primekg",
                "ds.nlm.umls",
                "ds.cmekg",
                "ds.github.ddxplus",
                "ds.github.triageagent",
            },
        )
        self.assertEqual(
            set(self.registry["policy"]["status_values"]),
            {"candidate", "license_verified", "imported", "retired"},
        )
        for item in self.datasets.values():
            self.assertEqual(item["status"], "candidate", item["id"])
            self.assertEqual(item["used_in"], [], item["id"])

    def test_primekg_version_license_and_counts_are_recorded(self) -> None:
        self.assertEqual(self.primekg["doi"], "10.7910/DVN/IXA7BM")
        self.assertEqual(self.primekg["version"]["dataverse_version_number"], 2)
        self.assertEqual(self.primekg["version"]["dataverse_version_minor_number"], 1)
        self.assertEqual(self.primekg["license_metadata"]["name"], "CC0 1.0")
        self.assertEqual(self.primekg["license_metadata"]["spdx"], "CC0-1.0")
        self.assertEqual(len(self.primekg["files"]), 11)
        self.assertEqual(len(self.primekg["upstream_components"]), 20)
        self.assertEqual(self.primekg["counts"]["dataverse_files"], 11)
        self.assertEqual(self.primekg["counts"]["upstream_components"], 20)
        self.assertEqual(self.primekg["counts"]["paper"]["nodes"], 129375)
        self.assertEqual(self.primekg["counts"]["paper"]["relationships"], 4050249)
        self.assertEqual(self.primekg["counts"]["paper"]["diseases"], 17080)

    def test_primekg_checksums_are_observed_or_explicitly_unknown(self) -> None:
        names = {item["name"] for item in self.primekg["files"]}
        self.assertIn("README.txt", names)
        self.assertIn("kg.csv", names)
        for item in self.primekg["files"]:
            self.assertRegex(item["md5"], HEX32, item["name"])
            self.assertIsInstance(item["size_bytes"], int)
            self.assertGreater(item["size_bytes"], 0)
            if item["name"] == "README.txt":
                self.assertRegex(item["sha256"], HEX64)
                self.assertTrue(item["downloaded_and_hashed"])
                self.assertEqual(item["sha256_status"], "computed_from_downloaded_file")
            else:
                self.assertIsNone(item["sha256"], item["name"])
                self.assertFalse(item["downloaded_and_hashed"])
                self.assertEqual(item["sha256_status"], "not_computed_not_downloaded")

    def test_primekg_is_held_not_cleared_for_import(self) -> None:
        decision = self.primekg["import_decision"]
        self.assertEqual(self.primekg["status"], "candidate")
        self.assertEqual(decision["decision"], "hold")
        self.assertFalse(decision["can_enter_build"])
        self.assertFalse(self.primekg["license_assessment"]["redistribution_cleared"])
        self.assertIn("upstream_license_restrictions", decision["reason_codes"])
        blocking = set(decision["blocking_components"])
        self.assertTrue({"DrugBank", "UMLS", "Mayo Clinic", "CTD", "DisGeNET"} <= blocking)

    def test_upstream_components_have_evidence_and_are_not_cleared(self) -> None:
        names = [item["name"] for item in self.primekg["upstream_components"]]
        self.assertEqual(len(names), len(set(names)))
        for item in self.primekg["upstream_components"]:
            self.assertIn(
                item["license_status"],
                {
                    "reported_open",
                    "reported_open_share_alike",
                    "reported_conditional",
                    "reported_noncommercial",
                    "reported_restricted",
                    "restricted",
                    "restricted_noncommercial",
                    "unknown",
                },
                item["name"],
            )
            self.assertFalse(item["redistribution_cleared"], item["name"])
            self.assertTrue(item["evidence_basis"])
            if item["evidence_url"] is not None:
                self.assertTrue(
                    item["evidence_url"].startswith(("https://", "http://")),
                    item["name"],
                )
        drugbank = next(item for item in self.primekg["upstream_components"] if item["name"] == "DrugBank")
        self.assertEqual(drugbank["evidence_basis"], "official_page")
        self.assertIn("non-commercial", drugbank["license_summary"])

    def test_other_candidates_are_held_for_license_or_access(self) -> None:
        for dataset_id in ("ds.cmekg", "ds.github.ddxplus", "ds.github.triageagent"):
            decision = self.datasets[dataset_id]["import_decision"]
            self.assertEqual(decision["decision"], "hold", dataset_id)
            self.assertFalse(decision["can_enter_build"], dataset_id)
        umls = self.datasets["ds.nlm.umls"]
        self.assertEqual(umls["import_decision"]["decision"], "local_alignment_only")
        self.assertFalse(umls["import_decision"]["can_enter_build"])
        self.assertEqual(umls["license_evidence"][0]["http_status"], 200)

    def test_primekg_source_record_matches_registry(self) -> None:
        source = self.sources["src.harvard.primekg"]
        self.assertEqual(source["status"], "candidate")
        self.assertEqual(source["used_in"], [])
        self.assertEqual(source["doi"], self.primekg["doi"])
        self.assertIn("CC0 1.0", source["license"])
        self.assertNotIn("CC-BY-NC-4.0 (report claim, unverified)", source["license"])
        self.assertNotEqual(source["redistribution"], "unknown")
        verification = source["verification"]
        self.assertEqual(verification["checked_at"], "2026-12-21")
        self.assertEqual(verification["method"], "dataverse_api+official_terms")
        self.assertEqual(verification["http_status"], 200)
        self.assertEqual(verification["content_length"], 12458)
        self.assertIn("hold", verification["notes"].lower())


if __name__ == "__main__":
    unittest.main()
