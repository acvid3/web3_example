from pydantic import BaseModel, Field, field_validator
from typing import Optional
from decimal import Decimal

class SendFundsRequest(BaseModel):
    to_address: str = Field(..., description="Recipient address")
    amount: Decimal = Field(..., description="Amount to send")
    token_address: Optional[str] = Field(None, description="Token contract address (None for BNB)")
    private_key: str = Field(..., description="Wallet private key for signing transaction")

    @field_validator('to_address', 'token_address')
    @classmethod
    def validate_address_format(cls, value):
        if value and (not value.startswith('0x') or len(value) != 42):
            raise ValueError('Invalid address format')
        return value
