from typing import Optional
from decimal import Decimal
from app.adapters.wallet_sender_adapter import WalletSender
from app.services.transactions.bnb_sender import BNBSender
from app.services.transactions.token_sender import TokenSender
from app.services.transactions.transaction_waiter import TransactionWaiter

class TransactionService:
    def __init__(self, private_key: str, network: str = "mainnet", rpc_url: Optional[str] = None):
        self.wallet_sender = WalletSender(private_key=private_key, network=network, rpc_url=rpc_url)
        self.wallet_address = self.wallet_sender.wallet_address
        self.bnb_sender = BNBSender(self.wallet_sender)
        self.token_sender = TokenSender(self.wallet_sender)
        self.transaction_waiter = TransactionWaiter(self.wallet_sender)

    def send_bnb(self, to_address: str, amount: Decimal, gas_price: Optional[int] = None) -> str:
        return self.bnb_sender.send_bnb(to_address, amount, gas_price)

    def send_token(
        self,
        to_address: str,
        token_address: str,
        amount: Decimal,
        token_decimals: int = 18,
        gas_price: Optional[int] = None
    ) -> str:
        return self.token_sender.send_token(to_address, token_address, amount, token_decimals, gas_price)

    def wait_for_transaction(self, transaction_hash: str, timeout: int = 300) -> dict:
        return self.transaction_waiter.wait_for_transaction(transaction_hash, timeout)
