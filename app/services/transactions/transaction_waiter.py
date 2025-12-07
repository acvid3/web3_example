from typing import Dict
from app.adapters.wallet_sender_adapter import WalletSender

class TransactionWaiter:
    def __init__(self, wallet_sender: WalletSender):
        self.wallet_sender = wallet_sender

    def wait_for_transaction(self, transaction_hash: str, timeout: int = 300) -> Dict:
        return self.wallet_sender.wait_for_transaction(transaction_hash, timeout=timeout)
