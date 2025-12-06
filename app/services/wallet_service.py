from typing import Optional
from eth_account import Account
from mnemonic import Mnemonic
from pathlib import Path
from app.adapters.wallet_mongodb_adapter import WalletMongoDBAdapter

class WalletService:
    def __init__(
        self,
        user_id: Optional[str] = None,
        logs_directory: Optional[Path] = None,
        use_mongodb: bool = True,
        save_to_file: bool = False,
        mongodb_adapter: Optional[WalletMongoDBAdapter] = None
    ):

        if logs_directory is None:
            project_root = Path(__file__).parent.parent.parent
            logs_directory = project_root / "logs"
        self.logs_directory = logs_directory
        self.logs_directory.mkdir(parents=True, exist_ok=True)
        self.mnemonic_generator = Mnemonic("english")
        Account.enable_unaudited_hdwallet_features()

        self.user_id = user_id
        self.save_to_file = save_to_file

        self.use_mongodb = use_mongodb
        if use_mongodb:
            if mongodb_adapter is None:
                self.mongodb_adapter = WalletMongoDBAdapter(logs_directory=str(logs_directory))
            else:
                self.mongodb_adapter = mongodb_adapter
        else:
            self.mongodb_adapter = None

    def create_wallet(self) -> dict:
        if not self.user_id:
            raise ValueError("User ID is required to create a wallet")

        mnemonic_phrase = self.mnemonic_generator.generate(strength=128)
        account = Account.from_mnemonic(mnemonic_phrase)

        private_key_hex = account.key.hex()
        private_key = private_key_hex if private_key_hex.startswith("0x") else f"0x{private_key_hex}"
        address = account.address

        wallet_info = {
            "private_key": private_key,
            "address": address,
            "seed_phrase": mnemonic_phrase,
            "network": "BNB Chain (Binance Smart Chain)",
            "chain_id": 56
        }

        self._save_wallet_info(wallet_info)

        return wallet_info

    def integrate_wallet_from_private_key(self, private_key: str) -> dict:
        if not self.user_id:
            raise ValueError("User ID is required to integrate a wallet")

        if not private_key.startswith("0x"):
            private_key = f"0x{private_key}"

        account = Account.from_key(private_key)
        address = account.address

        wallet_info = {
            "private_key": private_key,
            "address": address,
            "network": "BNB Chain (Binance Smart Chain)",
            "chain_id": 56
        }

        self._save_wallet_info(wallet_info)

        return {
            "address": address,
            "network": "BNB Chain (Binance Smart Chain)",
            "integrated": True
        }

    def integrate_wallet_from_seed_phrase(self, seed_phrase: str) -> dict:
        if not self.user_id:
            raise ValueError("User ID is required to integrate a wallet")

        account = Account.from_mnemonic(seed_phrase)

        private_key_hex = account.key.hex()
        private_key = private_key_hex if private_key_hex.startswith("0x") else f"0x{private_key_hex}"
        address = account.address

        wallet_info = {
            "private_key": private_key,
            "address": address,
            "seed_phrase": seed_phrase,
            "network": "BNB Chain (Binance Smart Chain)",
            "chain_id": 56
        }

        self._save_wallet_info(wallet_info)

        return {
            "address": address,
            "network": "BNB Chain (Binance Smart Chain)",
            "integrated": True
        }

    def _save_wallet_info(self, wallet_info: dict) -> None:
        if self.use_mongodb and self.mongodb_adapter and self.user_id:
            try:
                self.mongodb_adapter.save_wallet(wallet_info, self.user_id)
            except Exception as e:
                from utils.logger import Logger
                logger = Logger("wallet_service", str(self.logs_directory))
                logger.log(f"Failed to save wallet to MongoDB: {e}")

        if self.save_to_file:
            wallet_file = self.logs_directory / f"wallet_info_{self.user_id or 'anonymous'}.txt"

            try:
                with open(wallet_file, 'a', encoding='utf-8') as file:
                    file.write("=== BNB Chain Wallet Information ===\n\n")
                    file.write(f"Network: {wallet_info['network']}\n")
                    file.write(f"Chain ID: {wallet_info.get('chain_id', 56)} (BSC Mainnet)\n")

                    if 'private_key' in wallet_info:
                        file.write(f"\nPrivate Key: {wallet_info['private_key']}\n")
                    file.write(f"Address: {wallet_info['address']}\n")

                    if 'seed_phrase' in wallet_info:
                        file.write(f"Seed Phrase (12 words): {wallet_info['seed_phrase']}\n")

                    file.write(f"\nNote: This wallet is compatible with BNB Chain (BSC) and Ethereum networks.\n")
                    file.write(f"\n{'='*50}\n\n")
            except Exception as e:
                from utils.logger import Logger
                logger = Logger("wallet_service", str(self.logs_directory))
                logger.log(f"Failed to save wallet to file: {e}")
