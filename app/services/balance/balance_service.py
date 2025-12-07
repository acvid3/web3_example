from typing import Optional, Dict
from app.services.balance.balance_retriever import BalanceRetriever
from app.services.balance.balance_formatter import BalanceFormatter

class BalanceService:
    def __init__(self, network: str = "mainnet", rpc_url: Optional[str] = None):
        self.retriever = BalanceRetriever(network, rpc_url)
        self.formatter = BalanceFormatter()

    def get_balance(self, address: str, use_discovery: bool = True, bscscan_api_key: Optional[str] = None) -> Dict:
        all_balances = self.retriever.get_all_balances(address, use_discovery, bscscan_api_key)
        transaction_count = self.retriever.get_transaction_count(address)
        return self.formatter.format_balance_data(all_balances, transaction_count, address)
