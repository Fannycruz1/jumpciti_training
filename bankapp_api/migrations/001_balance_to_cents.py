"""Convert Account.balance (float dollars) to Account.balance_cents (int).

Dry run:  python migrations/001_balance_to_cents.py
Apply:    python migrations/001_balance_to_cents.py --apply

Run from the bankapp_api/ directory so `db` imports.

Safe to run more than once: a document is migrated only when it still has the
old `balance` field and no `balance_cents`. The old field is removed in the
same update as the new one is written, so no document is ever left with both
— which is what makes "has this been migrated?" answerable by looking at it.

The rename is the point. Had the field kept its name and only changed type,
`balance: 100` would be ambiguous forever: $100.00 before migration, $1.00
after, with no way to tell which from the document alone.
"""

import sys
from decimal import Decimal

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent))

from db import accounts_collection  # noqa: E402


def to_cents(balance):
    """Exact float-dollars -> int-cents, or None if it isn't a whole cent.

    Via Decimal(str(x)) rather than x * 100: the float 1.15 times 100 is
    114.99999999999999, which would truncate away a cent. str() gives back the
    decimal literal the value was written as, and Decimal multiplies it exactly.

    round() would also survive that case, but it papers over the one that
    matters: round(300.354 * 100) silently returns 30035, discarding a real
    fraction of a cent. Exact arithmetic lets the caller detect it and stop.
    """
    scaled = Decimal(str(balance)) * 100
    return int(scaled) if scaled == scaled.to_integral_value() else None


def main():
    apply = "--apply" in sys.argv

    pending = list(accounts_collection.find({
        "balance": {"$exists": True},
        "balance_cents": {"$exists": False},
    }))
    already = accounts_collection.count_documents({"balance_cents": {"$exists": True}})

    print(f"{len(pending)} to migrate, {already} already migrated\n")
    if not pending:
        print("Nothing to do.")
        return 0

    planned, rejected = [], []
    for doc in pending:
        cents = to_cents(doc["balance"])
        (rejected if cents is None else planned).append((doc, cents))

    for doc, cents in planned:
        print(f"  {str(doc['_id'])[:8]}.. {doc.get('username'):<12} "
              f"{doc['balance']!r:>10} -> {cents} cents")

    for doc, _ in rejected:
        print(f"  {str(doc['_id'])[:8]}.. {doc.get('username'):<12} "
              f"{doc['balance']!r:>10} -> REFUSED: sub-cent precision")

    # A fractional cent means the stored value was never really money. Rounding
    # it here would silently invent or destroy a fraction of a cent, so stop and
    # let a person decide instead.
    if rejected:
        print(f"\nAborted: {len(rejected)} balance(s) are not a whole number of "
              f"cents. Nothing was written. Resolve these by hand, then re-run.")
        return 1

    if not apply:
        print(f"\nDry run — nothing written. Re-run with --apply to commit.")
        return 0

    for doc, cents in planned:
        accounts_collection.update_one(
            {"_id": doc["_id"]},
            {"$set": {"balance_cents": cents}, "$unset": {"balance": ""}},
        )
    print(f"\nMigrated {len(planned)} account(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
