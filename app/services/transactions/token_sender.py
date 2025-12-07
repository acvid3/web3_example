from typing import Optional
from decimal import Decimal
from app.adapters.wallet_sender_adapter import WalletSender

class TokenSender:
    def __init__(self, wallet_sender: WalletSender):
        self.wallet_sender = wallet_sender

    def send_token(
        self,
        to_address: str,
        token_address: str,
        amount: Decimal,
        token_decimals: int = 18,
        gas_price: Optional[int] = None
    ) -> str:
        return self.wallet_sender.send_token(
            to_address=to_address,
            token_address=token_address,
            amount=amount,
            token_decimals=token_decimals,
            gas_price=gas_price
        )
