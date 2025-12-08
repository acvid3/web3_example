from fastapi import APIRouter, HTTPException, status, Body
from pydantic import BaseModel, Field, field_validator
from typing import Optional
from eth_account import Account
from mnemonic import Mnemonic

router = APIRouter()

class CreateWalletRequest(BaseModel):
    seed_phrase: Optional[str] = Field(
        None, 
        description="Optional 12-word mnemonic seed phrase. If not provided, a new one will be generated."
    )

    @field_validator('seed_phrase')
    @classmethod
    def validate_seed_phrase(cls, value):
        if value is not None:
            value = value.strip()
            if not value:
                raise ValueError('Seed phrase cannot be empty')
            
            # Validate mnemonic
            mnemo = Mnemonic("english")
            if not mnemo.check(value):
                raise ValueError('Invalid seed phrase. Must be a valid BIP39 mnemonic phrase.')
            
            # Check word count (should be 12 words for 128 bits)
            words = value.split()
            if len(words) != 12:
                raise ValueError(f'Seed phrase must contain exactly 12 words, got {len(words)}')
        
        return value

    class Config:
        json_schema_extra = {
            "example": {
                "seed_phrase": None
            }
        }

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

class SeedPhraseResponse(BaseModel):
    seed_phrase: str = Field(..., description="12-word mnemonic seed phrase")
    
    class Config:
        json_schema_extra = {
            "example": {
                "seed_phrase": "example example example example example example example example example example example example"
            }
        }

@router.post("/create", response_model=WalletCreateResponse, tags=["wallets"])
def create_wallet(request: Optional[CreateWalletRequest] = Body(default=None)):
    """
    Create a new wallet. Optionally provide a seed phrase to restore an existing wallet.
    If seed_phrase is not provided, a new one will be generated.
    
    You can call this endpoint:
    - Without body: generates new wallet with random seed phrase
    - With body {"seed_phrase": null}: generates new wallet with random seed phrase
    - With body {"seed_phrase": "word1 word2 ... word12"}: creates wallet from provided seed phrase
    """
    try:
        Account.enable_unaudited_hdwallet_features()
        
        mnemo = Mnemonic("english")
        
        # Use provided seed phrase or generate a new one
        if request and request.seed_phrase:
            seed_phrase = request.seed_phrase.strip()
        else:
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
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Wallet creation failed: {str(e)}"
        )

@router.get("/generate-seed-phrase", response_model=SeedPhraseResponse, tags=["wallets"])
def generate_seed_phrase():
    """
    Generate a random 12-word mnemonic seed phrase.
    This can be used as a suggested seed phrase when creating a wallet.
    """
    try:
        mnemo = Mnemonic("english")
        seed_phrase = mnemo.generate(strength=128)
        
        return SeedPhraseResponse(seed_phrase=seed_phrase)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Seed phrase generation failed: {str(e)}"
        )
