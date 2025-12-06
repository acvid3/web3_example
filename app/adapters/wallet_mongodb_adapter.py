from typing import Optional, List, Dict, Any
from datetime import datetime
from app.adapters.mongodb_adapter import MongoDBAdapter
from utils.logger import Logger

class WalletMongoDBAdapter:
    def __init__(
        self,
        mongodb_adapter: Optional[MongoDBAdapter] = None,
        collection_name: str = "wallets",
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
        self.logger = Logger("wallet_mongodb", logs_directory)

        self._create_indexes()

    def _create_indexes(self) -> None:
        try:
            self.collection.create_index("address")
            self.collection.create_index("user_id")
            self.collection.create_index([("user_id", 1), ("address", 1)], unique=True)
            self.collection.create_index("created_at")
            self.logger.log("MongoDB wallet indexes created successfully")
        except Exception as e:
            self.logger.log(f"Error creating wallet indexes: {e}")

    def save_wallet(self, wallet_info: Dict[str, Any], user_id: str) -> str:
        try:
            document = {
                "user_id": user_id,
                "address": wallet_info.get("address"),
                "private_key": wallet_info.get("private_key"),
                "seed_phrase": wallet_info.get("seed_phrase"),
                "network": wallet_info.get("network", "BNB Chain (Binance Smart Chain)"),
                "chain_id": wallet_info.get("chain_id", 56),
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }

            result = self.collection.update_one(
                {"user_id": user_id, "address": document["address"]},
                {"$set": document},
                upsert=True
            )

            if result.upserted_id:
                self.logger.log(f"Wallet saved to MongoDB for user {user_id}: {document['address']}")
                return str(result.upserted_id)
            else:
                self.logger.log(f"Wallet updated in MongoDB for user {user_id}: {document['address']}")
                existing = self.collection.find_one({"user_id": user_id, "address": document["address"]})
                return str(existing["_id"])

        except Exception as e:
            self.logger.log(f"Error saving wallet to MongoDB: {e}")
            raise

    def get_wallet_by_address(self, address: str, user_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        try:
            query = {"address": address}
            if user_id:
                query["user_id"] = user_id

            wallet = self.collection.find_one(query)
            if wallet:
                wallet["_id"] = str(wallet["_id"])
                return wallet
            return None
        except Exception as e:
            self.logger.log(f"Error retrieving wallet from MongoDB: {e}")
            raise

    def get_all_wallets(self, user_id: Optional[str] = None, limit: int = 100) -> List[Dict[str, Any]]:
        try:
            query = {}
            if user_id:
                query["user_id"] = user_id

            wallets = list(self.collection.find(query).sort("created_at", -1).limit(limit))
            for wallet in wallets:
                wallet["_id"] = str(wallet["_id"])
            return wallets
        except Exception as e:
            self.logger.log(f"Error retrieving wallets from MongoDB: {e}")
            raise

    def delete_wallet(self, address: str, user_id: str) -> bool:
        try:
            result = self.collection.delete_one({"address": address, "user_id": user_id})
            if result.deleted_count > 0:
                self.logger.log(f"Wallet deleted from MongoDB for user {user_id}: {address}")
                return True
            return False
        except Exception as e:
            self.logger.log(f"Error deleting wallet from MongoDB: {e}")
            raise

    def wallet_exists(self, address: str, user_id: Optional[str] = None) -> bool:
        try:
            query = {"address": address}
            if user_id:
                query["user_id"] = user_id

            count = self.collection.count_documents(query, limit=1)
            return count > 0
        except Exception as e:
            self.logger.log(f"Error checking wallet existence in MongoDB: {e}")
            raise
