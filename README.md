# Payment Reconciliation Engine

A financial operations reference implementation for reconciling settled bank receipts against an internal ledger. The demo uses **entirely synthetic data**. It does not connect to a bank or accept production credentials.

## Business problem
Payment operations teams need a reproducible way to determine which receipts can be reconciled automatically and which require human review. A wrong auto-match can be worse than an unresolved item.

## Approach
- Validate unique IDs, dates, positive amounts and ISO-like three-letter currency codes.
- Match exact reference + amount in minor currency units + currency.
- Hold duplicate references, missing identifiers and ambiguous records; never guess.
- Match one-to-one only. Report unmatched bank and ledger items, including mismatched amounts.
- Produce structured CSV and a JSON audit summary with a stable input checksum.

```mermaid
flowchart LR
 A[Bank receipts] --> C[Validation]
 B[Book ledger] --> C
 C --> D[Exact match and ambiguity check]
 D --> E[Matched]
 D --> F[Exception queue]
 E --> G[Audit summary]
 F --> G
```

## Run the case study
Python 3.10+; no external dependencies.
```bash
python reconcile.py --demo --out output
python -m unittest discover -v
```
Or use your own non-sensitive **test** CSVs:
```bash
python reconcile.py --bank bank.csv --ledger ledger.csv --out output
```
Both CSVs require `id,reference,amount,currency,date`. Amounts have two decimal places; the sample uses INR. Dates use ISO YYYY-MM-DD. Output: `matches.csv`, `exceptions.csv`, `audit.json`.

## Controls demonstrated
Idempotent reruns (deterministic results), exact monetary arithmetic, duplicate detection, traceable exception reason, reconciliation counts and checksum. This intentionally does not handle partial settlements, FX conversions, reversals or fuzzy matching; those require additional review and policy controls.

## Portfolio relevance
Payment operations, banking controls, financial automation, Python engineering and audit readiness. This is a demonstration, not a live enterprise deployment.

## Reproducible demonstration result
Demo result: 5 bank records + 4 ledger records → 1 exact match (₹5,250) and 7 record-level exceptions. Every record is accounted for.

The three unit tests included in this repository passed locally.
