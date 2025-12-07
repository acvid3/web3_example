from fastapi import APIRouter
from app.routes.wallets.create_wallet import router as create_wallet_router
from app.routes.wallets.get_wallet_balance import router as get_wallet_balance_router
from app.routes.wallets.send_funds import router as send_funds_router
from app.routes.wallets.get_transaction_status import router as get_transaction_status_router
from app.routes.wallets.get_token_contracts import router as get_token_contracts_router

router = APIRouter(prefix="/api/v1/wallets")

router.include_router(create_wallet_router)
router.include_router(get_wallet_balance_router)
router.include_router(send_funds_router)
router.include_router(get_transaction_status_router)
router.include_router(get_token_contracts_router)
