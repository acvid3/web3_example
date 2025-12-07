from pydantic import BaseModel, Field
from typing import Optional

class TransactionStatusResponse(BaseModel):
    transaction_hash: str = Field(..., description="Transaction hash")
    status: str = Field(..., description="Transaction status: pending, success, or failed")
    block_number: Optional[int] = Field(None, description="Block number where transaction was mined")
    gas_used: Optional[int] = Field(None, description="Gas used by transaction")
