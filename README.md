# BNB Chain Wallet Manager

Full-featured application for working with wallets on BNB Chain (Binance Smart Chain). Create wallets, check balances, send and receive tokens with Binance integration.

## 📋 Table of Contents

- [Features](#features)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [API Endpoints](#api-endpoints)
- [Step-by-Step Guide](#step-by-step-guide)
  - [Step 1: Create Wallet](#step-1-create-wallet)
  - [Step 2: Check Balance](#step-2-check-balance)
  - [Step 3: Receive Funds from Binance](#step-3-receive-funds-from-binance)
  - [Step 4: Send Funds Back to Binance](#step-4-send-funds-back-to-binance)
- [Project Structure](#project-structure)
- [Security](#security)
- [Frequently Asked Questions](#frequently-asked-questions)

## 🚀 Features

✅ **Wallet Creation**
- Generate wallet with 12-word seed phrase
- Get private key, address, and seed phrase
- Simple API-based wallet generation

✅ **Balance Checking**
- Check BNB balance (native currency)
- Automatic detection of all tokens on wallet
- Support for popular tokens: USDT, USDC, BUSD, ETH, BTCB, CAKE
- Optional BSCScan API integration for full token discovery

✅ **Transaction Sending**
- Send BNB
- Send tokens (USDT, USDC, etc.)
- Automatic gas calculation
- Wait for transaction confirmation

✅ **Transaction Status**
- Check transaction status by hash
- Get confirmation details

✅ **Token Contracts**
- Get list of token contracts
- Discover available tokens

✅ **Binance Integration**
- Step-by-step instructions for receiving funds
- Instructions for sending funds back to Binance

## 📦 Installation

### Requirements

- Python 3.8+
- pip

### Install Dependencies

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate  # On Windows

# Install dependencies
pip install -r requirements.txt
```

### Dependencies

```
eth_account>=0.9.0
mnemonic>=0.20
web3>=6.0.0
requests>=2.31.0
fastapi>=0.104.0
uvicorn>=0.24.0
pydantic>=2.5.0
```

**Core dependencies:**
- `eth_account` - Ethereum account management and wallet creation
- `mnemonic` - BIP39 mnemonic phrase generation
- `web3` - Web3.py library for BNB Chain interaction
- `requests` - HTTP library for BSCScan API integration
- `fastapi` - Modern web framework for building APIs
- `uvicorn` - ASGI server for running FastAPI
- `pydantic` - Data validation using Python type annotations

### Environment Variables

Optional: Set environment variable for BSCScan API key:

```bash
# Option 1: Export in terminal
export BSCSCAN_API_KEY=your_bscscan_api_key_here

# Option 2: Set when running uvicorn
BSCSCAN_API_KEY=your_bscscan_api_key_here uvicorn app.main:app --reload
```

**Note:** BSCScan API key is optional. Without it, the system checks only popular tokens. With it, all tokens on the wallet are detected.

## 🏃 Quick Start

1. **Install dependencies:** `pip install -r requirements.txt`
2. **Start server:** `uvicorn app.main:app --reload`
3. **Access Swagger UI:** Open http://localhost:8000/docs in your browser
4. **Create wallet:** Use `POST /api/v1/wallets/create` endpoint
5. **Check balance:** Use `GET /api/v1/wallets/{address}/balance` endpoint
6. **Send funds:** Use `POST /api/v1/wallets/send` endpoint

For detailed instructions, see the [Step-by-Step Guide](#step-by-step-guide) section.

---

## 📡 API Endpoints

### Create Wallet
```http
POST /api/v1/wallets/create
```

Creates a new wallet and returns address, private key, and seed phrase.

### Get Wallet Balance
```http
GET /api/v1/wallets/{address}/balance?use_discovery=true
```

Returns BNB balance and token balances for the specified address.

### Send Funds
```http
POST /api/v1/wallets/send
Content-Type: application/json

{
  "from_address": "0x...",
  "to_address": "0x...",
  "private_key": "0x...",
  "amount": "1.0",
  "token_address": null  // null for BNB, or token contract address
}
```

Sends BNB or tokens from one address to another.

### Get Transaction Status
```http
GET /api/v1/wallets/transactions/{transaction_hash}/status
```

Returns the status and confirmation details of a transaction.

### Get Token Contracts
```http
GET /api/v1/wallets/tokens/contracts
```

Returns a list of available token contracts.

---

## 📖 Step-by-Step Guide

### Step 1: Create Wallet

#### 1.1 Create a wallet

Use the API endpoint to create a new wallet:

```http
POST /api/v1/wallets/create
```

This will generate a new wallet with a 12-word seed phrase and return the address, private key, and seed phrase.

#### 1.2 Wallet Information

When you create a wallet, the API returns:
- **Address** — public wallet address (can be shared)
- **Private Key** — private key (DO NOT SHOW TO ANYONE!)
- **Seed Phrase** — 12 words for wallet recovery (store securely)
- **Network** — BNB Chain (Binance Smart Chain)
- **Chain ID** — 56 (BSC Mainnet)

**Important:** Save the private key and seed phrase securely. The API does not store wallet information - you are responsible for keeping it safe.

#### 1.3 Important Information

- **Address** — can be shown (used for receiving funds)
- **Private Key** — SECRET! Do not show to anyone
- **Seed Phrase** — SECRET! Store in a safe place

---

### Step 2: Check Balance

#### 2.1 Basic Balance Check

Use the API endpoint to check your wallet balance:

```http
GET /api/v1/wallets/{address}/balance?use_discovery=true
```

The system automatically:
- Connects to BNB Chain
- Checks BNB balance and all tokens
- Returns balance information in JSON format

#### 2.2 Balance Response

The API returns balance information in JSON format:

```json
{
  "address": "0x5F61318Fee84f3768a24af8Ed0EF22D63B1EA178",
  "bnb_balance": "0.001199",
  "bnb_balance_formatted": "0.001199 BNB",
  "token_balances": {
    "USDT": "14.990000"
  },
  "transaction_count": 2
}
```

#### 2.3 Automatic Token Discovery

The system automatically detects **ALL tokens** on your wallet, not just popular ones!

**How it works:**

**Without API key (limited):**
- Checks only popular tokens: USDT, USDC, BUSD, ETH, BTCB, CAKE
- Works quickly
- May not detect new/unknown tokens

**With BSCScan API key (recommended):**
- Detects **ALL tokens** that have ever been on your wallet
- Works through BSCScan API
- Sees any tokens, even new or unknown ones

**Getting a free BSCScan API key:**
1. Register at https://bscscan.com/register
2. Go to API section: https://bscscan.com/apis
3. Create a new API key (free)
4. Copy your API key

**Using the API key:**
```bash
# Option 1: Environment variable
export BSCSCAN_API_KEY=your_api_key_here

# Option 2: In .env file
echo "BSCSCAN_API_KEY=your_api_key_here" >> .env
```

**Advantages:**
- ✅ Automatic detection - no need to manually add new tokens
- ✅ Sees all tokens - even if someone sends an unknown coin
- ✅ Change tracking - shows balance changes for all tokens
- ✅ Free - BSCScan API is free for basic use

---

### Step 3: Receive Funds from Binance

#### 3.1 Open Binance App

In the Binance app, go to the **Funding** section (or **Assets** / **Overview**).

#### 3.2 Click "Add Funds"

Click the yellow **"Add Funds"** button on the main Funding screen.

#### 3.3 Select Deposit Method

A menu for selecting deposit method will appear. Choose **"On-Chain Deposit"**.

**Important:** Choose "On-Chain Deposit", not other methods (P2P, Binance Pay, etc.).

#### 3.4 Select Coin and Network

1. Select the coin you want to receive (e.g., **USDT**)
2. **CRITICALLY IMPORTANT:** Select network **BSC (BEP20)** or **BNB Smart Chain**
3. Copy the deposit address that appears

#### 3.5 Send Funds from Binance to Your Wallet

1. In Binance, go to: **"Send"** (gray button next to "Add Funds")
2. Select coin (e.g., USDT)
3. Select network: **BSC (BEP20)**
4. Paste your wallet address (from the API response when you created the wallet)
5. Enter amount
6. Click **"Send"** and confirm

#### 3.6 Check Fund Receipt

After sending, wait 1-5 minutes and check balance using the API:

```http
GET /api/v1/wallets/{your_address}/balance
```

The response will show your BNB and token balances.

---

### Step 4: Send Funds Back to Binance

#### 4.1 Get Binance Deposit Address

1. In Binance app, go to: **Funding** → **"Add Funds"**
2. Select **"On-Chain Deposit"**
3. Select coin (e.g., **USDT**)
4. Select network: **BSC (BEP20)** or **BNB Smart Chain**
5. **COPY** the deposit address (it will be different from the sender address in the transaction!)

**Important:** Do not use the "Binance: Hot Wallet" address visible in transactions. This is a service address and funds sent to it may be lost!

#### 4.2 Ensure You Have BNB for Fees

To send tokens (USDT, USDC, etc.), you need BNB to pay gas fees (~0.001-0.002 BNB).

Check your balance using:
```http
GET /api/v1/wallets/{address}/balance
```

If you don't have BNB, send some BNB from Binance:
1. **Send** → Select **BNB** → Network **BSC**
2. Send at least **0.01 BNB** to your address

#### 4.3 Send Transaction

Use the API to send funds:

```http
POST /api/v1/wallets/send
Content-Type: application/json

{
  "from_address": "0x...",  // Your wallet address
  "to_address": "0x...",     // Binance deposit address
  "private_key": "0x...",    // Your wallet private key
  "amount": "14.99",         // Amount to send
  "token_address": null      // null for BNB, or token contract address for tokens
}
```

For sending tokens (e.g., USDT), you need to provide the token contract address in `token_address` field.

#### 4.4 Transaction Response

The API will return:
- Transaction hash
- Transaction status
- BSCScan link to view the transaction

The system automatically:
- Builds the transaction
- Signs it with your private key
- Sends to network
- Waits for confirmation

#### 4.5 Check on Binance

After a few minutes, check your balance on Binance — funds should arrive in your account.

---

## 📁 Project Structure

```
web3_example/
├── app/                          # Application code
│   ├── __init__.py
│   ├── adapters/                 # Adapters
│   │   ├── __init__.py
│   │   ├── wallet_balance_checker.py
│   │   ├── wallet_sender.py
│   │   ├── wallet_balance_adapter.py
│   │   └── wallet_sender_adapter.py
│   ├── models/                   # Data models
│   │   ├── __init__.py
│   │   └── wallets/              # Wallet-related models
│   │       ├── __init__.py
│   │       ├── balance_response.py
│   │       ├── send_funds_request.py
│   │       ├── send_funds_response.py
│   │       ├── token_contract_response.py
│   │       └── transaction_status_response.py
│   ├── routes/                   # API routes
│   │   ├── __init__.py
│   │   └── wallets/             # Wallet routes
│   │       ├── __init__.py
│   │       ├── create_wallet.py
│   │       ├── get_wallet_balance.py
│   │       ├── send_funds.py
│   │       ├── get_transaction_status.py
│   │       └── get_token_contracts.py
│   ├── services/                 # Business logic
│   │   ├── __init__.py
│   │   ├── balance/              # Balance services
│   │   │   ├── __init__.py
│   │   │   ├── balance_service.py
│   │   │   ├── balance_retriever.py
│   │   │   └── balance_formatter.py
│   │   ├── tokens/               # Token services
│   │   │   ├── __init__.py
│   │   │   └── token_service.py
│   │   └── transactions/         # Transaction services
│   │       ├── __init__.py
│   │       ├── transaction_service.py
│   │       ├── bnb_sender.py
│   │       ├── token_sender.py
│   │       ├── transaction_status_checker.py
│   │       └── transaction_waiter.py
│   ├── utils/                    # Utilities
│   │   ├── __init__.py
│   │   └── logger.py             # Logging module
│   └── main.py                   # Application entry point
│
├── .env                          # Environment variables (optional)
├── requirements.txt               # Dependencies
└── README.md                     # This file (full documentation)
```

---

## 🔒 Security

### ⚠️ CRITICALLY IMPORTANT:

1. **Private Key**
   - NEVER show to anyone
   - DO NOT store in public repositories
   - DO NOT send via email/messengers
   - If compromised — funds can be stolen

2. **Seed Phrase (12 words)**
   - This is secret information for wallet recovery
   - Store in a safe place (offline)
   - DO NOT photograph or send

3. **Address (public address)**
   - Can be safely shown
   - Used for receiving funds
   - Like a bank account number

4. **Environment Variables**
   - `.env` — may contain API keys
   - Add to `.gitignore`:
     ```
     .env
     ```

5. **When Sending Funds**
   - ALWAYS double-check recipient address
   - Make sure correct network is selected (BSC/BEP20)
   - Check amount before confirming

---

## ❓ Frequently Asked Questions

### Q: Is BSCScan API key needed?

**A:** Not required. Without key, system checks only popular tokens (USDT, USDC, BUSD, ETH, BTCB, CAKE). With key — detects ALL tokens on wallet. Get free key: https://bscscan.com/apis

### Q: How much does transaction fee cost?

**A:** On BSC fees are very low:
- Sending BNB: ~0.00021 BNB (~$0.12)
- Sending token: ~0.0003-0.0005 BNB (~$0.20-0.30)

### Q: Can it be used on other networks?

**A:** Code works on BNB Chain (BSC). For Ethereum, RPC endpoints and chain ID need to be changed.

### Q: What to do if I forgot seed phrase or private key?

**A:** If you have the private key, the wallet can be recovered. If you have neither the seed phrase nor the private key — recovery is impossible. Always store your private key and seed phrase securely.

### Q: Why is sender address in transaction not suitable for deposit?

**A:** "Binance: Hot Wallet" is a service address for sending, not for receiving deposits. Always use official deposit address from Binance app.

---

## 📝 License

This project is created for educational purposes.

---

## 🤝 Support

If you encounter problems:
1. Check that all dependencies are installed
2. Make sure internet connection works
3. Check that you're using correct network (BSC Mainnet)
4. Check BNB balance for paying fees

---

**Be careful and always verify addresses before sending funds!**
# web3_example
