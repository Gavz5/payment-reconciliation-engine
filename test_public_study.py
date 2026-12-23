import unittest
import json
from pathlib import Path
import public_study

class PublicStudyTests(unittest.TestCase):
    def test_case_invariants(self):
        r=public_study.run()
        self.assertEqual(r["eligible_invoices"],41)
        self.assertEqual(r["clean_control"]["matches"],41)
        self.assertEqual(r["clean_control"]["exceptions"],0)
        fault=r["simulated_fault_control"]
        self.assertEqual((fault["matches"],fault["exceptions"]),(38,6))
        self.assertEqual(2*fault["matches"]+fault["exceptions"],fault["bank_records"]+fault["ledger_records"])
    def test_published_output_reproducible(self):
        expected=json.loads(Path(__file__).with_name("public_results.json").read_text())
        self.assertEqual(public_study.run(),expected)

if __name__ == "__main__":
    unittest.main()
