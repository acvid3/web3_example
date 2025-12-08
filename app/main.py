from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes.wallets import router as wallet_router

app = FastAPI(
    title="BNB Chain Wallet API",
    description="Simple API for wallet creation, balance checking, and fund transfers on BNB Chain",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(wallet_router)

@app.get("/")
def root():
    return {
        "message": "BNB Chain Wallet API",
        "version": "1.0.0",
        "endpoints": {
            "wallets": {
                "create_wallet": "POST /api/v1/wallets/create",
                "generate_seed_phrase": "GET /api/v1/wallets/generate-seed-phrase",
                "get_balance": "GET /api/v1/wallets/{address}/balance",
                "send_funds": "POST /api/v1/wallets/send",
                "get_transaction_status": "GET /api/v1/wallets/transactions/{transaction_hash}/status",
                "get_token_contracts": "GET /api/v1/wallets/tokens/contracts"
            }
        }
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}
