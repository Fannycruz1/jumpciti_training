from repo import CustomerRepo, AccountRepo


class CustomerNotFoundError(Exception):
    pass


class AccountNotFoundError(Exception):
    pass


class InvalidCredentialsError(Exception):
    pass


class SavingsAccount:
    MIN_BALANCE = 0

    @classmethod
    def deposit(cls, balance, amount):
        if amount <= 0:
            raise ValueError("Deposit amount must be greater than 0")
        return balance + amount

    @classmethod
    def withdraw(cls, balance, amount):
        if amount <= 0:
            raise ValueError("Withdrawal amount must be greater than 0")
        if balance - amount < cls.MIN_BALANCE:
            raise ValueError("Withdrawal denied: no overdraft allowed on savings accounts")
        return balance - amount


class CheckingAccount:
    OVERDRAFT_LIMIT = 200

    @classmethod
    def deposit(cls, balance, amount):
        if amount <= 0:
            raise ValueError("Deposit amount must be greater than 0")
        return balance + amount

    @classmethod
    def withdraw(cls, balance, amount):
        if amount <= 0:
            raise ValueError("Withdrawal amount must be greater than 0")
        if balance - amount < -cls.OVERDRAFT_LIMIT:
            raise ValueError("Withdrawal denied: exceeds overdraft limit")
        return balance - amount


_ACCOUNT_TYPES = {
    "saving": SavingsAccount,
    "checking": CheckingAccount,
}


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
        if customer is None or customer.password != password:
            raise InvalidCredentialsError("Invalid username or password")
        return customer


class AccountService:
    """Account CRUD plus deposit/withdraw business rules per account type."""

    def __init__(self):
        self._repo = AccountRepo()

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

    def deposit(self, account_id, amount):
        account = self.get_by_id(account_id)
        account_type = _ACCOUNT_TYPES[account.accounttype]
        new_balance = account_type.deposit(account.balance, amount)
        return self._repo.update_balance(account_id, new_balance)

    def withdraw(self, account_id, amount):
        account = self.get_by_id(account_id)
        account_type = _ACCOUNT_TYPES[account.accounttype]
        new_balance = account_type.withdraw(account.balance, amount)
        return self._repo.update_balance(account_id, new_balance)
