import unittest
from reconcile import demo, reconcile

class ReconciliationTests(unittest.TestCase):
    def test_demo_conservation_and_matching(self):
        bank, ledger = demo()
        matches, exceptions, result = reconcile(bank, ledger)
        self.assertEqual(len(matches), 1)
        self.assertEqual(len(exceptions), 7)
        self.assertEqual(result["matched_minor_by_currency"]["INR"], 525000)
        self.assertEqual(len(bank)+len(ledger), 2*len(matches)+len(exceptions))
        self.assertEqual(reconcile(bank, ledger), reconcile(bank, ledger))
    def test_no_guess_for_duplicate(self):
        bank, ledger = demo()
        matches, exceptions, _ = reconcile(bank, ledger)
        self.assertNotIn("PX03", [x["reference"] for x in matches])
        self.assertEqual(sum(x["reason"]=="duplicate_reference" for x in exceptions), 2)
    def test_currency_mismatch(self):
        b, l = demo()
        l[0]["currency"] = "USD"
        m, e, _ = reconcile(b[:1],l[:1])
        self.assertFalse(m)
        self.assertEqual(len(e),2)

if __name__ == "__main__":
    unittest.main()
