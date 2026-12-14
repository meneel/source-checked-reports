import unittest

from evaluate import SPLITS, baseline, checked, load, replay, score


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.documents = load("documents")

    def test_fixture_and_expected_metrics(self):
        expected = {
            "development": ((6, 18, 6, 6, 6, 18), (6, 6, 6, 6, 18, 18)),
            "held-out": ((4, 12, 4, 4, 4, 12), (4, 4, 4, 4, 12, 12)),
            "challenge": ((4, 6, 4, 4, 2, 4), (4, 4, 4, 4, 4, 4)),
        }
        ids = []
        for split in SPLITS:
            rows = load(split)
            ids.extend(row["id"] for row in rows)
            with self.subTest(split=split):
                self.assertEqual(
                    [score(rows, self.documents, method) for method in (baseline, checked)],
                    list(expected[split]),
                )
        self.assertEqual(len(ids), 48)
        self.assertEqual(len(set(ids)), 48)

    def test_wrong_subject_with_identical_text_abstains(self):
        row = next(row for row in load("challenge") if row["category"] == "wrong_subject")
        ref = row["citations"][0]
        self.assertEqual(self.documents[ref]["excerpt"], row["claim"])
        self.assertEqual(baseline(row, self.documents), ref)
        self.assertIsNone(checked(row, self.documents))

    def test_unknown_and_ambiguous_sources_abstain(self):
        row = next(row for row in load("development") if row["category"] == "ambiguous")
        self.assertIsNone(checked(row, self.documents))
        self.assertIsNone(checked(dict(row, citations=["DOES-NOT-EXIST"]), self.documents))

    def test_retry_uses_existing_document(self):
        result = replay(self.documents)
        self.assertTrue(result["initial"].startswith("Abstain"))
        self.assertIn("[DOC-SYN-27-1]", result["after_replay"])


if __name__ == "__main__":
    unittest.main()
