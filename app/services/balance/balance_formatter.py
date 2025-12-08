from typing import Dict
from decimal import Decimal

class BalanceFormatter:
    @staticmethod
    def format_balance_data(all_balances: Dict, transaction_count: int, address: str) -> Dict:
        bnb_info = all_balances.get('BNB', {})
        token_balances = BalanceFormatter._format_token_balances(all_balances)

        return {
            'address': address,
            'bnb_balance': Decimal(str(bnb_info.get('bnb', 0))),
            'bnb_balance_formatted': bnb_info.get('formatted', '0.000000 BNB'),
            'token_balances': token_balances,
            'transaction_count': transaction_count
        }

    @staticmethod
    def _format_token_balances(all_balances: Dict) -> Dict:
        token_balances = {}
        for symbol, balance_info in all_balances.items():
            if symbol != 'BNB':
                amount = balance_info.get('amount')
                if amount is None:
                    amount = 0.0
                token_balances[symbol] = {
                    'amount': float(amount),
                    'formatted': balance_info.get('formatted_str', '0.000000'),
                    'name': balance_info.get('name', symbol),
                    'contract_address': balance_info.get('contractAddress')
                }
        return token_balances
