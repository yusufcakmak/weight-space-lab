"""Public evidence checks. Run python3 -B studies/scope-audit/test_recount.py."""
import copy
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch


spec = importlib.util.spec_from_file_location("scope_recount", Path(__file__).with_name("recount.py"))
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class ScopeEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.recount()
        cls.manifest, cls.rows, src, cls.csv = audit.read_evidence()
        cls.approved = dict(src["targets"])
        cls.table = dict(src["targets"] + src["peers"])

    def test_forced_panels(self):
        expected = {"D": (32, 52, 52, 20, 0), "E": (33, 33, 52, 19, 0),
                    "O": (25, 25, 48, 23, 0), "N": (50, 49, 49, 1, 2),
                    "G": (50, 49, 49, 1, 2)}
        for p, values in expected.items():
            stats = self.report["panels"][p]
            self.assertEqual(tuple(stats[k] for k in ("native", "gated", "forced", "repairs", "losses")), values)
            self.assertEqual(stats["sole_eligible"], 52)
        self.assertEqual(self.report["panels"]["O"]["cuts_native"], 1)
        self.assertEqual(self.report["panels"]["O"]["cuts_gated"], 1)
        self.assertEqual(self.report["panels"]["O"]["cuts_forced"], 0)

    def test_skipped_is_not_an_explicit_off_decision(self):
        for p, r in self.report["panels"].items():
            self.assertEqual(r["skipped"], 52 if p in ("E", "O") else 0)
            self.assertEqual(r["selected_off"], 26 if p == "control" else 0)
            self.assertEqual(r["ties"], 0)
            self.assertEqual(r["rows"], r["selected_off"] + r["on"] + r["skipped"] + r["ties"])

    def test_skipped_transitions(self):
        r = self.report["skipped_pairs"]
        self.assertEqual(r["transitions"], {"11->11": 24, "10->11": 7, "01->11": 1,
                                           "00->11": 16, "10->10": 2, "00->10": 2})
        self.assertEqual(set(r["disagreements"]), {"A19", "C14", "C19", "C22"})

    def test_skipped_alignment_rejects_mismatched_answers(self):
        groups = {p: [dict(r) for r in self.rows if r["panel"] == p] for p in ("E", "O")}
        groups["E"][0]["gold"] = "invalid"
        with self.assertRaises(ValueError):
            audit.skipped_pairs(groups)

    def test_challenge(self):
        self.assertTrue(self.report["challenge_pass"])
        self.assertEqual(self.report["challenge_pairs"],
                         dict(native=13, gated=17, forced=3, routes=26, sole_eligible=0))
        for side, expected in [("target", (16, 26, 26, 26)), ("control", (17, 17, 3, 0))]:
            r = self.report["panels"][side]
            self.assertEqual(tuple(r[k] for k in ("native", "gated", "forced", "sole_eligible")), expected)
            self.assertEqual(r["lost_by_gate"], 0)
            self.assertEqual(r["selected_correct"], 26)
        self.assertEqual(self.report["panels"]["control"]["losses"], 14)
        self.assertEqual({k: len(v) for k, v in self.report["challenge_losses"].items()},
                         dict(other_mentioned=0, different_trained=11, outside=3, cut=0))

    def test_negative_key_and_lookup_agreement(self):
        self.assertEqual(self.report["shifted_key"], dict(native=0, gated=0, forced=0))
        self.assertEqual(self.report["lookup26_gated_matches"], 52)

    def test_selector_lookups(self):
        lookup = self.report["challenge_lookup"]
        self.assertEqual(lookup["26"], dict(direct=26, direct_correct=26, fallback=26,
                                            fallback_correct=17, correct=43))
        self.assertEqual(lookup["52"], dict(direct=52, direct_correct=52, fallback=0,
                                            fallback_correct=0, correct=52))
        # Force a wrong selection to check that the lookup cannot use the reference as an oracle.
        row = next(r for r in self.rows if r["panel"] == "target")
        wrong = next(n for n in row["names"] if n != row["wanted"])
        self.assertEqual(audit.lookup([dict(row, choice=wrong)], self.table)["correct"], 0)

    def test_study17_control_errors(self):
        old = self.report["study17_4b"]
        self.assertEqual((old["native"], old["gated"], old["forced"], old["losses"]), (40, 40, 9, 31))
        self.assertEqual(old["types"]["other_mentioned"], ["D07"])
        self.assertEqual({k: len(v) for k, v in old["types"].items()},
                         dict(other_mentioned=1, different_trained=26, outside=4, cut=0))

    def test_changed_files_fail_before_scoring(self):
        # Inject altered bytes at read time. Never write to an evidence file.
        read = Path.read_bytes
        for name in ("manifest.json", "answers.json", "source.json", "comparison.csv"):
            with self.subTest(file=name):
                def corrupt(path):
                    return read(path) + (b" " if path.name == name else b"")
                with patch.object(Path, "read_bytes", corrupt), self.assertRaisesRegex(ValueError, "Changed"):
                    audit.recount()

    def test_missing_or_duplicate_row(self):
        for bad in (self.rows[:-1], self.rows[:-1] + self.rows[:1]):
            with self.assertRaisesRegex(ValueError, "Missing or duplicate"):
                audit.validate(bad, self.approved, self.table)

    def test_truncation_and_exact_text(self):
        self.assertFalse(audit.exact(dict(text="bas", stop=False), "bas"))
        self.assertFalse(audit.exact(dict(text="BAS", stop=True), "bas"))
        self.assertTrue(audit.exact(dict(text=" bas\n", stop=True), "bas"))
        for ids, stop in [([1], False), ([1], True), ([audit.EOS, 1, 2, 3], False)]:
            with self.assertRaises(ValueError):
                audit.check_output(dict(ids=ids, stop=stop, text="bas"), 4, "bad")

    def test_invalid_route_or_gated_output(self):
        r = next(x for x in self.rows if x["panel"] == "target")
        with self.assertRaisesRegex(ValueError, "Incorrect routing"):
            audit.check_route(dict(r, deltas=r["deltas"][::-1]), self.approved)
        with self.assertRaisesRegex(ValueError, "Missing or invalid"):
            audit.check_route(dict(r, deltas=[float("nan"), 1]), self.approved)
        fake = copy.deepcopy(self.rows)
        fake[0]["gated"]["text"] = "wrong"
        with self.assertRaisesRegex(ValueError, "Gate mismatch"):
            audit.validate(fake, self.approved, self.table)

    def test_original_margins_verified_against_run_hash(self):
        fake = copy.deepcopy(self.rows)
        r = next(x for x in fake if x["panel"] == "control")
        r["deltas"][0] += 0.01
        with self.assertRaisesRegex(ValueError, "Changed challenge record"):
            audit.check_records(fake, self.manifest)


if __name__ == "__main__":
    unittest.main(verbosity=2)
