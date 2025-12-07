from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
from eth_account import Account
from mnemonic import Mnemonic

router = APIRouter()

class WalletCreateResponse(BaseModel):
    address: str = Field(..., description="Wallet address")
    private_key: str = Field(..., description="Wallet private key")
    seed_phrase: str = Field(..., description="12-word mnemonic seed phrase")
    network: str = Field(default="BNB Chain (Binance Smart Chain)", description="Blockchain network")
    chain_id: int = Field(default=56, description="Chain ID")

    class Config:
        json_schema_extra = {
            "example": {
                "address": "0x0000000000000000000000000000000000000000",
                "private_key": "0x0000000000000000000000000000000000000000000000000000000000000000",
                "seed_phrase": "example example example example example example example example example example example example",
                "network": "BNB Chain (Binance Smart Chain)",
                "chain_id": 56
            }
        }

@router.post("/create", response_model=WalletCreateResponse, tags=["wallets"])
def create_wallet():
    try:
        Account.enable_unaudited_hdwallet_features()
        
        mnemo = Mnemonic("english")
        seed_phrase = mnemo.generate(strength=128)
        
        account = Account.from_mnemonic(seed_phrase)
        private_key = account.key.hex()
        
        return WalletCreateResponse(
            address=account.address,
            private_key=private_key,
            seed_phrase=seed_phrase,
            network="BNB Chain (Binance Smart Chain)",
            chain_id=56
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Wallet creation failed: {str(e)}"
        )
