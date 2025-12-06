from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Optional
from decimal import Decimal

class WalletCreateResponse(BaseModel):
    private_key: str = Field(..., description="Wallet private key")
    address: str = Field(..., description="Wallet public address")
    seed_phrase: str = Field(..., description="12-word mnemonic seed phrase")
    network: str = Field(default="BNB Chain (Binance Smart Chain)", description="Blockchain network")
    chain_id: int = Field(default=56, description="Chain ID")

    class Config:
        json_schema_extra = {
            "example": {
                "private_key": "0x123...",
                "address": "0x456...",
                "seed_phrase": "word1 word2 ... word12",
                "network": "BNB Chain (Binance Smart Chain)",
                "chain_id": 56
            }
        }

class WalletIntegrateRequest(BaseModel):
    private_key: Optional[str] = Field(None, description="Wallet private key")
    seed_phrase: Optional[str] = Field(None, description="12-word mnemonic seed phrase")

    @model_validator(mode='after')
    def validate_at_least_one(self):
        if not self.private_key and not self.seed_phrase:
            raise ValueError('Either private_key or seed_phrase must be provided')
        return self

class WalletIntegrateResponse(BaseModel):
    address: str = Field(..., description="Wallet public address")
    network: str = Field(default="BNB Chain (Binance Smart Chain)", description="Blockchain network")
    integrated: bool = Field(default=True, description="Integration status")

class BalanceResponse(BaseModel):
    address: str = Field(..., description="Wallet address")
    bnb_balance: Decimal = Field(..., description="BNB balance")
    bnb_balance_formatted: str = Field(..., description="Formatted BNB balance")
    token_balances: dict = Field(default_factory=dict, description="Token balances")
    transaction_count: int = Field(..., description="Transaction count (nonce)")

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

class SendFundsResponse(BaseModel):
    transaction_hash: str = Field(..., description="Transaction hash")
    from_address: str = Field(..., description="Sender address")
    to_address: str = Field(..., description="Recipient address")
    amount: Decimal = Field(..., description="Amount sent")
    status: str = Field(default="pending", description="Transaction status")

class TransactionReceiptRequest(BaseModel):
    private_key: str = Field(..., description="Wallet private key")
    timeout: int = Field(default=300, description="Timeout in seconds")

class TransactionReceiptResponse(BaseModel):
    transaction_hash: str = Field(..., description="Transaction hash")
    block_number: int = Field(..., description="Block number")
    gas_used: int = Field(..., description="Gas used")
    status: int = Field(..., description="Transaction status (1 = success, 0 = failure)")

class WalletListItem(BaseModel):
    id: str = Field(..., description="Wallet ID")
    address: str = Field(..., description="Wallet address")
    network: str = Field(..., description="Blockchain network")
    chain_id: int = Field(..., description="Chain ID")
    created_at: str = Field(..., description="Creation date")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "507f1f77bcf86cd799439011",
                "address": "0x5F61318Fee84f3768a24af8Ed0EF22D63B1EA178",
                "network": "BNB Chain (Binance Smart Chain)",
                "chain_id": 56,
                "created_at": "2025-12-06T10:00:00"
            }
        }

class WalletListResponse(BaseModel):
    wallets: list[WalletListItem] = Field(..., description="List of wallets")
    count: int = Field(..., description="Total number of wallets")
