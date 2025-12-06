# BNB Chain Wallet Manager

Full-featured application for working with wallets on BNB Chain (Binance Smart Chain). Create wallets, check balances, send and receive tokens with Binance integration.

## 📋 Table of Contents

- [Features](#features)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Step-by-Step Guide](#step-by-step-guide)
  - [Step 1: Create Wallet](#step-1-create-wallet)
  - [Step 2: Check Balance](#step-2-check-balance)
  - [Step 3: Receive Funds from Binance](#step-3-receive-funds-from-binance)
  - [Step 4: Send Funds Back to Binance](#step-4-send-funds-back-to-binance)
- [Project Structure](#project-structure)
- [Security](#security)

## 🚀 Features

✅ **User Authentication & Authorization**
- User registration and login (username/password)
- JWT token-based authentication
- Secure password hashing with bcrypt
- User-specific wallet management

✅ **Wallet Creation**
- Generate wallet with 12-word seed phrase
- Save private key, address, and seed phrase to MongoDB
- Multiple wallets per user
- Wallet ownership verification

✅ **Balance Checking**
- Check BNB balance (native currency)
- Automatic detection of all tokens on wallet
- Track balance changes
- Support for popular tokens: USDT, USDC, BUSD, ETH, BTCB, CAKE

✅ **Transaction Sending**
- Send BNB
- Send tokens (USDT, USDC, etc.)
- Automatic gas calculation
- Wait for transaction confirmation

✅ **Binance Integration**
- Get deposit address
- Send funds to Binance
- Step-by-step instructions

✅ **Data Storage**
- MongoDB for users and wallets
- Secure user data storage
- Wallet data linked to users

✅ **Logging**
- All operations are logged to `logs/`
- Detailed logs with timestamps
- Track transactions and errors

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
pymongo>=4.6.0
python-dotenv>=1.0.0
bcrypt>=4.0.0
python-jose[cryptography]>=3.3.0
passlib[bcrypt]>=1.7.4
python-multipart>=0.0.20
```

### Environment Variables

Create a `.env` file in the project root:

```env
# MongoDB Connection URI
MONGODB_URI=mongodb+srv://acvid3_db_user:CHANGED_PASSWORD@web3.3sag4at.mongodb.net/?appName=web3

# JWT Secret Key (change this in production!)
JWT_SECRET_KEY=your-super-secret-key-change-this-in-production

# Optional: BSCScan API key for token discovery
BSCSCAN_API_KEY=your_bscscan_api_key_here
```

## 🏃 Quick Start

1. **Install dependencies:** `pip install -r requirements.txt`
2. **Configure environment:** Create `.env` file with MongoDB URI (see [Installation](#-installation))
3. **Start server:** `uvicorn app.main:app --reload`
4. **Access Swagger UI:** Open http://localhost:8000/docs in your browser
5. **Register user:** Use `/api/v1/auth/register` endpoint
6. **Login:** Use `/api/v1/auth/login-json` to get JWT token
7. **Authorize:** Click "Authorize" button in Swagger UI and paste your token
8. **Create wallet:** Use `/api/v1/wallets/create` endpoint

For detailed instructions, see the [Step-by-Step Guide](#step-by-step-guide) section.

---

## 🔐 Authentication & Authorization

### User Registration

Register a new user account:

```http
POST /api/v1/auth/register
Content-Type: application/json

{
  "username": "user123",
  "password": "securepassword123",
  "email": "user@example.com"  // optional
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": "507f1f77bcf86cd799439011",
    "username": "user123",
    "email": "user@example.com",
    "created_at": "2025-12-06T10:00:00",
    "wallet_count": 0
  }
}
```

### User Login

Login to get JWT token:

```http
POST /api/v1/auth/login-json
Content-Type: application/json

{
  "username": "user123",
  "password": "securepassword123"
}
```

### Using JWT Token

All wallet endpoints require authentication. Include the token in the `Authorization` header:

```http
Authorization: Bearer <your_access_token>
```

In Swagger UI, click the "Authorize" button and paste your token.

### Security Features

- ✅ Passwords are hashed with bcrypt
- ✅ JWT tokens expire after 7 days
- ✅ Wallet operations verify user ownership
- ✅ Each user can only access their own wallets
- ✅ Multiple wallets per user supported

---

## 📖 Step-by-Step Guide

### Step 1: Create Wallet

#### 1.1 Create a wallet

Use the wallet creation functionality to generate a new wallet.

#### 1.2 Wallet Storage

Wallets are automatically saved to MongoDB and linked to your user account. By default, wallets are NOT saved to text files (this can be enabled optionally).
- **Private Key** — private key (DO NOT SHOW TO ANYONE!)
- **Address** — public wallet address
- **Seed Phrase** — 12 words for wallet recovery

Wallet information includes:
- **Private Key** — private key (DO NOT SHOW TO ANYONE!)
- **Address** — public wallet address
- **Seed Phrase** — 12 words for wallet recovery
- **Network** — BNB Chain (Binance Smart Chain)
- **Chain ID** — 56 (BSC Mainnet)

#### 1.3 Important Information

- **Address** — can be shown (used for receiving funds)
- **Private Key** — SECRET! Do not show to anyone
- **Seed Phrase** — SECRET! Store in a safe place

---

### Step 2: Check Balance

#### 2.1 Basic Balance Check

Use the balance checking functionality to check your wallet balance.

The system automatically:
- Connects to BNB Chain
- Checks BNB balance and all tokens
- Returns balance information via API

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

#### 3.5 Add Recipient Address to Binance

For convenience, you can add your wallet address to Binance address list:

1. In Binance, go to: **"Add New Address"**
2. Fill out the form:
   - **Coin:** USDT (or leave empty)
   - **Address:** Paste your address from `logs/wallet_info.txt`
   - **Select Network:** BSC BNB Smart Chain (BEP20)

3. **Important:** Check the box **"Set as a universal address, without specific coins"**

This will allow receiving all tokens on BSC, not just USDT.

4. **Address Origin:** If required, select "Others" (or leave empty)

5. **Wallet Label (Optional):** For example, "My BSC Wallet"

6. **Add to Whitelist:** Recommended to enable for security

7. Click **"Save"**

#### 3.6 Send Funds from Binance to Your Wallet

1. In Binance, go to: **"Send"** (gray button next to "Add Funds")
2. Select coin (e.g., USDT)
3. Select network: **BSC (BEP20)**
4. Paste your wallet address from `logs/wallet_info.txt`
5. Enter amount
6. Click **"Send"** and confirm

#### 3.7 Check Fund Receipt

After sending, wait 1-5 minutes and check balance:

Use the balance checking functionality.

You will see balance changes:

```
BNB Changes:
  Previous: 0.000000
  Current: 14.990000
  Difference: +14.990000
  ✓ Balance increased! Received 14.990000 USDT
```

You can also check the transaction on BSCScan using the link from `logs/balance_info.txt`.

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

Check balance:
Use the balance checking functionality.

If you don't have BNB, send some BNB from Binance:
1. **Send** → Select **BNB** → Network **BSC**
2. Send at least **0.01 BNB** to your address

#### 4.3 Send Transaction

Use the transaction sending functionality.

#### 4.4 Follow the Instructions

The system will ask:

1. **Enter Binance deposit address:**
   ```
   0x373d36a44e2f9f3cb0b564d2043f98b7997383c5
   ```
   (your copied address)

2. **What do you want to send?**
   ```
   1. USDT
   2. BNB
   ```
   Enter `1` for USDT or `2` for BNB

3. **Enter amount:**
   ```
   14.99
   ```
   Or enter `max` to send all funds

4. **Confirm transaction:**
   ```
   Send transaction? (yes/no): yes
   ```

#### 4.5 Waiting for Confirmation

The system automatically:
- Builds transaction
- Signs it with your private key
- Sends to network
- Waits for confirmation

Result:
```
✓ Transaction sent!
  Transaction hash: 0x241c16f25ae83bf68d9fa0b192bf6a16fbff2df614d83db6598ba26d71c776f7
  View on BSCScan: https://bscscan.com/tx/0x241c16f25ae83bf68d9fa0b192bf6a16fbff2df614d83db6598ba26d71c776f7

Waiting for confirmation...

✓ Transaction confirmed!
  Block: 70643795
  Gas used: 46803
```

#### 4.6 Check on Binance

After a few minutes, check your balance on Binance — funds should arrive in your account.

---

## 📁 Project Structure

```
web3_example/
├── app/                          # Application code
│   ├── __init__.py
│   ├── adapters/                 # Database adapters
│   │   ├── __init__.py
│   │   ├── mongodb_adapter.py
│   │   ├── user_mongodb_adapter.py
│   │   ├── wallet_mongodb_adapter.py
│   │   ├── wallet_balance_adapter.py
│   │   └── wallet_sender_adapter.py
│   ├── dependencies/             # FastAPI dependencies
│   │   ├── __init__.py
│   │   └── auth.py
│   ├── models/                   # Data models
│   │   ├── __init__.py
│   │   ├── user_schemas.py
│   │   └── wallet_schemas.py
│   ├── routes/                   # API routes
│   │   ├── __init__.py
│   │   ├── auth_routes.py
│   │   └── wallet_routes.py
│   ├── services/                 # Business logic
│   │   ├── __init__.py
│   │   ├── auth_service.py
│   │   ├── balance_service.py
│   │   ├── transaction_service.py
│   │   └── wallet_service.py
│   └── main.py                   # Application entry point
│
├── unit_tests/                   # Test files
│   ├── test_mongodb_connection.py
│   └── wallet_sender.py
│
├── logs/                        # Logs (created automatically)
│   ├── *.log                    # Application logs
│
├── utils/                       # Utilities
│   ├── __init__.py
│   └── logger.py                # Logging module
│
├── .env                         # Environment variables (create this)
├── requirements.txt             # Dependencies
└── README.md                    # This file (full documentation)
```

---

## 📊 Logging

All operations are automatically logged to the `logs/` folder:

- **`logs/check_balance.log`** — balance check logs
- **`logs/send_to_binance.log`** — transaction sending logs

Logs include:
- Timestamps of all operations
- Balance check results
- Transaction details (hash, block, gas)
- Errors and warnings

Logs are used for debugging and tracking all wallet operations.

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

4. **Files**
   - `logs/wallet_info.txt` — contains secret information
   - Add to `.gitignore`:
     ```
     logs/wallet_info.txt
     logs/balance_info.txt
     .env
     ```

5. **When Sending Funds**
   - ALWAYS double-check recipient address
   - Make sure correct network is selected (BSC/BEP20)
   - Check amount before confirming

---

## ❓ Frequently Asked Questions

### Q: Is BSCScan API key needed?

**A:** Not required. Without key, system checks only popular tokens. With key — detects ALL tokens on wallet. Get free key: https://bscscan.com/apis

### Q: How much does transaction fee cost?

**A:** On BSC fees are very low:
- Sending BNB: ~0.00021 BNB (~$0.12)
- Sending token: ~0.0003-0.0005 BNB (~$0.20-0.30)

### Q: Can it be used on other networks?

**A:** Code works on BNB Chain (BSC). For Ethereum, RPC endpoints and chain ID need to be changed.

### Q: What to do if I forgot seed phrase?

**A:** If you have private key, wallet can be recovered. If you have neither seed phrase nor private key — recovery is impossible.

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
