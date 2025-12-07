from typing import Dict, List
from pathlib import Path
import importlib.util

class TokenService:
    def __init__(self):
        self._tokens = None
    
    def _load_popular_tokens(self) -> Dict:
        if self._tokens is None:
            project_root = Path(__file__).parent.parent.parent.parent
            wallet_balance_path = project_root / "unit_tests" / "wallet_balance.py"
            spec = importlib.util.spec_from_file_location("wallet_balance", wallet_balance_path)
            wallet_balance_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(wallet_balance_module)
            self._tokens = wallet_balance_module.WalletBalanceChecker.POPULAR_TOKENS
        return self._tokens
    
    def get_popular_tokens(self) -> List[Dict]:
        tokens = self._load_popular_tokens()
        result = []
        
        for symbol, token_info in tokens.items():
            if token_info.get("address") is not None:
                result.append({
                    "symbol": symbol,
                    "name": token_info.get("name", symbol),
                    "contract_address": token_info["address"],
                    "decimals": token_info.get("decimals", 18)
                })
        
        return result
