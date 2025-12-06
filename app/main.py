from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

from app.routes.wallet_routes import router as wallet_router
from app.routes.auth_routes import router as auth_router

try:
    from dotenv import load_dotenv
    project_root = Path(__file__).parent.parent
    env_path = project_root / ".env"
    if env_path.exists():
        load_dotenv(env_path)
except ImportError:
    pass

app = FastAPI(
    title="BNB Chain Wallet Manager API",
    description="API for wallet creation, integration, balance checking, and fund transfers on BNB Chain",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(wallet_router)

@app.get("/")
def root():
    return {
        "message": "BNB Chain Wallet Manager API",
        "version": "1.0.0",
        "endpoints": {
            "auth": {
                "register": "POST /api/v1/auth/register",
                "login": "POST /api/v1/auth/login",
                "login_json": "POST /api/v1/auth/login-json",
                "me": "GET /api/v1/auth/me"
            },
            "wallets": {
                "create_wallet": "POST /api/v1/wallets/create",
                "integrate_wallet": "POST /api/v1/wallets/integrate",
                "list_wallets": "GET /api/v1/wallets",
                "get_balance": "GET /api/v1/wallets/{address}/balance",
                "send_funds": "POST /api/v1/wallets/send",
                "get_transaction_receipt": "POST /api/v1/wallets/transactions/{transaction_hash}/receipt"
            }
        }
    }

@app.on_event("startup")
async def startup_event():

    try:
        from app.adapters.mongodb_adapter import MongoDBAdapter
        adapter = MongoDBAdapter()
        adapter.close()
        print("✓ MongoDB connection successful")
    except Exception as e:
        print(f"⚠ MongoDB connection warning: {e}")
        print("  The app will continue, but MongoDB features may not work.")

@app.get("/health")
def health_check():
    status = {"status": "healthy"}

    try:
        from app.adapters.mongodb_adapter import MongoDBAdapter
        adapter = MongoDBAdapter()
        adapter.close()
        status["mongodb"] = "connected"
    except Exception as e:
        status["mongodb"] = f"error: {str(e)}"

    return status
