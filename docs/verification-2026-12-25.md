# Verification • 25 December 2026

Tested revision [01a637d](https://github.com/Gavz5/payment-reconciliation-engine/tree/01a637debdb260d18cc3ee404773d44cf843bc9f). Python 3.12.16, local run. All 11 tests passed. The rerun matched [the saved results](../public_results.json) by JSON value.

41 eligible invoices totalled £16,835.99. With simulated amount, missing-record and duplicate faults the matcher retained 38 correct matches and zero false matches. The comparison statement was simulated.

## Worked example

Separate teaching example with hypothetical inputs. Copy into Python 3 with assertions enabled. [Reference](https://docs.stripe.com/api/idempotent_requests) · [Refund creation](https://docs.stripe.com/api/refunds/create)

```python
# Partial refund retries | illustrative local simulation, no Stripe API call
# Amounts in paise. Only successful creations within the key retention window.
saved = {}
def refund(key, amount):
    if key in saved:
        if saved[key][1] != amount:
            raise ValueError("Changed amount on retry")
        return saved[key]
    if amount <= 0 or sum(a for _, a in saved.values()) + amount > 500000:
        raise ValueError("Invalid refund amount")
    saved[key] = (len(saved)+1, amount)
    return saved[key]

refund("first", 200000)  # discard response to simulate timeout
assert refund("first", 200000) == (1, 200000)
assert len(saved) == 1
assert refund("new", 200000) == (2, 200000)
for key, amount in [("first", 100000), ("third", 200000)]:
    try:
        refund(key, amount)
    except ValueError:
        continue
    raise AssertionError("Unsafe request accepted")
print(len(saved), "refunds with two distinct keys, INR", sum(a for _, a in saved.values())//100)
```

Observed output

```text
2 refunds with two distinct keys, INR 4000
```

## Reproduce the project checks

From the tested revision run `python -m unittest discover -v` and `python public_study.py`. Compare the second command’s JSON with public_results.json. The test count excludes any separate teaching example above. These checks cover the documented scenarios only.

[Technical review](technical_review.md)

```text
test_currency_amount_conservation (test_deep_review.ReviewTests.test_currency_amount_conservation) ... ok
test_fault_truth (test_deep_review.ReviewTests.test_fault_truth) ... ok
test_input_validation (test_deep_review.ReviewTests.test_input_validation) ... ok
test_invalid_duplicate_blocks_reference (test_deep_review.ReviewTests.test_invalid_duplicate_blocks_reference) ... ok
test_malformed_csv (test_deep_review.ReviewTests.test_malformed_csv) ... ok
test_wrong_day_never_matches (test_deep_review.ReviewTests.test_wrong_day_never_matches) ... ok
test_case_invariants (test_public_study.PublicStudyTests.test_case_invariants) ... ok
test_published_output_reproducible (test_public_study.PublicStudyTests.test_published_output_reproducible) ... ok
test_currency_mismatch (test_reconcile.ReconciliationTests.test_currency_mismatch) ... ok
test_demo_conservation_and_matching (test_reconcile.ReconciliationTests.test_demo_conservation_and_matching) ... ok
test_no_guess_for_duplicate (test_reconcile.ReconciliationTests.test_no_guess_for_duplicate) ... ok

----------------------------------------------------------------------
Ran 11 tests in 0.010s

OK
```
