import importlib.util
import json
import pathlib
import unittest

import yaml

from ranking import focus_order_key, sort_by_focus
from validate import focus_warnings

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE_SPEC = importlib.util.spec_from_file_location("fvjobs_site", ROOT / "scripts" / "site.py")
if SITE_SPEC is None or SITE_SPEC.loader is None:
    raise RuntimeError("could not load site generator for tests")
SITE_GENERATOR = importlib.util.module_from_spec(SITE_SPEC)
SITE_SPEC.loader.exec_module(SITE_GENERATOR)

def entry(ident, focus=None, posted=None, company="Example", role="Engineer"):
    value = {
        "id": ident,
        "company": company,
        "role": role,
        "category": "software",
        "url": "https://example.com/job",
        "location": "Anywhere",
        "remote": "remote-worldwide",
        "stack": ["Lean"],
        "domain": ["software"],
        "seniority": "engineer",
        "last_verified": "2026-01-01",
    }
    if focus is not None:
        value["fv_focus"] = focus
    if posted is not None:
        value["posted"] = posted
    return value


class FocusRankingTests(unittest.TestCase):
    def test_newest_first_puts_undated_roles_last(self):
        roles = [
            entry("FV-001", "peripheral", "2026-01-02"),
            entry("FV-002", "core", "2026-03-01"),
            entry("FV-003", "mixed"),
            entry("FV-004", "core", "2026-02-01"),
        ]
        self.assertEqual(
            [role["id"] for role in SITE_GENERATOR.newest_first(roles)],
            ["FV-002", "FV-004", "FV-001", "FV-003"],
        )

    def test_tiers_sort_before_unclassified_fallback(self):
        roles = [
            entry("FV-005"),
            entry("FV-004", "peripheral"),
            entry("FV-003", "mixed"),
            entry("FV-002", "core"),
        ]
        self.assertEqual(
            [role["id"] for role in sort_by_focus(roles)],
            ["FV-002", "FV-003", "FV-004", "FV-005"],
        )

    def test_newest_posting_first_within_each_tier(self):
        roles = [
            entry("FV-001", "core", "2026-01-03"),
            entry("FV-002", "core", "2026-02-01"),
            entry("FV-003", "mixed", "2026-03-01"),
            entry("FV-004", "mixed", "2026-02-28"),
        ]
        self.assertEqual(
            [role["id"] for role in sort_by_focus(roles)],
            ["FV-002", "FV-001", "FV-003", "FV-004"],
        )

    def test_missing_posting_dates_follow_dated_roles_in_each_group(self):
        roles = [
            entry("FV-001", "core"),
            entry("FV-002", "core", "2026-01-01"),
            entry("FV-003"),
            entry("FV-004", posted="2026-03-01"),
        ]
        self.assertEqual(
            [role["id"] for role in sort_by_focus(roles)],
            ["FV-002", "FV-001", "FV-004", "FV-003"],
        )

    def test_equal_dates_use_company_role_and_id_tie_breakers(self):
        roles = [
            entry("FV-003", "mixed", "2026-02-01", "Beta"),
            entry("FV-002", "mixed", "2026-02-01", "alpha"),
            entry("FV-004", "mixed", "2026-02-01", "Alpha", "Z Engineer"),
            entry("FV-001", "mixed", "2026-02-01", "Alpha", "A Engineer"),
        ]
        self.assertEqual(
            [role["id"] for role in sort_by_focus(roles)],
            ["FV-001", "FV-002", "FV-004", "FV-003"],
        )

    def test_missing_classification_is_unclassified_and_sortable(self):
        roles = [entry("FV-002"), entry("FV-001", posted="2026-01-01")]
        self.assertEqual(
            [role["id"] for role in sort_by_focus(roles)],
            ["FV-001", "FV-002"],
        )

    def test_invalid_focus_is_not_silently_assigned(self):
        for focus in ("unknown", None):
            with self.subTest(focus=focus):
                role = entry("FV-001", focus)
                if focus is None:
                    role["fv_focus"] = None
                with self.assertRaisesRegex(ValueError, "invalid fv_focus"):
                    focus_order_key(role)


class FocusSchemaTests(unittest.TestCase):
    def setUp(self):
        from jsonschema import Draft202012Validator

        schema = json.loads((ROOT / "data" / "schema.json").read_text(encoding="utf-8"))
        self.validator = Draft202012Validator(schema)

    def test_all_three_focus_values_are_valid(self):
        for focus in ("core", "mixed", "peripheral"):
            with self.subTest(focus=focus):
                self.assertEqual(
                    list(self.validator.iter_errors([entry("FV-001", focus)])),
                    [],
                )

    def test_invalid_focus_value_is_rejected(self):
        for focus in ("optional", None, 1, ""):
            with self.subTest(focus=focus):
                role = entry("FV-001")
                role["fv_focus"] = focus
                errors = list(self.validator.iter_errors([role]))
                self.assertEqual(
                    {tuple(error.absolute_path) for error in errors},
                    {(0, "fv_focus")},
                )

    def test_missing_focus_remains_valid(self):
        self.assertEqual(
            list(self.validator.iter_errors([entry("FV-001")])),
            [],
        )


class ExistingDataCompatibilityTests(unittest.TestCase):
    def test_every_open_role_has_a_valid_focus(self):
        jobs = yaml.safe_load((ROOT / "data" / "jobs.yml").read_text(encoding="utf-8"))
        self.assertTrue(jobs)
        self.assertTrue(all(role.get("fv_focus") in {"core", "mixed", "peripheral"} for role in jobs))

    def test_missing_focus_warns_only_for_open_roles(self):
        open_roles = [entry("FV-001"), entry("FV-002", "core")]
        warnings = focus_warnings(open_roles, "jobs.yml")
        self.assertEqual(len(warnings), 1)
        self.assertIn("missing fv_focus", warnings[0])
        self.assertEqual(focus_warnings(open_roles, "archive.yml"), [])


class FocusSiteMetadataTests(unittest.TestCase):
    def test_focus_filter_counts_open_tiers_and_keeps_unclassified_in_any(self):
        markup = SITE_GENERATOR.focus_options([{"fv_focus": "core"}, {"fv_focus": "core"},
                                               {"fv_focus": "peripheral"}, {}])
        self.assertIn('value="" checked><span>Any<small>4', markup)
        self.assertIn('value="core"><span>Core<small>2', markup)
        self.assertIn('value="peripheral"', markup)
        self.assertNotIn('value="mixed"', markup)

    def test_focus_is_default_and_newest_remains_available(self):
        template = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
        self.assertIn('<option value="focus" selected>Most relevant</option>', template)
        self.assertIn('<option value="newest">Newest first</option>', template)
        self.assertNotIn("hide-peripheral", template)

    def test_open_cards_emit_focus_metadata_without_numerical_scores(self):
        for focus in ("core", "mixed", "peripheral"):
            with self.subTest(focus=focus):
                markup = SITE_GENERATOR.job(entry("FV-001", focus))
                self.assertIn(f'data-focus="{focus}"', markup)
                self.assertNotIn("data-relevance=", markup)

    def test_unclassified_and_archived_cards_have_no_classification_tier(self):
        unclassified = SITE_GENERATOR.job(entry("FV-001"))
        archived_entry = entry("FV-002", "peripheral")
        archived_entry["closed"] = "2026-02-01"
        archived = SITE_GENERATOR.job(archived_entry, closed=True)
        self.assertIn('data-focus=""', unclassified)
        self.assertNotIn("data-focus=", archived)


if __name__ == "__main__":
    unittest.main()
