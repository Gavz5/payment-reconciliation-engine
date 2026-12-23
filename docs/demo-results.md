# Reproducible demonstration results

These results were computed locally from the repository's fictional demo inputs. They demonstrate the workflow, not real operational performance.

## audit.json

```json
{
  "bank_records": 5,
  "ledger_records": 4,
  "matches": 1,
  "exceptions": 7,
  "input_sha256": "c07054a8660f4e11b069e0f7480d44476ba37e7d07da4be64a9210f0b98e4c97",
  "matched_minor_by_currency": {
    "INR": 525000
  }
}
```

## matches.csv

```csv
bank_id,ledger_id,reference,amount_minor,currency
B1,L1,PX01,525000,INR
```

## exceptions.csv

```csv
side,id,reference,reason
bank,B3,PX03,duplicate_reference
bank,B4,PX03,duplicate_reference
bank,B2,PX02,amount_or_currency_mismatch
ledger,L2,PX02,amount_or_currency_mismatch
ledger,L3,PX03,missing_eligible_counterpart
bank,B5,PX04,missing_eligible_counterpart
ledger,L4,PX05,missing_eligible_counterpart
```
