from fastapi import APIRouter, HTTPException
from app.models.wallets.transaction_status_response import TransactionStatusResponse
from app.services.transactions.transaction_status_checker import TransactionStatusChecker

router = APIRouter()

@router.get("/transactions/{transaction_hash}/status", response_model=TransactionStatusResponse, tags=["wallets"])
def get_transaction_status(transaction_hash: str):
    try:
        checker = TransactionStatusChecker(network="mainnet")
        status_info = checker.get_transaction_status(transaction_hash)
        return TransactionStatusResponse(**status_info)
    except ConnectionError as error:
        raise HTTPException(status_code=503, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))
