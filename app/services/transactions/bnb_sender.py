from typing import Optional
from decimal import Decimal
from app.adapters.wallet_sender_adapter import WalletSender

class BNBSender:
    def __init__(self, wallet_sender: WalletSender):
        self.wallet_sender = wallet_sender

    def send_bnb(self, to_address: str, amount: Decimal, gas_price: Optional[int] = None) -> str:
        return self.wallet_sender.send_bnb(
            to_address=to_address,
            amount_bnb=amount,
            gas_price=gas_price
        )
