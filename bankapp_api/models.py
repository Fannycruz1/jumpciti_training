from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class Customer(BaseModel):
    id: str | None = None
    name: str
    username: str
    password: str
    role: str


class Account(BaseModel):
    id: str | None = None
    username: str
    accounttype: str
    # Money is stored and transmitted as whole cents. Floats cannot represent
    # values like $56.70 exactly, so repeated arithmetic on them drifts; ints
    # never do. The "_cents" suffix is deliberate — it makes a call site that
    # passes dollars fail review rather than silently being off by 100x.
    balance_cents: int
    branch_id: str


class TransactionRequest(BaseModel):
    # Rejected at the edge as a 422, before any business rule runs.
    amount_cents: int = Field(gt=0)


class TransferRequest(BaseModel):
    to_account_id: str
    amount_cents: int = Field(gt=0)


# What a single ledger row records. transfer_in/transfer_out are distinct from
# deposit/withdrawal (rather than reusing them with a counterparty attached)
# because they mean something different to the account holder: a transfer
# moved money to or from another account they control, a deposit/withdrawal
# moved it across the bank's boundary.
TransactionKind = Literal["deposit", "withdrawal", "transfer_in", "transfer_out"]


class Transaction(BaseModel):
    id: str | None = None
    account_id: str
    username: str
    kind: TransactionKind
    amount_cents: int
    # Recorded rather than recomputed, so history renders a running balance
    # without replaying every prior row, and so drift becomes detectable
    # (a stored value that stops matching a recomputation is a bug signal).
    balance_after_cents: int
    counterparty_account_id: str | None = None
    created_at: datetime


class LoginRequest(BaseModel):
    username: str
    password: str


class CustomerPublic(BaseModel):
    id: str | None = None
    name: str
    username: str
    role: str


