from typing import Optional, Dict
from web3 import Web3
import os


class WalletBalanceChecker:
    POPULAR_TOKENS = {
        "USDT": {
            "name": "Tether USD",
            "address": "0x55d398326f99059fF775485246999027B3197955",
            "decimals": 18
        },
        "USDC": {
            "name": "USD Coin",
            "address": "0x8AC76a51cc950d9822D68b83fE1Ad97B32Cd580d",
            "decimals": 18
        },
        "BUSD": {
            "name": "Binance USD",
            "address": "0xe9e7CEA3DedcA5984780Bafc599bD69ADd087D56",
            "decimals": 18
        },
        "ETH": {
            "name": "Ethereum",
            "address": "0x2170Ed0880ac9A755fd29B2688956BD959F933F8",
            "decimals": 18
        },
        "BTCB": {
            "name": "Bitcoin BEP20",
            "address": "0x7130d2A12B9BCbFAe4f2634d864A1Ee1Ce3Ead9c",
            "decimals": 18
        },
        "CAKE": {
            "name": "PancakeSwap Token",
            "address": "0x0E09FaBB73Bd3Ade0a17ECC321fD13a19e81cE82",
            "decimals": 18
        }
    }

    ERC20_ABI = [
        {
            "constant": True,
            "inputs": [{"name": "_owner", "type": "address"}],
            "name": "balanceOf",
            "outputs": [{"name": "balance", "type": "uint256"}],
            "type": "function"
        },
        {
            "constant": True,
            "inputs": [],
            "name": "decimals",
            "outputs": [{"name": "", "type": "uint8"}],
            "type": "function"
        },
        {
            "constant": True,
            "inputs": [],
            "name": "symbol",
            "outputs": [{"name": "", "type": "string"}],
            "type": "function"
        },
        {
            "constant": True,
            "inputs": [],
            "name": "name",
            "outputs": [{"name": "", "type": "string"}],
            "type": "function"
        }
    ]

    def __init__(self, network: str = "mainnet", rpc_url: Optional[str] = None):
        self.network = network

        if rpc_url:
            self.rpc_url = rpc_url
        elif network == "mainnet":
            self.rpc_url = "https://bsc-dataseed.binance.org/"
        elif network == "testnet":
            self.rpc_url = "https://data-seed-prebsc-1-s1.binance.org:8545/"
        else:
            self.rpc_url = rpc_url or "https://bsc-dataseed.binance.org/"

        self.w3 = Web3(Web3.HTTPProvider(self.rpc_url))

    def is_connected(self) -> bool:
        try:
            return self.w3.is_connected()
        except Exception:
            return False

    def get_bnb_balance(self, address: str) -> Dict:
        try:
            balance_wei = self.w3.eth.get_balance(address)
            balance_bnb = self.w3.from_wei(balance_wei, 'ether')
            return {
                'bnb': float(balance_bnb),
                'formatted': f"{balance_bnb:.6f} BNB",
                'formatted_str': f"{balance_bnb:.6f}"
            }
        except Exception:
            return {
                'bnb': 0.0,
                'formatted': "0.000000 BNB",
                'formatted_str': "0.000000"
            }

    def get_token_balance(self, address: str, token_address: str, token_decimals: int = 18, token_symbol: str = None, token_name: str = None) -> Optional[Dict]:
        try:
            token_contract = self.w3.eth.contract(address=Web3.to_checksum_address(token_address), abi=self.ERC20_ABI)
            balance_wei = token_contract.functions.balanceOf(Web3.to_checksum_address(address)).call()

            if balance_wei == 0:
                return None

            balance = balance_wei / (10 ** token_decimals)

            if not token_symbol:
                try:
                    token_symbol = token_contract.functions.symbol().call()
                except Exception:
                    token_symbol = "UNKNOWN"

            if not token_name:
                try:
                    token_name = token_contract.functions.name().call()
                except Exception:
                    token_name = token_symbol or "Unknown Token"

            return {
                'amount': float(balance),
                'formatted': f"{balance:.6f} {token_symbol}",
                'formatted_str': f"{balance:.6f}",
                'name': token_name,
                'symbol': token_symbol,
                'contractAddress': token_address
            }
        except Exception:
            return None

    def get_popular_tokens_balances(self, address: str) -> Dict:
        balances = {}
        for symbol, token_info in self.POPULAR_TOKENS.items():
            token_balance = self.get_token_balance(
                address,
                token_info['address'],
                token_info['decimals'],
                symbol,
                token_info['name']
            )
            if token_balance:
                balances[symbol] = token_balance
        return balances

    def get_bscscan_tokens(self, address: str, api_key: Optional[str] = None) -> Dict:
        if not api_key:
            api_key = os.getenv('BSCSCAN_API_KEY')

        if not api_key:
            return {}

        try:
            import requests

            url = "https://api.bscscan.com/api"
            params = {
                "module": "account",
                "action": "tokentx",
                "address": address,
                "startblock": 0,
                "endblock": 99999999,
                "sort": "desc",
                "apikey": api_key
            }

            response = requests.get(url, params=params, timeout=10)
            data = response.json()

            if data.get('status') != '1':
                return {}

            tokens = {}
            for tx in data.get('result', []):
                token_address = tx.get('contractAddress')
                if token_address and token_address not in tokens:
                    tokens[token_address] = {
                        'symbol': tx.get('tokenSymbol', 'UNKNOWN'),
                        'name': tx.get('tokenName', 'Unknown Token'),
                        'decimals': int(tx.get('tokenDecimal', 18))
                    }

            return tokens
        except Exception:
            return {}

    def get_all_balances_with_discovery(self, address: str, use_discovery: bool = True, bscscan_api_key: Optional[str] = None) -> Dict:
        all_balances = {}

        bnb_balance = self.get_bnb_balance(address)
        all_balances['BNB'] = bnb_balance

        popular_balances = self.get_popular_tokens_balances(address)
        all_balances.update(popular_balances)

        if use_discovery:
            bscscan_tokens = self.get_bscscan_tokens(address, bscscan_api_key)
            for token_address, token_info in bscscan_tokens.items():
                if any(t['address'].lower() == token_address.lower() for t in self.POPULAR_TOKENS.values()):
                    continue

                token_balance = self.get_token_balance(
                    address,
                    token_address,
                    token_info['decimals'],
                    token_info['symbol'],
                    token_info['name']
                )
                if token_balance:
                    symbol = token_info.get('symbol') or token_balance.get('symbol') or 'UNKNOWN'
                    if not symbol or symbol.strip() == '':
                        symbol = f"TOKEN_{token_address[:8]}"
                    all_balances[symbol] = token_balance

        return all_balances

    def get_transaction_count(self, address: str) -> int:
        try:
            return self.w3.eth.get_transaction_count(Web3.to_checksum_address(address))
        except Exception:
            return 0
