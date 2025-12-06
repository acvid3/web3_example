import os
from typing import Optional
from pathlib import Path
from pymongo import MongoClient
from pymongo.server_api import ServerApi
from pymongo.database import Database
from pymongo.collection import Collection
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from utils.logger import Logger

try:
    from dotenv import load_dotenv
    project_root = Path(__file__).parent.parent.parent
    env_path = project_root / ".env"
    if env_path.exists():
        load_dotenv(env_path)
except ImportError:
    pass

class MongoDBAdapter:
    def __init__(
        self,
        uri: Optional[str] = None,
        database_name: str = "web3_wallets",
        logs_directory: Optional[str] = None
    ):

        if uri is None:
            uri = os.getenv(
                "MONGODB_URI",
                "mongodb+srv://acvid3_db_user:CHANGED_PASSWORD@web3.3sag4at.mongodb.net/?appName=web3"
            )

        self.uri = uri
        self.database_name = database_name
        self.client: Optional[MongoClient] = None
        self.database: Optional[Database] = None

        if logs_directory is None:
            from pathlib import Path
            project_root = Path(__file__).parent.parent.parent
            logs_directory = str(project_root / "logs")
        self.logger = Logger("mongodb", logs_directory)

        self._connect()

    def _connect(self) -> None:
        try:
            self.client = MongoClient(self.uri, server_api=ServerApi('1'))
            self.client.admin.command('ping')
            self.database = self.client[self.database_name]
            self.logger.log("Successfully connected to MongoDB!")
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            self.logger.log(f"Failed to connect to MongoDB: {e}")
            raise ConnectionError(f"Could not connect to MongoDB: {e}")
        except Exception as e:
            self.logger.log(f"Unexpected error connecting to MongoDB: {e}")
            raise

    def get_collection(self, collection_name: str) -> Collection:
        if self.database is None:
            raise ConnectionError("Database not connected")
        return self.database[collection_name]

    def close(self) -> None:
        if self.client:
            self.client.close()
            self.logger.log("MongoDB connection closed")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def __del__(self):
        self.close()
