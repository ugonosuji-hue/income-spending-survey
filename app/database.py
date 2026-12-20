"""MongoDB connection used by the app and the CSV export."""
import os
from urllib.parse import quote_plus

from pymongo import MongoClient

# MONGO_URI: your MongoDB Atlas connection string. It can keep the
#   <db_password> placeholder; the real password then comes from MONGO_PASSWORD,
#   so the password is never written into the code or the connection string.
# "mongomock://" uses an in-memory database (for tests only).
MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
MONGO_PASSWORD = os.environ.get("MONGO_PASSWORD")
DB_NAME = os.environ.get("MONGO_DB", "survey_db")
COLLECTION_NAME = "users"

_client = None


def connection_uri():
    """Connection string with the password filled in, if one is provided."""
    if MONGO_PASSWORD and "<db_password>" in MONGO_URI:
        return MONGO_URI.replace("<db_password>", quote_plus(MONGO_PASSWORD))
    return MONGO_URI


def get_collection():
    """Return the MongoDB collection that stores survey responses."""
    global _client
    if _client is None:
        uri = connection_uri()
        if uri.startswith("mongomock://"):
            import mongomock
            _client = mongomock.MongoClient()
        else:
            _client = MongoClient(uri, serverSelectionTimeoutMS=5000)
    return _client[DB_NAME][COLLECTION_NAME]
