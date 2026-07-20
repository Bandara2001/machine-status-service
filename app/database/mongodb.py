from pymongo import MongoClient

from app.config import (
    MONGO_URI,
    MONGO_DATABASE
)


client = MongoClient(
    MONGO_URI
)


database = client[
    MONGO_DATABASE
]


Device = database["Device"]

Machine = database["Machine"]

Plant = database["Plant"]

User = database["User"]

Organization = database["Organization"]