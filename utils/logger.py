import os
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime
import threading


class Logger:
    def __init__(self, log_file_name: str, log_directory: str = "logs") -> None:
        self.log_directory: Path = Path(log_directory)
        if not log_file_name.endswith('.log'):
            log_file_name = f"{log_file_name}.log"
        self.log_file_name: str = log_file_name
        self.log_file: Optional[object] = None
        self.lock: threading.Lock = threading.Lock()
        self._ensure_log_file_open()
    
    def _ensure_log_file_open(self) -> None:
        try:
            self.log_directory.mkdir(parents=True, exist_ok=True)
            log_file_path: Path = self.log_directory / self.log_file_name
            
            if self.log_file is None:
                self.log_file = open(log_file_path, 'a', encoding='utf-8')
            elif hasattr(self.log_file, 'closed') and self.log_file.closed:
                try:
                    self.log_file.close()
                except:
                    pass
                self.log_file = open(log_file_path, 'a', encoding='utf-8')
        except (OSError, IOError) as e:
            try:
                if self.log_file:
                    self.log_file.close()
            except:
                pass
            self.log_file = None
    
    def _is_file_valid(self) -> bool:
        if self.log_file is None:
            return False
        if hasattr(self.log_file, 'closed') and self.log_file.closed:
            return False
        try:
            log_file_path: Path = self.log_directory / self.log_file_name
            if not log_file_path.exists():
                return False
            if hasattr(self.log_file, 'name'):
                return Path(self.log_file.name).exists()
        except:
            return False
        return True
    
    def log(self, message: str) -> None:
        timestamp: str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_message: str = f"[{timestamp}] {message}\n"
        
        with self.lock:
            max_retries: int = 2
            for attempt in range(max_retries):
                try:
                    if not self._is_file_valid():
                        if self.log_file:
                            try:
                                self.log_file.close()
                            except:
                                pass
                        self.log_file = None
                    
                    self._ensure_log_file_open()
                    if self.log_file:
                        self.log_file.write(log_message)
                        self.log_file.flush()
                        break
                except (OSError, IOError, AttributeError, ValueError) as e:
                    if attempt < max_retries - 1:
                        try:
                            if self.log_file:
                                self.log_file.close()
                        except:
                            pass
                        self.log_file = None
                    else:
                        pass
            
            print(log_message.strip())
            sys.stdout.flush()
    
    def close(self) -> None:
        with self.lock:
            if self.log_file:
                self.log_file.close()
                self.log_file = None
    
    def __del__(self) -> None:
        self.close()

