from pydantic import BaseModel, Field
from typing import List

class TokenContract(BaseModel):
    symbol: str = Field(..., description="Token symbol")
    name: str = Field(..., description="Token name")
    contract_address: str = Field(..., description="Token contract address")
    decimals: int = Field(..., description="Token decimals")

class TokenContractListResponse(BaseModel):
    tokens: List[TokenContract] = Field(..., description="List of token contracts")
