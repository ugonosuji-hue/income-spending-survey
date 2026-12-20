"""
Export all survey responses from MongoDB to a CSV file.

Reads every document, turns each into a User object, then loops through the
users and writes one CSV row per participant.

Usage:
    set MONGO_URI=<your MongoDB Atlas connection string>   (Windows)
    export MONGO_URI=<your MongoDB Atlas connection string> (Mac/Linux)
    python export_to_csv.py                  # writes ../data/survey_data.csv
    python export_to_csv.py my_file.csv      # custom output path
"""
import os
import sys

from database import get_collection
from user import User

DEFAULT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "..", "data", "survey_data.csv")


def load_users():
    """Read every response from MongoDB as User objects."""
    return [User.from_document(doc) for doc in get_collection().find()]


def main():
    path = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_PATH)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    users = load_users()
    User.save_to_csv(users, path)
    print(f"Exported {len(users)} responses to {path}")


if __name__ == "__main__":
    main()
