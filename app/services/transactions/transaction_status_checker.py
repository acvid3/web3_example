from typing import Optional, Dict
from web3 import Web3
from app.adapters.wallet_balance_checker import WalletBalanceChecker

class TransactionStatusChecker:
    def __init__(self, network: str = "mainnet", rpc_url: Optional[str] = None):
        self.balance_checker = WalletBalanceChecker(network=network, rpc_url=rpc_url)
        self.w3 = self.balance_checker.w3
    
    def get_transaction_status(self, transaction_hash: str) -> Dict:
        if not self.balance_checker.is_connected():
            raise ConnectionError(f"Not connected to BSC {self.balance_checker.network}")
        
        try:
            transaction = self.w3.eth.get_transaction(transaction_hash)
            if transaction is None:
                return {
                    "transaction_hash": transaction_hash,
                    "status": "not_found",
                    "block_number": None,
                    "gas_used": None
                }
        except Exception:
            return {
                "transaction_hash": transaction_hash,
                "status": "not_found",
                "block_number": None,
                "gas_used": None
            }
        
        try:
            receipt = self.w3.eth.get_transaction_receipt(transaction_hash)
            if receipt is None:
                return {
                    "transaction_hash": transaction_hash,
                    "status": "pending",
                    "block_number": None,
                    "gas_used": None
                }
            
            receipt_status = receipt.get('status')
            if receipt_status == 1:
                status = "success"
            elif receipt_status == 0:
                status = "failed"
            else:
                status = "pending"
            
            return {
                "transaction_hash": transaction_hash,
                "status": status,
                "block_number": receipt.get('blockNumber'),
                "gas_used": receipt.get('gasUsed')
            }
        except Exception:
            return {
                "transaction_hash": transaction_hash,
                "status": "pending",
                "block_number": None,
                "gas_used": None
            }
