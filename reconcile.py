"""Deterministic, conservative reconciliation of synthetic financial records."""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

FIELDS = ("id", "reference", "amount", "currency", "date")
# This demonstration only supports these two-decimal currencies.
CURRENCIES = {"INR", "USD", "EUR", "GBP"}

def field(row, key):
    value = row.get(key)
    return "" if value is None else str(value).strip()


def normalize(row):
    item = {k: field(row, k) for k in FIELDS}
    item["currency"] = item["currency"].upper()
    if not item["id"] or not item["reference"]:
        raise ValueError("missing_id_or_reference")
    if item["currency"] not in CURRENCIES:
        raise ValueError("invalid_currency")
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", item["date"]):
            raise ValueError
        date.fromisoformat(item["date"])
    except ValueError:
        raise ValueError("invalid_date") from None
    try:
        money = Decimal(item["amount"])
        if not money.is_finite() or money <= 0 or money > Decimal("1000000000") or money != money.quantize(Decimal(".01")):
            raise ValueError("invalid_amount")
        item["minor"] = int(money * 100)
    except (InvalidOperation, OverflowError):
        raise ValueError("invalid_amount")
    return item


def reconcile(bank, ledger):
    exceptions = []
    matches = []
    eligible = {"bank": defaultdict(list), "ledger": defaultdict(list)}
    normalized_totals = {"bank": Counter(), "ledger": Counter()}
    invalid_rows = Counter()
    for side, rows in (("bank", bank), ("ledger", ledger)):
        ids = Counter(field(r, "id") for r in rows)
        references = Counter(field(r, "reference") for r in rows)
        for row in rows:
            identifier = field(row, "id")
            reference = field(row, "reference")
            try:
                item = normalize(row)
            except ValueError as exc:
                invalid_rows[side] += 1
                exceptions.append(dict(side=side, id=identifier, reference=reference, reason=str(exc)))
                continue
            normalized_totals[side][item["currency"]] += item["minor"]
            try:
                if ids[identifier] > 1:
                    raise ValueError("duplicate_id")
                if references[reference] > 1:
                    raise ValueError("duplicate_reference")
                eligible[side][reference].append(item)
            except ValueError as exc:
                exceptions.append(dict(side=side, id=identifier, reference=reference, reason=str(exc)))
    for ref in sorted(set(eligible["bank"]) | set(eligible["ledger"])):
        left, right = eligible["bank"][ref], eligible["ledger"][ref]
        if len(left) == len(right) == 1:
            a, b = left[0], right[0]
            if (a["minor"], a["currency"], a["date"]) == (b["minor"], b["currency"], b["date"]):
                matches.append(dict(bank_id=a["id"], ledger_id=b["id"], reference=ref,
                                    amount_minor=a["minor"], currency=a["currency"]))
                continue
            reason = "date_mismatch" if (a["minor"], a["currency"]) == (b["minor"], b["currency"]) else "amount_or_currency_mismatch"
        else:
            reason = "missing_eligible_counterpart"
        for side, rows in (("bank", left), ("ledger", right)):
            exceptions.extend(dict(side=side, id=r["id"], reference=ref, reason=reason) for r in rows)
    payload = json.dumps({"bank": bank, "ledger": ledger}, sort_keys=True).encode()
    summary = dict(bank_records=len(bank), ledger_records=len(ledger), matches=len(matches),
                   exceptions=len(exceptions), input_sha256=hashlib.sha256(payload).hexdigest(),
                   matched_minor_by_currency=dict(Counter()))
    totals = Counter()
    for row in matches:
        totals[row["currency"]] += row["amount_minor"]
    summary["matched_minor_by_currency"] = dict(totals)
    summary["normalized_amount_control"] = {side: {
        "valid_input_minor_by_currency": dict(normalized_totals[side]),
        "unmatched_valid_minor_by_currency": {cur: amount-totals[cur] for cur, amount in normalized_totals[side].items()},
        "invalid_records_excluded_from_amount_totals": invalid_rows[side]
    } for side in ("bank", "ledger")}
    if 2 * len(matches) + len(exceptions) != len(bank) + len(ledger):
        raise RuntimeError("Record conservation failed")
    return matches, exceptions, summary


def load(path):
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, strict=True)
        if len(set(reader.fieldnames or [])) != len(reader.fieldnames or []) or not set(FIELDS).issubset(reader.fieldnames or []):
            raise ValueError("Missing columns: " + ", ".join(FIELDS))
        rows = list(reader)
        if any(None in r or any(r[k] is None for k in FIELDS) for r in rows):
            raise ValueError("Malformed CSV row")
        return rows


def write_csv(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def demo():
    def row(i, ref, amount):
        return dict(id=i, reference=ref, amount=amount, currency="INR", date="2026-12-01")
    bank = [row("B1", "PX01", "5250.00"), row("B2", "PX02", "1840.00"),
            row("B3", "PX03", "850.00"), row("B4", "PX03", "850.00"), row("B5", "PX04", "400.00")]
    ledger = [row("L1", "PX01", "5250.00"), row("L2", "PX02", "1800.00"),
              row("L3", "PX03", "850.00"), row("L4", "PX05", "600.00")]
    return bank, ledger


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--demo", action="store_true")
    p.add_argument("--bank")
    p.add_argument("--ledger")
    p.add_argument("--out", default="output")
    args = p.parse_args()
    if args.demo:
        bank, ledger = demo()
    elif args.bank and args.ledger:
        bank, ledger = load(args.bank), load(args.ledger)
    else:
        p.error("Choose --demo or both --bank and --ledger")
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    matches, exceptions, summary = reconcile(bank, ledger)
    write_csv(out / "matches.csv", matches, ["bank_id","ledger_id","reference","amount_minor","currency"])
    write_csv(out / "exceptions.csv", exceptions, ["side","id","reference","reason"])
    (out / "audit.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
