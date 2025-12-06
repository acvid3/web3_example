import os
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.adapters.user_mongodb_adapter import UserMongoDBAdapter
from utils.logger import Logger
from pathlib import Path

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-this-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7

class AuthService:
    def __init__(
        self,
        user_adapter: Optional[UserMongoDBAdapter] = None,
        logs_directory: Optional[str] = None
    ):
        if user_adapter is None:
            user_adapter = UserMongoDBAdapter(logs_directory=logs_directory)

        self.user_adapter = user_adapter

        if logs_directory is None:
            project_root = Path(__file__).parent.parent.parent
            logs_directory = str(project_root / "logs")
        self.logger = Logger("auth_service", logs_directory)

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        return pwd_context.verify(plain_password, hashed_password)

    @staticmethod
    def get_password_hash(password: str) -> str:
        return pwd_context.hash(password)

    def register_user(self, username: str, password: str, email: Optional[str] = None) -> Dict[str, Any]:
        try:
            password_hash = self.get_password_hash(password)

            user_id = self.user_adapter.create_user(username, password_hash, email)

            user = self.user_adapter.get_user_by_id(user_id)

            self.logger.log(f"User registered: {username}")

            return {
                "id": user_id,
                "username": user["username"],
                "email": user.get("email"),
                "created_at": user["created_at"],
                "wallet_count": 0
            }
        except ValueError as e:
            self.logger.log(f"Registration failed: {e}")
            raise
        except Exception as e:
            self.logger.log(f"Error during registration: {e}")
            raise

    def authenticate_user(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        try:
            user = self.user_adapter.get_user_by_username(username)
            if not user:
                self.logger.log(f"Authentication failed: user '{username}' not found")
                return None

            if not self.verify_password(password, user["password_hash"]):
                self.logger.log(f"Authentication failed: invalid password for user '{username}'")
                return None

            self.logger.log(f"User authenticated: {username}")

            from app.adapters.wallet_mongodb_adapter import WalletMongoDBAdapter
            wallet_adapter = WalletMongoDBAdapter(mongodb_adapter=self.user_adapter.mongodb_adapter)
            wallet_count = wallet_adapter.collection.count_documents({"user_id": user["_id"]})

            return {
                "id": user["_id"],
                "username": user["username"],
                "email": user.get("email"),
                "created_at": user["created_at"],
                "wallet_count": wallet_count
            }
        except Exception as e:
            self.logger.log(f"Error during authentication: {e}")
            return None

    def create_access_token(self, user_id: str, username: str) -> str:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        to_encode = {
            "sub": user_id,
            "username": username,
            "exp": expire
        }
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt

    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            user_id: str = payload.get("sub")
            username: str = payload.get("username")

            if user_id is None or username is None:
                return None

            return {
                "user_id": user_id,
                "username": username
            }
        except JWTError as e:
            self.logger.log(f"Token verification failed: {e}")
            return None

    def get_current_user(self, token: str) -> Optional[Dict[str, Any]]:
        token_data = self.verify_token(token)
        if token_data is None:
            return None

        user = self.user_adapter.get_user_by_id(token_data["user_id"])
        if user:
            from app.adapters.wallet_mongodb_adapter import WalletMongoDBAdapter
            wallet_adapter = WalletMongoDBAdapter(mongodb_adapter=self.user_adapter.mongodb_adapter)
            wallet_count = wallet_adapter.collection.count_documents({"user_id": user["_id"]})

            return {
                "id": user["_id"],
                "username": user["username"],
                "email": user.get("email"),
                "created_at": user["created_at"],
                "wallet_count": wallet_count
            }
        return None
