from fastapi import APIRouter
from app.models.wallets.token_contract_response import TokenContractListResponse, TokenContract
from app.services.tokens import TokenService

router = APIRouter()

@router.get("/tokens/contracts", response_model=TokenContractListResponse, tags=["wallets"])
def get_token_contracts():
    service = TokenService()
    tokens = service.get_popular_tokens()
    
    token_contracts = [
        TokenContract(
            symbol=token["symbol"],
            name=token["name"],
            contract_address=token["contract_address"],
            decimals=token["decimals"]
        )
        for token in tokens
    ]
    
    return TokenContractListResponse(tokens=token_contracts)
