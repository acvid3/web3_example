from pydantic import BaseModel, Field
from decimal import Decimal

class BalanceResponse(BaseModel):
    address: str = Field(..., description="Wallet address")
    bnb_balance: Decimal = Field(..., description="BNB balance")
    bnb_balance_formatted: str = Field(..., description="Formatted BNB balance")
    token_balances: dict = Field(default_factory=dict, description="Token balances")
    transaction_count: int = Field(..., description="Transaction count (nonce)")
