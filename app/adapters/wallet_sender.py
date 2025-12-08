from typing import Optional, Dict
from web3 import Web3
from eth_account import Account
from decimal import Decimal
import time


class WalletSender:
    def __init__(self, private_key: str, network: str = "mainnet", rpc_url: Optional[str] = None):
        self.private_key = private_key
        self.account = Account.from_key(private_key)
        self.wallet_address = self.account.address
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
        self.chain_id = 56 if network == "mainnet" else 97

    def send_bnb(self, to_address: str, amount_bnb: Decimal, gas_price: Optional[int] = None) -> str:
        try:
            amount_wei = self.w3.to_wei(float(amount_bnb), 'ether')

            nonce = self.w3.eth.get_transaction_count(self.wallet_address)

            if gas_price is None:
                gas_price = self.w3.eth.gas_price
            else:
                gas_price = self.w3.to_wei(gas_price, 'gwei')

            transaction = {
                'to': Web3.to_checksum_address(to_address),
                'value': amount_wei,
                'gas': 21000,
                'gasPrice': gas_price,
                'nonce': nonce,
                'chainId': self.chain_id
            }

            signed_txn = self.account.sign_transaction(transaction)

            tx_hash = self.w3.eth.send_raw_transaction(signed_txn.rawTransaction)

            return tx_hash.hex()
        except Exception as error:
            raise Exception(f"Failed to send BNB: {str(error)}")

    def send_token(
        self,
        to_address: str,
        token_address: str,
        amount: Decimal,
        token_decimals: int = 18,
        gas_price: Optional[int] = None
    ) -> str:
        try:
            erc20_abi = [
                {
                    "constant": False,
                    "inputs": [
                        {"name": "_to", "type": "address"},
                        {"name": "_value", "type": "uint256"}
                    ],
                    "name": "transfer",
                    "outputs": [{"name": "", "type": "bool"}],
                    "type": "function"
                }
            ]

            amount_units = int(amount * (10 ** token_decimals))

            token_contract = self.w3.eth.contract(
                address=Web3.to_checksum_address(token_address),
                abi=erc20_abi
            )

            transaction = token_contract.functions.transfer(
                Web3.to_checksum_address(to_address),
                amount_units
            ).build_transaction({
                'from': self.wallet_address,
                'nonce': self.w3.eth.get_transaction_count(self.wallet_address),
                'gas': 100000,
                'gasPrice': gas_price if gas_price else self.w3.eth.gas_price,
                'chainId': self.chain_id
            })

            signed_txn = self.account.sign_transaction(transaction)

            tx_hash = self.w3.eth.send_raw_transaction(signed_txn.rawTransaction)

            return tx_hash.hex()
        except Exception as error:
            raise Exception(f"Failed to send token: {str(error)}")

    def wait_for_transaction(self, transaction_hash: str, timeout: int = 300) -> Dict:
        start_time = time.time()

        while time.time() - start_time < timeout:
            try:
                receipt = self.w3.eth.get_transaction_receipt(transaction_hash)
                if receipt:
                    status = "success" if receipt.get('status') == 1 else "failed"
                    return {
                        "transaction_hash": transaction_hash,
                        "status": status,
                        "block_number": receipt.get('blockNumber'),
                        "gas_used": receipt.get('gasUsed'),
                        "confirmations": 1
                    }
            except Exception:
                pass

            time.sleep(2)

        return {
            "transaction_hash": transaction_hash,
            "status": "pending",
            "block_number": None,
            "gas_used": None,
            "confirmations": 0
        }
