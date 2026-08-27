from bson import ObjectId
from bson.errors import InvalidId
from pymongo import ReturnDocument

from db import customers_collection, accounts_collection
from models import Customer, Account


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
        balance=doc["balance"],
        branch_id=doc["branch_id"],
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
            "balance": account.balance,
            "branch_id": account.branch_id,
        }
        result = accounts_collection.insert_one(doc)
        doc["_id"] = result.inserted_id
        return _to_account(doc)

    def update_balance(self, account_id, new_balance):
        try:
            oid = ObjectId(account_id)
        except InvalidId:
            return None
        doc = accounts_collection.find_one_and_update(
            {"_id": oid},
            {"$set": {"balance": new_balance}},
            return_document=ReturnDocument.AFTER,
        )
        return _to_account(doc) if doc else None

    def delete(self, account_id):
        try:
            oid = ObjectId(account_id)
        except InvalidId:
            return False
        result = accounts_collection.delete_one({"_id": oid})
        return result.deleted_count > 0
