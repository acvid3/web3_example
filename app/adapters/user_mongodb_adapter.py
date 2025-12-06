from typing import Optional, Dict, Any
from datetime import datetime
from app.adapters.mongodb_adapter import MongoDBAdapter
from utils.logger import Logger

class UserMongoDBAdapter:
    def __init__(
        self,
        mongodb_adapter: Optional[MongoDBAdapter] = None,
        collection_name: str = "users",
        logs_directory: Optional[str] = None
    ):

        if mongodb_adapter is None:
            mongodb_adapter = MongoDBAdapter(logs_directory=logs_directory)

        self.mongodb_adapter = mongodb_adapter
        self.collection = mongodb_adapter.get_collection(collection_name)

        if logs_directory is None:
            from pathlib import Path
            project_root = Path(__file__).parent.parent.parent
            logs_directory = str(project_root / "logs")
        self.logger = Logger("user_mongodb", logs_directory)

        self._create_indexes()

    def _create_indexes(self) -> None:
        try:
            self.collection.create_index("username", unique=True)
            self.collection.create_index("email", unique=True, sparse=True)
            self.collection.create_index("created_at")
            self.logger.log("MongoDB user indexes created successfully")
        except Exception as e:
            self.logger.log(f"Error creating user indexes: {e}")

    def create_user(self, username: str, password_hash: str, email: Optional[str] = None) -> str:
        try:
            if self.user_exists(username):
                raise ValueError(f"Username '{username}' already exists")

            if email and self.email_exists(email):
                raise ValueError(f"Email '{email}' already exists")

            document = {
                "username": username,
                "password_hash": password_hash,
                "email": email,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }

            result = self.collection.insert_one(document)
            self.logger.log(f"User created in MongoDB: {username}")
            return str(result.inserted_id)

        except ValueError:
            raise
        except Exception as e:
            self.logger.log(f"Error creating user in MongoDB: {e}")
            raise

    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        try:
            user = self.collection.find_one({"username": username})
            if user:
                user["_id"] = str(user["_id"])
                return user
            return None
        except Exception as e:
            self.logger.log(f"Error retrieving user from MongoDB: {e}")
            raise

    def get_user_by_id(self, user_id: str) -> Optional[Dict[str, Any]]:
        try:
            from bson import ObjectId
            user = self.collection.find_one({"_id": ObjectId(user_id)})
            if user:
                user["_id"] = str(user["_id"])
                return user
            return None
        except Exception as e:
            self.logger.log(f"Error retrieving user by ID from MongoDB: {e}")
            raise

    def user_exists(self, username: str) -> bool:
        try:
            count = self.collection.count_documents({"username": username}, limit=1)
            return count > 0
        except Exception as e:
            self.logger.log(f"Error checking user existence in MongoDB: {e}")
            raise

    def email_exists(self, email: str) -> bool:
        try:
            count = self.collection.count_documents({"email": email}, limit=1)
            return count > 0
        except Exception as e:
            self.logger.log(f"Error checking email existence in MongoDB: {e}")
            raise

    def update_user(self, user_id: str, updates: Dict[str, Any]) -> bool:
        try:
            from bson import ObjectId
            updates["updated_at"] = datetime.utcnow()
            result = self.collection.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": updates}
            )
            return result.modified_count > 0
        except Exception as e:
            self.logger.log(f"Error updating user in MongoDB: {e}")
            raise

    def delete_user(self, user_id: str) -> bool:
        try:
            from bson import ObjectId
            result = self.collection.delete_one({"_id": ObjectId(user_id)})
            if result.deleted_count > 0:
                self.logger.log(f"User deleted from MongoDB: {user_id}")
                return True
            return False
        except Exception as e:
            self.logger.log(f"Error deleting user from MongoDB: {e}")
            raise
