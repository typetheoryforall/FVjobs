import unittest

from relevance import relevance_score, sort_by_relevance


class RelevanceScoreTests(unittest.TestCase):
    def test_strong_fv_role_scores_title_stack_and_responsibilities(self):
        entry = {
            "id": "FV-004",
            "company": "Advanced Micro Devices (AMD)",
            "role": "Lead Formal Verification Engineer",
            "stack": ["SystemVerilog", "SVA", "JasperGold", "VC Formal"],
            "domain": ["hardware", "GPU"],
            "notes": "Sets formal strategy for graphics IP and verification.",
        }
        self.assertEqual(relevance_score(entry), 9)

    def test_explicitly_optional_fv_does_not_get_responsibility_points(self):
        entry = {
            "id": "FV-655",
            "company": "abaka.AI",
            "role": "Researcher, AI for Science",
            "stack": ["LLMs", "formal verification", "symbolic tools"],
            "domain": ["AI for science", "evaluation"],
            "notes": "FV is a nice-to-have: experience with formal verification is preferred.",
        }
        self.assertEqual(relevance_score(entry), 0)

    def test_applied_formal_methods_can_score_without_proof_assistants(self):
        entry = {
            "id": "FV-219",
            "company": "Amazon Robotics",
            "role": "Applied Scientist, Safe Control",
            "stack": ["control barrier functions", "reachability", "C++"],
            "domain": ["robotics", "safety-critical control"],
            "notes": (
                "Formal verification here means reachability analysis and invariant sets for hybrid systems "
                "(control barrier functions), not proof assistants."
            ),
        }
        self.assertEqual(relevance_score(entry), 5)

    def test_missing_optional_notes_are_allowed(self):
        entry = {
            "id": "FV-001",
            "company": "Example",
            "role": "Software Engineer",
            "stack": ["Lean"],
            "domain": ["software"],
        }
        self.assertEqual(relevance_score(entry), 3)

    def test_negated_optional_phrases_do_not_reduce_score(self):
        for note in (
            "Formal verification is not a nice-to-have; builds formal tools.",
            "Formal verification is not preferred; builds formal tools.",
            "Formal verification is not optional; builds formal tools.",
        ):
            with self.subTest(note=note):
                entry = {
                    "id": "FV-012",
                    "company": "Example",
                    "role": "Engineer",
                    "stack": ["formal verification"],
                    "domain": ["software"],
                    "notes": note,
                }
                self.assertEqual(relevance_score(entry), 5)

    def test_experience_not_required_is_not_an_optionality_penalty(self):
        entry = {
            "id": "FV-013",
            "company": "Example",
            "role": "Research Engineer",
            "stack": ["Lean"],
            "domain": ["software"],
            "notes": (
                "Prior formal verification experience is not required, but the role builds formal proof tools."
            ),
        }
        self.assertEqual(relevance_score(entry), 5)

    def test_negated_responsibility_does_not_earn_notes_points(self):
        entry = {
            "id": "FV-014",
            "company": "Example",
            "role": "Engineer",
            "stack": ["Python"],
            "domain": ["software"],
            "notes": "Does not build formal verification tools.",
        }
        self.assertEqual(relevance_score(entry), 0)

    def test_automated_verification_and_plural_proofs_are_recognized(self):
        entry = {
            "id": "FV-015",
            "company": "Example",
            "role": "PhD positions related to Automated Verification",
            "stack": ["machine-checked proofs", "Tamarin"],
            "domain": ["security protocols"],
            "notes": "Security protocol analysis and formal verification in the Tamarin group.",
        }
        self.assertEqual(relevance_score(entry), 7)

    def test_all_positive_signals_reach_ten(self):
        entry = {
            "id": "FV-010",
            "company": "Example",
            "role": "Formal Verification Engineer",
            "stack": ["Lean"],
            "domain": ["software verification"],
            "notes": "Builds and verifies formal proofs.",
        }
        self.assertEqual(relevance_score(entry), 10)

    def test_tool_names_with_punctuation_are_recognized(self):
        for tool in ("TLA+", "F*"):
            with self.subTest(tool=tool):
                entry = {
                    "id": "FV-011",
                    "company": "Example",
                    "role": "Engineer",
                    "stack": [tool],
                    "domain": ["software"],
                }
                self.assertEqual(relevance_score(entry), 3)

    def test_relevance_ties_are_stable_by_company_role_and_id(self):
        entries = [
            {"id": "FV-002", "company": "Beta", "role": "Engineer", "stack": ["Lean"], "domain": ["software"]},
            {"id": "FV-003", "company": "alpha", "role": "Engineer", "stack": ["Lean"], "domain": ["software"]},
            {"id": "FV-001", "company": "Alpha", "role": "Engineer", "stack": ["Lean"], "domain": ["software"]},
        ]
        self.assertEqual(
            [entry["id"] for entry in sort_by_relevance(entries)],
            ["FV-001", "FV-003", "FV-002"],
        )


if __name__ == "__main__":
    unittest.main()
