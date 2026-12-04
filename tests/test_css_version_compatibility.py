"""Regression checks for CSS case version/schema compatibility and protections."""
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/elderwell-counselling-skills-studio/scripts"))

from validate_case_record import SUPPORTED, validate
from check_case_update import check_update

TEMPLATE = (ROOT / "skills/elderwell-counselling-skills-studio/assets/case-record-template.md").read_text(encoding="utf-8")


def versioned(version, schema):
    return re.sub(r"(?m)^- CSS version: [^\n]+", f"- CSS version: {version}", TEMPLATE).replace(
        "- Schema version: 1.2", f"- Schema version: {schema}"
    )


class CSSVersionCompatibility(unittest.TestCase):
    def test_supported_pairs(self):
        self.assertEqual(SUPPORTED, (
            ("0.2.0", "1.0"), ("0.2.1", "1.1"),
            ("0.2.2", "1.2"), ("0.2.3", "1.2"),
            ("0.2.4", "1.2"), ("0.2.5", "1.2"), ("0.3.0", "1.2"),
        ))
        self.assertFalse(any("Supported CSS/schema pairs" in e for e in validate(TEMPLATE)))

    def test_each_supported_pair_remains_recognised(self):
        for version, schema in SUPPORTED:
            with self.subTest(version=version, schema=schema):
                errors = validate(versioned(version, schema))
                self.assertFalse(any("Supported CSS/schema pairs" in e for e in errors), errors)

    def test_new_version_enforces_historical_section(self):
        broken = TEMPLATE.replace("### Historical adversity and harm", "### Removed history subsection", 1)
        errors = validate(broken)
        self.assertTrue(any("Historical adversity and harm baseline section" in e for e in errors), errors)

    def test_schema_12_history_protections_apply_across_editions(self):
        for version in ("0.2.2", "0.2.3", "0.2.4", "0.2.5"):
            with self.subTest(version=version):
                previous = versioned(version, "1.2")
                candidate = previous.replace("- Content scope: [Standard case scope / Historical harm included / Specified historical theme]",
                                             "- Content scope: Historical harm included")
                errors = check_update(previous, candidate)
                self.assertTrue(any("Content scope changed within the case" in e for e in errors), errors)
                candidate = previous.replace(
                    "- Content exclusions: [None at inception / named exclusions; retain exact previous value when appending new restrictions]",
                    "- Content exclusions: None"
                )
                errors = check_update(previous, candidate)
                self.assertTrue(any("Content exclusions must preserve" in e for e in errors), errors)

    def test_legacy_schema_cannot_be_silently_migrated(self):
        previous = versioned("0.2.1", "1.1")
        errors = check_update(previous, TEMPLATE)
        self.assertTrue(any("Legacy cases retain their schema" in e for e in errors), errors)

    def test_older_schema_12_is_not_a_schema_migration(self):
        for version in ("0.2.2", "0.2.3", "0.2.4"):
            with self.subTest(version=version):
                previous = versioned(version, "1.2")
                errors = check_update(previous, TEMPLATE)
                self.assertFalse(any("Legacy cases retain their schema" in e for e in errors), errors)

    def test_existing_case_cannot_acquire_a_retroactive_personhood_baseline(self):
        previous = versioned("0.2.5", "1.2")
        errors = check_update(previous, TEMPLATE)
        self.assertTrue(any("Earlier cases retain their version" in error for error in errors), errors)

    def test_personhood_baseline_is_required_for_new_cases_only(self):
        previous = TEMPLATE.replace("### Personhood baseline (inception)", "### Removed baseline")
        errors = validate(previous)
        self.assertTrue(any("Personhood baseline (inception)" in error for error in errors), errors)
        legacy = previous.replace("- CSS version: 0.3.0", "- CSS version: 0.2.5")
        self.assertFalse(any("Personhood baseline (inception)" in error for error in validate(legacy)))

    def test_unknown_version_is_rejected(self):
        errors = validate(versioned("0.2.99", "1.2"))
        self.assertTrue(any("Supported CSS/schema pairs" in e for e in errors), errors)

    def test_version_downgrade_is_rejected(self):
        errors = check_update(TEMPLATE, versioned("0.2.2", "1.2"))
        self.assertTrue(any("downgrade" in e for e in errors), errors)


if __name__ == "__main__":
    unittest.main()
