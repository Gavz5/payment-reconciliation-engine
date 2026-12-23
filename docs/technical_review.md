# Technical review — 24 December 2026

### Control review

An identical reference and amount on a different date was previously eligible to match. Matching now requires exact reference, amount in minor units, currency and ISO date. Duplicates still block the entire reference on the duplicated side even if the duplicate itself has an invalid amount. Missing IDs, unsupported currencies, excessive/fractional amounts and malformed rows are rejected or quarantined.

The public experiment has 41 eligible invoices. Against a deliberately simulated counterpart with 3 known faults, exact control matched all 38 clean references, with zero fault matches and zero missed clean references; 6 record-level exceptions. A reference-only baseline would match 39, including the deliberately incorrect amount. These counts are for the designed experiment only, not estimated production precision/recall.

New per-currency controls account for valid input minor units, matched totals and unmatched valid amounts on each side. Invalid records are counted separately and excluded from monetary totals. Tests cover same-reference wrong date, malformed CSV, invalid duplicate, currency separation and known fault truth.

### Boundaries

Four two-decimal currencies only (INR, USD, EUR, GBP); no FX, reversals, partial settlements or settlement-date tolerance. Strict date matching can reject legitimate delayed payments; an analyst must resolve them. Both counterpart and injected faults are simulated; source invoice amounts are adapted from the attributed public UCI mirror and not independently compared with its original workbook row by row. No independently signed bank statement or audited production performance.

### Reproduce and verify

Run `python public_study.py` to reproduce the published JSON and `python -m unittest discover -v` to execute the full suite (11 local tests passed during this review). Before publishing a new result, regenerate the JSON, run the tests, compare against source values, report all relevant benchmarks and failures, and document any data or scope changes. Tests are finite checks, not independent production certification.
