from typing import Optional, Dict
from app.adapters.wallet_balance_checker import WalletBalanceChecker

class BalanceRetriever:
    def __init__(self, network: str = "mainnet", rpc_url: Optional[str] = None):
        self.balance_checker = WalletBalanceChecker(network=network, rpc_url=rpc_url)

    def get_all_balances(self, address: str, use_discovery: bool = True, bscscan_api_key: Optional[str] = None) -> Dict:
        if not self.balance_checker.is_connected():
            raise ConnectionError(f"Not connected to BSC {self.balance_checker.network}")

        return self.balance_checker.get_all_balances_with_discovery(
            address,
            use_discovery=use_discovery,
            bscscan_api_key=bscscan_api_key
        )

    def get_transaction_count(self, address: str) -> int:
        return self.balance_checker.get_transaction_count(address)
