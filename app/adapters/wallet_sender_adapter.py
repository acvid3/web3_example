from typing import TYPE_CHECKING
from pathlib import Path
import importlib.util

if TYPE_CHECKING:
    from unit_tests.wallet_sender import WalletSender
else:
    def _load_wallet_sender():
        project_root = Path(__file__).parent.parent.parent
        wallet_sender_path = project_root / "unit_tests" / "wallet_sender.py"
        spec = importlib.util.spec_from_file_location("wallet_sender", wallet_sender_path)
        wallet_sender_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(wallet_sender_module)
        return wallet_sender_module.WalletSender

    WalletSender = _load_wallet_sender()
