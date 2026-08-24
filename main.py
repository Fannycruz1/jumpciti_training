"""Entry point for the console banking app."""
"""
BankApp: Single Flow Console Application
Main -> Welcome Message -> Login -> Admin/Customer Dashboard -> Concluding Message
Run once, see the whole flow, top to bottom.
"""

from abc import ABC, abstractmethod
from enum import Enum


# ---------------------------------------------------------------------------
# Interface
# ---------------------------------------------------------------------------

class AccountOperations(ABC):
    """Interface: So when I create a checking and savings account class 
    it will need to follow the rules established by AccountOperations."""

    @abstractmethod
    def deposit(self, amount, note=""):
        ...

    @abstractmethod
    def withdraw(self, amount):
        ...


# ---------------------------------------------------------------------------
# Account hierarchy
# ---------------------------------------------------------------------------
"""This is reusable code that stores account information like an account id, owner id, and balance."""
"""Every account needs these three pieces of information so initalizing them in the parent makes sense"""
class Account(ABC):
    """Abstract base. Holds shared state only -- no money-movement rules here."""

    def __init__(self, account_id, owner_id, balance=0.0):
        self._account_id = account_id
        self._owner_id = owner_id
        self._balance = balance

    """These following properties are read-only. The balance is encapsulated and cannot be set directly from outside the class."""
    """The parent class provides read-only accessm while the child classes control how the balence changes"""
    @property
    def account_id(self):
        return self._account_id

    @property
    def owner_id(self):
        return self._owner_id

    @property
    def balance(self):          # getter only -- no public setter (encapsulation)
        return self._balance

    def __repr__(self):
        return (f"{self.__class__.__name__}(id={self._account_id}, "
                f"owner={self._owner_id}, balance={self._balance:.2f})")


class SavingsAccount(Account, AccountOperations):
    MIN_BALANCE = 100.0

    def deposit(self, amount, note=""):
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
        self._balance += amount
        return self._balance

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")
        if self._balance - amount < SavingsAccount.MIN_BALANCE:
            raise ValueError(
                f"Withdrawal denied: savings accounts cannot drop below "
                f"${SavingsAccount.MIN_BALANCE:.2f} (no overdraft allowed)"
            )
        self._balance -= amount
        return self._balance


class CheckingAccount(Account, AccountOperations):
    def __init__(self, account_id, owner_id, balance=0.0, overdraft_limit=200.0):
        super().__init__(account_id, owner_id, balance)
        self._overdraft_limit = overdraft_limit

    def deposit(self, amount, note=""):
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
        self._balance += amount
        return self._balance

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")
        if self._balance - amount < -self._overdraft_limit:
            raise ValueError(
                f"Withdrawal denied: exceeds overdraft limit of "
                f"${self._overdraft_limit:.2f}"
            )
        self._balance -= amount
        return self._balance


# ---------------------------------------------------------------------------
# User hierarchy
# ---------------------------------------------------------------------------
"""This contains all the information a Admin or Customer user may need."""
class User(ABC):
    def __init__(self, username, password):
        """All using internal attributes."""
        self._username = username
        self._password = password

    @property
    def username(self):
        return self._username

    def check_password(self, attempt):
        return self._password == attempt

    @abstractmethod
    def role(self):
        """Every type of user must havea role."""
        ...


class Admin(User):
    def role(self):
        return "admin"


class Customer(User):
    def __init__(self, customer_id, name, username, password, branch_id="BR1"):
        #This uses the function User __init__ to set the user and pass
        super().__init__(username, password)
        self._id = customer_id
        self._name = name
        self._branch_id = branch_id
        self._accounts = []          # list of Account, owned by this customer
        """Initialize the customer with a list of accounts, name, id, branch id, and accounts"""
    @property
    def id(self):
        return self._id

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        if not value or not value.strip():
            raise ValueError("Name cannot be empty")
        self._name = value

    @property
    def accounts(self):
        return self._accounts

    def add_account(self, account):
        self._accounts.append(account)

    def role(self):
        return "customer"

    def __repr__(self):
        return f"Customer(id={self._id}, name={self._name!r}, accounts={len(self._accounts)})"


# ---------------------------------------------------------------------------
# Transaction (kept minimal but real -- records every money movement)
# ---------------------------------------------------------------------------

class TxnType(Enum):
    DEPOSIT = "DEPOSIT"
    WITHDRAWAL = "WITHDRAWAL"
    TRANSFER = "TRANSFER"


class Transaction:
    def __init__(self, txn_id, from_account, to_account, amount, txn_type):
        self._txn_id = txn_id
        self._from_account = from_account
        self._to_account = to_account
        self._amount = amount
        self._type = txn_type

    def __repr__(self):
        return (f"[{self._txn_id}] {self._type.value}: "
                f"{self._from_account} -> {self._to_account} : ${self._amount:.2f}")


# ---------------------------------------------------------------------------
# Bank: the service layer. Owns every collection, enforces "who can do what".
# ---------------------------------------------------------------------------

class Bank:
    def __init__(self, name):
        self._name = name
        self._users = {}          # username -> User          (dict lookup)
        self._customers = {}      # customer_id -> Customer   (dict lookup)
        self._accounts = {}       # account_id -> Account     (dict lookup)
        self._branch_codes = set()  # unique branch codes     (set)
        self._transactions = []   # list -- ordered history
        self._next_customer_id = 1
        self._next_account_id = 1
        self._next_txn_id = 1

    # ---- registration -----------------------------------------------------

    def register_admin(self, username, password):
        self._users[username] = Admin(username, password)

    def register_customer(self, name, username, password, branch_id="BR1"):
        if username in self._users:
            raise ValueError(f"Username '{username}' is already taken")
        customer = Customer(self._next_customer_id, name, username, password, branch_id)
        self._users[username] = customer
        self._customers[customer.id] = customer
        self._branch_codes.add(branch_id)
        self._next_customer_id += 1
        return customer

    def get_customer(self, customer_id):
        customer = self._customers.get(customer_id)
        if customer is None:
            raise ValueError(f"No customer found with id {customer_id}")
        return customer

    def rename_customer(self, customer_id, new_name):
        customer = self.get_customer(customer_id)
        customer.name = new_name

    def close_account(self, account_id):
        account = self._get_account(account_id)
        if account.balance != 0:
            raise ValueError("Cannot close an account with a non-zero balance")
        owner = self.get_customer(account.owner_id)
        owner.accounts.remove(account)
        del self._accounts[account_id]

    def remove_customer(self, customer_id):
        customer = self.get_customer(customer_id)
        if customer.accounts:
            raise ValueError("Cannot remove a customer with open accounts")
        del self._customers[customer_id]
        del self._users[customer.username]

    def open_account(self, customer, account_type, opening_balance=0.0):
        account_id = f"ACC{self._next_account_id:04d}"
        if account_type == "savings":
            account = SavingsAccount(account_id, customer.id, opening_balance)
        elif account_type == "checking":
            account = CheckingAccount(account_id, customer.id, opening_balance)
        else:
            raise ValueError(f"Unknown account type: {account_type}")
        self._accounts[account_id] = account
        customer.add_account(account)
        self._next_account_id += 1
        return account

    # ---- auth ---------------------------------------------------------

    def authenticate(self, username, password):
        user = self._users.get(username)
        if user and user.check_password(password):
            return user
        return None

    # ---- money movement (routes through the account's own polymorphic
    #      deposit/withdraw -- Bank never re-implements the rules itself) --

    def deposit(self, account_id, amount, note=""):
        account = self._get_account(account_id)
        account.deposit(amount, note)
        self._record_txn(None, account_id, amount, TxnType.DEPOSIT)

    def withdraw(self, account_id, amount):
        account = self._get_account(account_id)
        account.withdraw(amount)
        self._record_txn(account_id, None, amount, TxnType.WITHDRAWAL)

    def transfer(self, from_id, to_id, amount):
        if from_id == to_id:
            raise ValueError("Cannot transfer to the same account")
        from_acc = self._get_account(from_id)
        to_acc = self._get_account(to_id)
        from_acc.withdraw(amount)     # raises first, before anything else changes
        to_acc.deposit(amount)
        self._record_txn(from_id, to_id, amount, TxnType.TRANSFER)

    def _get_account(self, account_id):
        account = self._accounts.get(account_id)
        if account is None:
            raise ValueError(f"No account found with id {account_id}")
        return account

    def _record_txn(self, from_id, to_id, amount, txn_type):
        txn = Transaction(self._next_txn_id, from_id, to_id, amount, txn_type)
        self._transactions.append(txn)
        self._next_txn_id += 1

    # ---- read-only reporting (safe for Admin) ------------------------

    def all_customers(self):
        return list(self._customers.values())

    def all_accounts(self):
        return list(self._accounts.values())

    def accounts_sorted_by_balance(self):
        # TreeSet-equivalent: a sorted view, computed on demand, never
        # mutates the underlying dict.
        return sorted(self._accounts.values(), key=lambda a: a.balance)

    def transactions_for_customer(self, customer):
        owned_ids = {a.account_id for a in customer.accounts}
        return [t for t in self._transactions
                if t._from_account in owned_ids or t._to_account in owned_ids]


# ---------------------------------------------------------------------------
# Runner: the only place printing and input() happen.
# ---------------------------------------------------------------------------

def print_message(message):
    """Single reusable print function -- every screen funnels through this."""
    print(message)


def read_amount(prompt):
    while True:
        raw = input(prompt)
        try:
            value = float(raw)
            if value <= 0:
                print_message("Amount must be a positive number.")
                continue
            return value
        except ValueError:
            print_message("That's not a valid number, try again.")


def read_non_negative_amount(prompt):
    while True:
        raw = input(prompt)
        try:
            value = float(raw)
            if value < 0:
                print_message("Amount cannot be negative.")
                continue
            return value
        except ValueError:
            print_message("That's not a valid number, try again.")


def read_int(prompt):
    while True:
        raw = input(prompt)
        try:
            return int(raw)
        except ValueError:
            print_message("Please enter a whole number.")


def read_account_type(prompt):
    while True:
        raw = input(prompt).strip().lower()
        if raw in ("savings", "checking"):
            return raw
        print_message("Please enter 'savings' or 'checking'.")


def seed_data(bank):
    bank.register_admin("admin", "admin123")

    c1 = bank.register_customer("Rohit", "rohit", "rohit123", "BR1")
    c2 = bank.register_customer("Mohit", "mohit", "mohit123", "BR1")
    c3 = bank.register_customer("Shobhit", "shobhit", "shobhit123", "BR2")

    bank.open_account(c1, "savings", 500.0)
    bank.open_account(c1, "checking", 100.0)
    bank.open_account(c2, "savings", 300.0)
    bank.open_account(c3, "checking", 50.0)


def welcome():
    print_message("=" * 40)
    print_message("   Welcome to ABC Digital Bank")
    print_message("=" * 40)


def login(bank):
    print_message("Please log in.")
    username = input("Username: ")
    password = input("Password: ")
    user = bank.authenticate(username, password)
    if user is None:
        print_message("Login failed: invalid username or password.")
        return None
    print_message(f"Login successful. Welcome, {username}.")
    return user


def admin_dashboard(bank, admin):
    while True:
        print_message("\n--- Admin Dashboard ---")
        print_message("1) View all customers")
        print_message("2) View all accounts (sorted by balance)")
        print_message("3) Create customer")
        print_message("4) Open account for customer")
        print_message("5) Update customer name")
        print_message("6) Close account")
        print_message("7) Remove customer")
        print_message("0) Logout")
        choice = input("Choose an option: ")

        match choice:
            case "1":
                for c in bank.all_customers():
                    print_message(f"  {c}")
            case "2":
                for a in bank.accounts_sorted_by_balance():
                    print_message(f"  {a}")
            case "3":
                name = input("Customer name: ")
                username = input("Username: ")
                password = input("Password: ")
                branch_id = input("Branch id (e.g. BR1): ") or "BR1"
                try:
                    customer = bank.register_customer(name, username, password, branch_id)
                    print_message(f"Customer created with id {customer.id}.")
                except ValueError as e:
                    print_message(f"Could not create customer: {e}")
            case "4":
                customer_id = read_int("Customer id: ")
                account_type = read_account_type("Account type (savings/checking): ")
                opening_balance = read_non_negative_amount("Opening balance: ")
                try:
                    customer = bank.get_customer(customer_id)
                    account = bank.open_account(customer, account_type, opening_balance)
                    print_message(f"Account {account.account_id} opened for {customer.name}.")
                except ValueError as e:
                    print_message(f"Could not open account: {e}")
            case "5":
                customer_id = read_int("Customer id: ")
                new_name = input("New name: ")
                try:
                    bank.rename_customer(customer_id, new_name)
                    print_message("Customer name updated.")
                except ValueError as e:
                    print_message(f"Could not update customer: {e}")
            case "6":
                acc_id = input("Account id to close: ")
                try:
                    bank.close_account(acc_id)
                    print_message("Account closed.")
                except ValueError as e:
                    print_message(f"Could not close account: {e}")
            case "7":
                customer_id = read_int("Customer id: ")
                try:
                    bank.remove_customer(customer_id)
                    print_message("Customer removed.")
                except ValueError as e:
                    print_message(f"Could not remove customer: {e}")
            case "0":
                print_message("Logging out of admin dashboard.")
                return
            case _:
                print_message("Invalid option.")
        # Note: there is intentionally no code path here that can call
        # deposit()/withdraw() on any account -- admin is read-only by
        # construction, not just because the menu doesn't offer it.


def customer_dashboard(bank, customer):
    while True:
        print_message(f"\n--- Customer Dashboard ({customer.name}) ---")
        print_message("1) View my accounts")
        print_message("2) Deposit")
        print_message("3) Withdraw")
        print_message("4) Transfer")
        print_message("5) Transaction history")
        print_message("0) Logout")
        choice = input("Choose an option: ")

        match choice:
            case "1":
                for a in customer.accounts:
                    print_message(f"  {a}")
            case "2":
                acc_id = input("Account id to deposit into: ")
                amount = read_amount("Amount to deposit: ")
                try:
                    bank.deposit(acc_id, amount)
                    print_message("Deposit successful.")
                except ValueError as e:
                    print_message(f"Deposit failed: {e}")
            case "3":
                acc_id = input("Account id to withdraw from: ")
                amount = read_amount("Amount to withdraw: ")
                try:
                    bank.withdraw(acc_id, amount)
                    print_message("Withdrawal successful.")
                except ValueError as e:
                    print_message(f"Withdrawal failed: {e}")
            case "4":
                from_id = input("From account id: ")
                to_id = input("To account id: ")
                amount = read_amount("Amount to transfer: ")
                try:
                    bank.transfer(from_id, to_id, amount)
                    print_message("Transfer successful.")
                except ValueError as e:
                    print_message(f"Transfer failed: {e}")
            case "5":
                for t in bank.transactions_for_customer(customer):
                    print_message(f"  {t}")
            case "0":
                print_message("Logging out.")
                return
            case _:
                print_message("Invalid option.")


def concluding_message():
    print_message("\nThank you for banking with Poppy Digital Bank. Goodbye.")


def main():
    bank = Bank("Poppy Digital Bank")
    seed_data(bank)

    welcome()
    user = login(bank)

    if user is not None:
        if user.role() == "admin":
            admin_dashboard(bank, user)
        else:
            customer_dashboard(bank, user)

    concluding_message()


if __name__ == "__main__":
    main()