from fastapi import APIRouter, HTTPException
from app.models.wallets import BalanceResponse
from app.services.balance import BalanceService

router = APIRouter()

@router.get("/{address}/balance", response_model=BalanceResponse, tags=["wallets"])
def get_wallet_balance(address: str, use_discovery: bool = True):
    try:
        service = BalanceService(network="mainnet")
        balance_info = service.get_balance(address, use_discovery=use_discovery)
        return BalanceResponse(**balance_info)
    except ConnectionError as error:
        raise HTTPException(status_code=503, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))
