from pydantic import BaseModel, Field
from decimal import Decimal

class SendFundsResponse(BaseModel):
    transaction_hash: str = Field(..., description="Transaction hash")
    from_address: str = Field(..., description="Sender address")
    to_address: str = Field(..., description="Recipient address")
    amount: Decimal = Field(..., description="Amount sent")
    status: str = Field(default="pending", description="Transaction status")
