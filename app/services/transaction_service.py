from typing import Optional
from decimal import Decimal

from app.adapters.wallet_sender_adapter import WalletSender

class TransactionService:
    def __init__(self, private_key: str, network: str = "mainnet", rpc_url: Optional[str] = None):
        self.wallet_sender = WalletSender(private_key=private_key, network=network, rpc_url=rpc_url)
        self.wallet_address = self.wallet_sender.wallet_address

    def send_bnb(self, to_address: str, amount: Decimal, gas_price: Optional[int] = None) -> str:
        transaction_hash = self.wallet_sender.send_bnb(
            to_address=to_address,
            amount_bnb=amount,
            gas_price=gas_price
        )
        return transaction_hash

    def send_token(
        self,
        to_address: str,
        token_address: str,
        amount: Decimal,
        token_decimals: int = 18,
        gas_price: Optional[int] = None
    ) -> str:
        transaction_hash = self.wallet_sender.send_token(
            to_address=to_address,
            token_address=token_address,
            amount=amount,
            token_decimals=token_decimals,
            gas_price=gas_price
        )
        return transaction_hash

    def wait_for_transaction(self, transaction_hash: str, timeout: int = 300) -> dict:
        receipt = self.wallet_sender.wait_for_transaction(transaction_hash, timeout=timeout)
        return receipt
