import os
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient

env_path = Path(__file__).resolve().parent.parent / "atlas-credentials.env"
load_dotenv(env_path)

uri = os.getenv("MONGODB_URI")

client = MongoClient(uri, serverSelectionTimeoutMS=5000)
db = client["customerdata"]
customers_collection = db["customers"]

if __name__ == "__main__":
    print("Connected databases:", client.list_database_names())
