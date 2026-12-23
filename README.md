# Payment Reconciliation Engine

## Technical review (24 December 2026)

Added exact-date control, input bounds, per-currency amount controls and a reference-only comparator against known injected faults. **11 local tests passed.** Read the [technical review](docs/technical_review.md) for verified results, failure cases, reproduction steps and limitations.

## Public-data / public-reference case study (23 December 2026)

The study groups public retail lines into invoice totals, excludes cancelled/nonpositive invoices and the potentially incomplete final invoice (41 of 45 invoice IDs eligible). A simulated counterpart matches all 41 in the clean control; injecting a £1 discrepancy, one omission and one duplicate on that counterpart yields 38 matches and 6 record-level exceptions. The counterpart and injected faults are fictional; no independent bank statement, real settlement reconciliation or measured production accuracy is claimed.

Reproduce: `python public_study.py`; verify: `python -m unittest discover -v`. Inspect the [published result](public_results.json) and [runner](public_study.py). 
**Public data attribution:** Daqing Chen (2015), [Online Retail, UCI Machine Learning Repository](https://doi.org/10.24432/C5BW33), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Adapted from the first 500 rows as provided by the [public CSV mirror (pinned blob commit available via its history)](https://github.com/rkharwar-nv/dataset_analysis/blob/main/samples/uci-online-retail-sample.csv), blob SHA `de8181d2977a9ab3b0dc1c48352abb9db4a95075`. Source invoice/customer identifiers replaced with sequential aliases; descriptions and stock codes removed; country names converted to alpha-2 codes; 1 December 2010 UK-local timestamps assumed GMT; quantity and unit price retained. This is a sample obtained via a mirror, not independently compared row-by-row with the original XLSX. The adapted `public_retail.csv` checksum is recorded in the result. No employer, university or confidential records are included. The source-data license applies to the adapted CSV, separately from any code license.



A financial operations reference implementation for reconciling settled bank receipts against an internal ledger. The original demo uses synthetic data; a separate public-data test uses genuine retail invoice totals with a simulated counterpart. It does not connect to a bank or accept production credentials.

## Business problem
Payment operations teams need a reproducible way to determine which receipts can be reconciled automatically and which require human review. A wrong auto-match can be worse than an unresolved item.

## Approach
- Validate unique IDs, dates, positive amounts and supported two-decimal INR, USD, EUR and GBP currencies.
- Match exact reference + amount in minor currency units + currency + date.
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

See the updated test count above.
