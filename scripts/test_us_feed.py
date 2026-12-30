import json
import unittest
from unittest.mock import patch

from check import Fetcher, list_us_feed, watch


def posting(n, text):
    return {"country": "US", "status": "active", "organization": "Example", "title": "Engineer",
            "url": f"https://example.org/jobs/{n}", "description_text": text}


class FeedTests(unittest.TestCase):
    @patch.object(Fetcher, "get")
    def test_pages_and_context(self, get):
        job = posting(1, "Formal verification")
        get.side_effect = [
            (200, "", json.dumps({"jobs": [job, posting(2, "Lean manufacturing")], "next_cursor": "a+b"})),
            (200, "", json.dumps({"jobs": [job, posting(3, "Lean theorem prover"),
                                           posting(4, "Dafny") | {"status": "expired"}]})),
        ]
        result, = watch([{"employer": "US feed", "ats": "us-feed"}])
        self.assertIn("cursor=a%2Bb", get.call_args.args[0])
        self.assertEqual(result["postings"], 3)
        self.assertEqual([m["url"].split("/")[-1] for m in result["matches"]], ["1", "3"])

    @patch.object(Fetcher, "get")
    def test_incomplete_results_are_errors(self, get):
        get.return_value = (200, "", '{"jobs": [], "next_cursor": "again"}')
        with self.assertRaisesRegex(RuntimeError, "pagination"):
            list_us_feed(Fetcher(), {})
        get.return_value = (429, "", "")
        with self.assertRaisesRegex(RuntimeError, "429"):
            list_us_feed(Fetcher(), {})
