import pymongo
from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv() 

MONGO_URI = os.getenv("MONGO_URI")
DATABASE_NAME = os.getenv("task_db")
COLLECTION_NAME = os.getenv("tasks")

client: MongoClient = None
db = None
tasks_collection = None

def get_database():
    """Initializes and returns the MongoDB tasks collection."""
    global client, db, tasks_collection
    
    if client is None:
        try:
            client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
            client.admin.command('ismaster') 
            db = client[DATABASE_NAME]
            tasks_collection = db[COLLECTION_NAME]
            print("Successfully connected to MongoDB.")
        except Exception as e:
            print(f"Error connecting to MongoDB. Check MONGO_URI and status: {e}")
            raise

    return tasks_collection

get_database()