from fastapi import APIRouter, HTTPException
from app.models.wallets import SendFundsRequest, SendFundsResponse
from app.services.transactions import TransactionService
from eth_account import Account

router = APIRouter()

@router.post("/send", response_model=SendFundsResponse, tags=["wallets"])
def send_funds(request: SendFundsRequest):
    try:
        transaction_service = TransactionService(private_key=request.private_key, network="mainnet")
        transaction_hash = _execute_transaction(request, transaction_service)
        
        return _build_send_response(request, transaction_hash, "pending")
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except ConnectionError as error:
        raise HTTPException(status_code=503, detail=str(error))
    except Exception as error:
        error_message = str(error)
        if "Could not transact with/call contract function" in error_message:
            raise HTTPException(
                status_code=400,
                detail=f"Transaction failed: {error_message}. Check if contract is deployed correctly and chain is synced."
            )
        raise HTTPException(status_code=500, detail=str(error))

def _execute_transaction(request: SendFundsRequest, transaction_service: TransactionService) -> str:
    if request.token_address:
        return transaction_service.send_token(
            to_address=request.to_address,
            token_address=request.token_address,
            amount=request.amount
        )
    return transaction_service.send_bnb(
        to_address=request.to_address,
        amount=request.amount
    )

def _build_send_response(request: SendFundsRequest, transaction_hash: str, status: str = "pending") -> SendFundsResponse:
    account = Account.from_key(request.private_key)
    return SendFundsResponse(
        transaction_hash=transaction_hash,
        from_address=account.address,
        to_address=request.to_address,
        amount=request.amount,
        status=status
    )
