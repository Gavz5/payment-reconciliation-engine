import unittest
import tempfile
from pathlib import Path
from reconcile import reconcile,normalize,load
from public_study import run

def row(i,ref="P1",amount="10.00",currency="GBP",date="2026-12-01"):
    return dict(id=i,reference=ref,amount=amount,currency=currency,date=date)

class ReviewTests(unittest.TestCase):
    def test_wrong_day_never_matches(self):
        m,e,s=reconcile([row("a")],[row("b",date="2026-12-02")])
        self.assertEqual(m,[])
        self.assertEqual({r["reason"] for r in e},{"date_mismatch"})
    def test_invalid_duplicate_blocks_reference(self):
        m,e,s=reconcile([row("a"),row("x",amount="NaN")],[row("b")])
        self.assertFalse(m)
        self.assertEqual(len(e),3)
    def test_input_validation(self):
        for r in (row(None),row("a",currency="JPY"),row("a",date="2026-99-01"),row("a",amount="1.001")):
            with self.assertRaises(ValueError): normalize(r)
    def test_currency_amount_conservation(self):
        m,e,s=reconcile([row("a"),row("x","P2","4","USD")],[row("b")])
        self.assertEqual(s["matched_minor_by_currency"],{"GBP":1000})
        self.assertEqual(s["normalized_amount_control"]["bank"]["unmatched_valid_minor_by_currency"],{"GBP":0,"USD":400})
    def test_fault_truth(self):
        r=run()["known_injected_fault_evaluation"]
        self.assertEqual((r["exact_match_correct"],r["exact_match_false"],r["exact_match_missed_clean"]),(38,0,0))
        self.assertEqual(len(r["reference_only_false_matches"]),1)
    def test_malformed_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"bad.csv";p.write_text("id,reference,amount,currency,date\na,b,10,GBP\n")
            with self.assertRaises(ValueError):load(p)
