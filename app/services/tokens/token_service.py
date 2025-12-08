from typing import Dict, List
from app.adapters.wallet_balance_checker import WalletBalanceChecker

class TokenService:
    def __init__(self):
        self._tokens = None
    
    def _load_popular_tokens(self) -> Dict:
        if self._tokens is None:
            self._tokens = WalletBalanceChecker.POPULAR_TOKENS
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
