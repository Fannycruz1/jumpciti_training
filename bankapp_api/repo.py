from bson import ObjectId
from bson.errors import InvalidId
from pymongo import ReturnDocument

from db import client, customers_collection, accounts_collection, transactions_collection
from models import Customer, Account, Transaction


def _to_customer(doc):
    return Customer(
        id=str(doc["_id"]),
        name=doc["name"],
        username=doc["username"],
        password=doc["password"],
        role=doc["role"],
    )


def _to_account(doc):
    return Account(
        id=str(doc["_id"]),
        username=doc["username"],
        accounttype=doc["accounttype"],
        balance_cents=doc["balance_cents"],
        branch_id=doc["branch_id"],
    )


def _to_transaction(doc):
    return Transaction(
        id=str(doc["_id"]),
        account_id=str(doc["account_id"]),
        username=doc["username"],
        kind=doc["kind"],
        amount_cents=doc["amount_cents"],
        balance_after_cents=doc["balance_after_cents"],
        counterparty_account_id=(
            str(doc["counterparty_account_id"])
            if doc.get("counterparty_account_id")
            else None
        ),
        created_at=doc["created_at"],
    )


class CustomerRepo:
    def get_all(self):
        return [_to_customer(doc) for doc in customers_collection.find()]

    def get_by_id(self, customer_id):
        try:
            oid = ObjectId(customer_id)
        except InvalidId:
            return None
        doc = customers_collection.find_one({"_id": oid})
        return _to_customer(doc) if doc else None

    def get_by_username(self, username):
        doc = customers_collection.find_one({"username": username})
        return _to_customer(doc) if doc else None

    def create(self, customer):
        doc = {
            "name": customer.name,
            "username": customer.username,
            "password": customer.password,
            "role": customer.role,
        }
        result = customers_collection.insert_one(doc)
        doc["_id"] = result.inserted_id
        return _to_customer(doc)

    def update(self, customer_id, customer):
        try:
            oid = ObjectId(customer_id)
        except InvalidId:
            return None
        update_fields = {
            "name": customer.name,
            "username": customer.username,
            "password": customer.password,
            "role": customer.role,
        }
        doc = customers_collection.find_one_and_update(
            {"_id": oid},
            {"$set": update_fields},
            return_document=ReturnDocument.AFTER,
        )
        return _to_customer(doc) if doc else None

    def delete(self, customer_id):
        try:
            oid = ObjectId(customer_id)
        except InvalidId:
            return False
        result = customers_collection.delete_one({"_id": oid})
        return result.deleted_count > 0


class AccountRepo:
    def get_all(self):
        return [_to_account(doc) for doc in accounts_collection.find()]

    def get_by_id(self, account_id):
        try:
            oid = ObjectId(account_id)
        except InvalidId:
            return None
        doc = accounts_collection.find_one({"_id": oid})
        return _to_account(doc) if doc else None

    def get_by_username(self, username):
        return [_to_account(doc) for doc in accounts_collection.find({"username": username})]

    def create(self, account):
        doc = {
            "username": account.username,
            "accounttype": account.accounttype,
            "balance_cents": account.balance_cents,
            "branch_id": account.branch_id,
        }
        result = accounts_collection.insert_one(doc)
        doc["_id"] = result.inserted_id
        return _to_account(doc)

    def delete(self, account_id):
        try:
            oid = ObjectId(account_id)
        except InvalidId:
            return False
        result = accounts_collection.delete_one({"_id": oid})
        return result.deleted_count > 0

    def apply_with_ledger(self, account_id, new_balance_cents, ledger_fields):
        """Update one account's balance and insert its ledger row atomically.

        Both writes commit together or neither does — the balance and the
        history that explains it can never diverge, even if the process is
        killed mid-call (Lambda's cold-kill included).
        """
        oid = ObjectId(account_id)

        def txn(session):
            account_doc = accounts_collection.find_one_and_update(
                {"_id": oid},
                {"$set": {"balance_cents": new_balance_cents}},
                return_document=ReturnDocument.AFTER,
                session=session,
            )
            ledger_doc = {"account_id": oid, "balance_after_cents": new_balance_cents, **ledger_fields}
            result = transactions_collection.insert_one(ledger_doc, session=session)
            ledger_doc["_id"] = result.inserted_id
            return account_doc, ledger_doc

        with client.start_session() as session:
            account_doc, ledger_doc = session.with_transaction(txn)

        return _to_account(account_doc), _to_transaction(ledger_doc)

    def apply_transfer_with_ledger(
        self, from_id, from_new_balance_cents, from_ledger_fields,
        to_id, to_new_balance_cents, to_ledger_fields,
    ):
        """Move money between two accounts and record both ledger rows in one
        atomic commit — see apply_with_ledger for why that matters here too;
        a transfer additionally must never debit one side without crediting
        the other.
        """
        from_oid, to_oid = ObjectId(from_id), ObjectId(to_id)

        def txn(session):
            from_doc = accounts_collection.find_one_and_update(
                {"_id": from_oid},
                {"$set": {"balance_cents": from_new_balance_cents}},
                return_document=ReturnDocument.AFTER,
                session=session,
            )
            to_doc = accounts_collection.find_one_and_update(
                {"_id": to_oid},
                {"$set": {"balance_cents": to_new_balance_cents}},
                return_document=ReturnDocument.AFTER,
                session=session,
            )
            out_ledger = {
                "account_id": from_oid,
                "balance_after_cents": from_new_balance_cents,
                **from_ledger_fields,
                "counterparty_account_id": to_oid,
            }
            in_ledger = {
                "account_id": to_oid,
                "balance_after_cents": to_new_balance_cents,
                **to_ledger_fields,
                "counterparty_account_id": from_oid,
            }
            out_result, in_result = (
                transactions_collection.insert_one(out_ledger, session=session),
                transactions_collection.insert_one(in_ledger, session=session),
            )
            out_ledger["_id"], in_ledger["_id"] = out_result.inserted_id, in_result.inserted_id
            return from_doc, to_doc, out_ledger, in_ledger

        with client.start_session() as session:
            from_doc, to_doc, out_ledger, in_ledger = session.with_transaction(txn)

        return (
            _to_account(from_doc),
            _to_account(to_doc),
            _to_transaction(out_ledger),
            _to_transaction(in_ledger),
        )


class TransactionRepo:
    def get_by_account(self, account_id, limit=20):
        try:
            oid = ObjectId(account_id)
        except InvalidId:
            return []
        cursor = (
            transactions_collection.find({"account_id": oid})
            .sort("created_at", -1)
            .limit(limit)
        )
        return [_to_transaction(doc) for doc in cursor]
