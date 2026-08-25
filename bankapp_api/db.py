import os
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv(Path(__file__).resolve().parent.parent / "atlas-credentials.env")

_client = MongoClient(os.environ["MONGODB_URI"])
db = _client["bankapp"]
