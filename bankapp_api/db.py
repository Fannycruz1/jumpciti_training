import os
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient

env_path = Path(__file__).resolve().parent.parent / "atlas-credentials.env"
load_dotenv(env_path)

uri = os.getenv("MONGODB_URI")

client = MongoClient(
    uri,
    serverSelectionTimeoutMS=5000,
    connectTimeoutMS=5000,
    maxPoolSize=10,
)
db = client["customerdata"]
customers_collection = db["customers"]
accounts_collection = db["accounts"]
transactions_collection = db["transactions"]

# Every read is "this account's history, newest first" — the compound index
# matches that access pattern directly instead of scanning per account.
transactions_collection.create_index([("account_id", 1), ("created_at", -1)])