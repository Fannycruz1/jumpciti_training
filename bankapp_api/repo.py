from bson import ObjectId
from bson.errors import InvalidId
from pymongo import ReturnDocument

from db import customers_collection
from models import Customer


def _to_customer(doc):
    return Customer(
        id=str(doc["_id"]),
        name=doc["name"],
        username=doc["username"],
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

    def create(self, customer):
        doc = {
            "name": customer.name,
            "username": customer.username,
            "branch_id": customer.branch_id,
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
            "branch_id": customer.branch_id,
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
