from fastapi import APIRouter, HTTPException, Depends
from typing import Optional, Dict, Any
from decimal import Decimal
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.models.wallet_schemas import (
    WalletCreateResponse,
    WalletIntegrateRequest,
    WalletIntegrateResponse,
    BalanceResponse,
    SendFundsRequest,
    SendFundsResponse,
    TransactionReceiptRequest,
    TransactionReceiptResponse,
    WalletListResponse,
    WalletListItem
)
from app.services.wallet_service import WalletService
from app.services.balance_service import BalanceService
from app.services.transaction_service import TransactionService
from app.dependencies.auth import get_current_user_id, get_current_user

router = APIRouter(prefix="/api/v1/wallets", tags=["wallets"])

def get_wallet_service(user_id: str = Depends(get_current_user_id)) -> WalletService:
    return WalletService(user_id=user_id, use_mongodb=True, save_to_file=False)

def get_balance_service() -> BalanceService:
    return BalanceService(network="mainnet")

@router.get("", response_model=WalletListResponse)
def list_wallets(
    current_user: Dict[str, Any] = Depends(get_current_user),
    user_id: str = Depends(get_current_user_id)
):

    try:
        from app.adapters.wallet_mongodb_adapter import WalletMongoDBAdapter
        wallet_adapter = WalletMongoDBAdapter()
        wallets = wallet_adapter.get_all_wallets(user_id=user_id)

        from datetime import datetime
        wallet_items = []
        for wallet in wallets:
            created_at = wallet["created_at"]
            if isinstance(created_at, datetime):
                created_at_str = created_at.isoformat()
            else:
                created_at_str = str(created_at)

            wallet_items.append(WalletListItem(
                id=str(wallet["_id"]),
                address=wallet["address"],
                network=wallet.get("network", "BNB Chain (Binance Smart Chain)"),
                chain_id=wallet.get("chain_id", 56),
                created_at=created_at_str
            ))

        return WalletListResponse(wallets=wallet_items, count=len(wallet_items))
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))

@router.post("/create", response_model=WalletCreateResponse)
def create_wallet(
    service: WalletService = Depends(get_wallet_service),
    current_user: Dict[str, Any] = Depends(get_current_user)
):

    try:
        wallet_info = service.create_wallet()
        return WalletCreateResponse(**wallet_info)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))

@router.post("/integrate", response_model=WalletIntegrateResponse)
def integrate_wallet(
    request: WalletIntegrateRequest,
    service: WalletService = Depends(get_wallet_service),
    current_user: Dict[str, Any] = Depends(get_current_user)
):

    try:
        if request.private_key:
            result = service.integrate_wallet_from_private_key(request.private_key)
        elif request.seed_phrase:
            result = service.integrate_wallet_from_seed_phrase(request.seed_phrase)
        else:
            raise HTTPException(status_code=400, detail="Either private_key or seed_phrase must be provided")

        return WalletIntegrateResponse(**result)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))

@router.get("/{address}/balance", response_model=BalanceResponse)
def get_wallet_balance(
    address: str,
    use_discovery: bool = True,
    service: BalanceService = Depends(get_balance_service),
    current_user: Dict[str, Any] = Depends(get_current_user),
    user_id: str = Depends(get_current_user_id)
):

    try:
        from app.adapters.wallet_mongodb_adapter import WalletMongoDBAdapter
        wallet_adapter = WalletMongoDBAdapter()
        wallet = wallet_adapter.get_wallet_by_address(address, user_id)

        if not wallet:
            raise HTTPException(
                status_code=404,
                detail=f"Wallet {address} not found or does not belong to your account"
            )

        balance_info = service.get_balance(address, use_discovery=use_discovery)
        return BalanceResponse(**balance_info)
    except HTTPException:
        raise
    except ConnectionError as error:
        raise HTTPException(status_code=503, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))

@router.post("/send", response_model=SendFundsResponse)
def send_funds(
    request: SendFundsRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
    user_id: str = Depends(get_current_user_id)
):

    try:
        from app.adapters.wallet_mongodb_adapter import WalletMongoDBAdapter
        from eth_account import Account
        wallet_adapter = WalletMongoDBAdapter()

        account = Account.from_key(request.private_key)
        wallet_address = account.address

        wallet = wallet_adapter.get_wallet_by_address(wallet_address, user_id)
        if not wallet:
            raise HTTPException(
                status_code=403,
                detail="This wallet does not belong to your account"
            )

        transaction_service = TransactionService(private_key=request.private_key, network="mainnet")

        if request.token_address:
            transaction_hash = transaction_service.send_token(
                to_address=request.to_address,
                token_address=request.token_address,
                amount=request.amount
            )
        else:
            transaction_hash = transaction_service.send_bnb(
                to_address=request.to_address,
                amount=request.amount
            )

        return SendFundsResponse(
            transaction_hash=transaction_hash,
            from_address=transaction_service.wallet_address,
            to_address=request.to_address,
            amount=request.amount,
            status="pending"
        )
    except HTTPException:
        raise
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except ConnectionError as error:
        raise HTTPException(status_code=503, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))

@router.post("/transactions/{transaction_hash}/receipt", response_model=TransactionReceiptResponse)
def get_transaction_receipt(
    transaction_hash: str,
    request: TransactionReceiptRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
    user_id: str = Depends(get_current_user_id)
):

    try:
        from app.adapters.wallet_mongodb_adapter import WalletMongoDBAdapter
        from eth_account import Account
        wallet_adapter = WalletMongoDBAdapter()

        account = Account.from_key(request.private_key)
        wallet_address = account.address

        wallet = wallet_adapter.get_wallet_by_address(wallet_address, user_id)
        if not wallet:
            raise HTTPException(
                status_code=403,
                detail="This wallet does not belong to your account"
            )

        transaction_service = TransactionService(private_key=request.private_key, network="mainnet")
        receipt = transaction_service.wait_for_transaction(transaction_hash, timeout=request.timeout)

        return TransactionReceiptResponse(
            transaction_hash=transaction_hash,
            block_number=receipt['blockNumber'],
            gas_used=receipt['gasUsed'],
            status=receipt['status']
        )
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))
