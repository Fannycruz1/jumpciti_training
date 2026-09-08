from datetime import datetime, timezone

from repo import CustomerRepo, AccountRepo, TransactionRepo
from security import verify_password


class CustomerNotFoundError(Exception):
    pass


class AccountNotFoundError(Exception):
    pass


class InvalidCredentialsError(Exception):
    pass


class SameAccountTransferError(Exception):
    pass


class SavingsAccount:
    MIN_BALANCE_CENTS = 0

    @classmethod
    def deposit(cls, balance_cents, amount_cents):
        if amount_cents <= 0:
            raise ValueError("Deposit amount must be greater than 0")
        return balance_cents + amount_cents

    @classmethod
    def withdraw(cls, balance_cents, amount_cents):
        if amount_cents <= 0:
            raise ValueError("Withdrawal amount must be greater than 0")
        if balance_cents - amount_cents < cls.MIN_BALANCE_CENTS:
            raise ValueError("Withdrawal denied: no overdraft allowed on savings accounts")
        return balance_cents - amount_cents


class CheckingAccount:
    OVERDRAFT_LIMIT_CENTS = 20_000  # $200.00

    @classmethod
    def deposit(cls, balance_cents, amount_cents):
        if amount_cents <= 0:
            raise ValueError("Deposit amount must be greater than 0")
        return balance_cents + amount_cents

    @classmethod
    def withdraw(cls, balance_cents, amount_cents):
        if amount_cents <= 0:
            raise ValueError("Withdrawal amount must be greater than 0")
        if balance_cents - amount_cents < -cls.OVERDRAFT_LIMIT_CENTS:
            raise ValueError("Withdrawal denied: exceeds overdraft limit")
        return balance_cents - amount_cents


_ACCOUNT_TYPES = {
    "saving": SavingsAccount,
    "checking": CheckingAccount,
}


class UnknownAccountTypeError(Exception):
    pass


def _rules_for(account):
    """Business rules for an account's type.

    A record with an unrecognised type is a data problem, not a caller
    problem — surfaced as a named error so it becomes a logged 500 rather
    than a bare KeyError from inside a balance calculation.
    """
    try:
        return _ACCOUNT_TYPES[account.accounttype]
    except KeyError:
        raise UnknownAccountTypeError(
            f"Account {account.id} has unknown type {account.accounttype!r}"
        )


class CustomerService:
    """Admin-facing customer management."""

    def __init__(self):
        self._repo = CustomerRepo()

    def get_all(self):
        return self._repo.get_all()

    def get_by_id(self, customer_id):
        customer = self._repo.get_by_id(customer_id)
        if customer is None:
            raise CustomerNotFoundError(f"Customer {customer_id} not found")
        return customer

    def get_by_username(self, username):
        """Look up a customer by username; returns None when there is no match."""
        return self._repo.get_by_username(username)

    def create(self, customer):
        return self._repo.create(customer)

    def update(self, customer_id, customer):
        self.get_by_id(customer_id)
        return self._repo.update(customer_id, customer)

    def delete(self, customer_id):
        self.get_by_id(customer_id)
        self._repo.delete(customer_id)

    def authenticate(self, username, password):
        customer = self._repo.get_by_username(username)
        if customer is None or not verify_password(password, customer.password):
            raise InvalidCredentialsError("Invalid username or password")
        return customer


class AccountService:
    """Account CRUD plus deposit/withdraw business rules per account type."""

    def __init__(self):
        self._repo = AccountRepo()
        self._txn_repo = TransactionRepo()

    def get_all(self):
        return self._repo.get_all()

    def get_by_id(self, account_id):
        account = self._repo.get_by_id(account_id)
        if account is None:
            raise AccountNotFoundError(f"Account {account_id} not found")
        return account

    def get_by_username(self, username):
        return self._repo.get_by_username(username)

    def create(self, account):
        return self._repo.create(account)

    def delete(self, account_id):
        self.get_by_id(account_id)
        self._repo.delete(account_id)

    def get_transactions(self, account_id, limit=20):
        self.get_by_id(account_id)
        return self._txn_repo.get_by_account(account_id, limit)

    def deposit(self, account_id, amount_cents):
        account = self.get_by_id(account_id)
        new_balance_cents = _rules_for(account).deposit(account.balance_cents, amount_cents)
        ledger_fields = {
            "username": account.username,
            "kind": "deposit",
            "amount_cents": amount_cents,
            "counterparty_account_id": None,
            "created_at": datetime.now(timezone.utc),
        }
        updated_account, _ = self._repo.apply_with_ledger(account_id, new_balance_cents, ledger_fields)
        return updated_account

    def withdraw(self, account_id, amount_cents):
        account = self.get_by_id(account_id)
        new_balance_cents = _rules_for(account).withdraw(account.balance_cents, amount_cents)
        ledger_fields = {
            "username": account.username,
            "kind": "withdrawal",
            "amount_cents": amount_cents,
            "counterparty_account_id": None,
            "created_at": datetime.now(timezone.utc),
        }
        updated_account, _ = self._repo.apply_with_ledger(account_id, new_balance_cents, ledger_fields)
        return updated_account

    def transfer(self, from_account_id, to_account_id, amount_cents):
        if from_account_id == to_account_id:
            raise SameAccountTransferError("Cannot transfer to the same account")

        from_account = self.get_by_id(from_account_id)
        to_account = self.get_by_id(to_account_id)

        # Computed before either write, so a rule violation on either side
        # (overdraft limit, unknown account type) aborts before anything is
        # persisted — the transaction below only ever commits a valid pair.
        new_from_balance = _rules_for(from_account).withdraw(from_account.balance_cents, amount_cents)
        new_to_balance = _rules_for(to_account).deposit(to_account.balance_cents, amount_cents)

        now = datetime.now(timezone.utc)
        from_account_updated, to_account_updated, _, _ = self._repo.apply_transfer_with_ledger(
            from_account_id, new_from_balance,
            {"username": from_account.username, "kind": "transfer_out", "amount_cents": amount_cents, "created_at": now},
            to_account_id, new_to_balance,
            {"username": to_account.username, "kind": "transfer_in", "amount_cents": amount_cents, "created_at": now},
        )
        # Transfers here are restricted (in main.py) to two accounts owned by
        # the same caller, so returning both is safe — neither side belongs
        # to a stranger — and saves the frontend a second round trip to learn
        # what the destination account's new balance is.
        return from_account_updated, to_account_updated
