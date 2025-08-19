# db.py
from pymongo import MongoClient
from pymongo.server_api import ServerApi
from dotenv import load_dotenv
import os
import logging

load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# MongoDB configuration
MONGO_URI = os.getenv("MONGO_URI")
MONGO_DB = os.getenv("MONGO_DB", "attendance_db")

if not MONGO_URI:
    raise ValueError("MONGO_URI environment variable is required")

try:
    # Create MongoDB client
    client = MongoClient(
        MONGO_URI,
        tls=True,
        server_api=ServerApi('1'),
        tlsAllowInvalidCertificates=True,
        tlsInsecure=True,
    )

    # Test the connection
    client.admin.command("ping")
    logger.info("✅ Successfully connected to MongoDB")

    # Get database and collection
    db = client[MONGO_DB]
    attendance_collection = db.attendance

    # Create index for better performance (optional but recommended)
    attendance_collection.create_index("date", unique=True)
    logger.info("✅ Database index created/verified")

except Exception as e:
    logger.error(f"❌ Failed to connect to MongoDB: {e}")
    raise


def get_database():
    """Get database instance"""
    return db


def get_attendance_collection():
    """Get attendance collection"""
    return attendance_collection
