"""Reconciliation test with real retail invoice amounts and a simulated counterpart."""
import csv
import json
import hashlib
from collections import defaultdict, Counter
from decimal import Decimal
from pathlib import Path
from reconcile import reconcile

SOURCE = Path(__file__).with_name("public_retail.csv")

def run():
    lines = list(csv.DictReader(SOURCE.read_text().splitlines()))
    by_invoice = defaultdict(list)
    for r in lines:
        by_invoice[r["invoice"]].append(r)
    # The last invoice can be cut off by the 500-line boundary.
    truncated = lines[-1]["invoice"]
    base = []
    for invoice, group in sorted(by_invoice.items()):
        total = sum((Decimal(r["quantity"])*Decimal(r["unit_price"]) for r in group), Decimal(0))
        if invoice == truncated or any(r["cancellation"] == "1" for r in group) or total <= 0 or total != total.quantize(Decimal(".01")):
            continue
        base.append(dict(id=f"R-{invoice}", reference=invoice, currency="GBP", amount=str(total), date=group[0]["timestamp"][:10]))
    simulated = [dict(r, id=f"S-{r['reference']}") for r in base]
    clean_matches, _, clean = reconcile(base, simulated)
    # Known-in-advance faults, only on the simulated side.
    simulated[0]["amount"] = str(Decimal(simulated[0]["amount"])+Decimal("1.00"))
    simulated.pop(1)
    simulated.append(dict(simulated[1], id="S-DUPLICATE"))
    matches, exceptions, fault = reconcile(base, simulated)
    expected_fault_refs = {base[i]["reference"] for i in (0,1,2)}
    expected_clean_refs = {r["reference"] for r in base} - expected_fault_refs
    actual_matches = {r["reference"] for r in matches}
    # Unsafe reference-only baseline auto-matches any reference present exactly once on both sides.
    counts = Counter(r["reference"] for r in simulated)
    reference_only = {r["reference"] for r in base if counts[r["reference"]] == 1}
    outcomes = dict(expected_fault_refs=sorted(expected_fault_refs),
        expected_clean_count=len(expected_clean_refs), exact_match_correct=len(actual_matches & expected_clean_refs),
        exact_match_false=len(actual_matches - expected_clean_refs), exact_match_missed_clean=len(expected_clean_refs - actual_matches),
        reference_only_false_matches=sorted(reference_only - expected_clean_refs),
        reference_only_matches=len(reference_only), clean_case_exact_matches=len(clean_matches))
    return dict(source_lines=len(lines), source_invoices=len(by_invoice), eligible_invoices=len(base),
                excluded_invoices=len(by_invoice)-len(base), clean_control=clean,
                simulated_fault_control=fault, known_injected_fault_evaluation=outcomes, simulated_exception_reasons=dict(Counter(e["reason"] for e in exceptions)),
                source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                scope="Public retail invoice amounts; both comparison and fault injection simulated; no actual bank-side statement.")

if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
