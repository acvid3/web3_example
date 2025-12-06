from typing import TYPE_CHECKING
from pathlib import Path
import importlib.util

if TYPE_CHECKING:
    from unit_tests.wallet_balance import WalletBalanceChecker
else:
    def _load_wallet_balance_checker():
        project_root = Path(__file__).parent.parent.parent
        wallet_balance_path = project_root / "unit_tests" / "wallet_balance.py"
        spec = importlib.util.spec_from_file_location("wallet_balance", wallet_balance_path)
        wallet_balance_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(wallet_balance_module)
        return wallet_balance_module.WalletBalanceChecker

    WalletBalanceChecker = _load_wallet_balance_checker()
