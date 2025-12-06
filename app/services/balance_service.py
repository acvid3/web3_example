from typing import Optional, Dict
from decimal import Decimal

from app.adapters.wallet_balance_adapter import WalletBalanceChecker

class BalanceService:
    def __init__(self, network: str = "mainnet", rpc_url: Optional[str] = None):
        self.balance_checker = WalletBalanceChecker(network=network, rpc_url=rpc_url)

    def get_balance(self, address: str, use_discovery: bool = True, bscscan_api_key: Optional[str] = None) -> Dict:
        if not self.balance_checker.is_connected():
            raise ConnectionError(f"Not connected to BSC {self.balance_checker.network}")

        all_balances = self.balance_checker.get_all_balances_with_discovery(
            address,
            use_discovery=use_discovery,
            bscscan_api_key=bscscan_api_key
        )

        transaction_count = self.balance_checker.get_transaction_count(address)

        bnb_info = all_balances.get('BNB', {})

        token_balances = {}
        for symbol, balance_info in all_balances.items():
            if symbol != 'BNB':
                token_balances[symbol] = {
                    'amount': float(balance_info.get('formatted', 0)),
                    'formatted': balance_info.get('formatted_str', '0.000000'),
                    'name': balance_info.get('name', symbol),
                    'contract_address': balance_info.get('contractAddress')
                }

        return {
            'address': address,
            'bnb_balance': Decimal(str(bnb_info.get('bnb', 0))),
            'bnb_balance_formatted': bnb_info.get('formatted', '0.000000 BNB'),
            'token_balances': token_balances,
            'transaction_count': transaction_count
        }
