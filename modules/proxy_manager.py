import random
import aiofiles
import os
from dataclasses import dataclass
from typing import List, Optional
from modules.logger import StructuredLogger

logger = StructuredLogger(__name__)

@dataclass
class Proxy:
    address: str
    type: str # 'v4' or 'v6'
    fail_count: int = 0
    
    @property
    def formatted(self) -> str:
        # Assuming format is standard http://user:pass@host:port or http://host:port
        # Playwright expects: { "server": "...", "username": "...", "password": "..." }
        # For simplicity here, we return the string URL which Playwright can parse if it's standard 
        # or we might need to parse it ourselves. 
        # For this framework, we'll assume the input lines are full proxy URLs.
        return self.address

class ProxyManager:
    def __init__(self, v4_path: str, v6_path: str):
        self.v4_path = v4_path
        self.v6_path = v6_path
        self.proxies: List[Proxy] = []
        self._initialized = False

    async def initialize(self):
        """Loads proxies from files."""
        if self._initialized:
            return

        self.proxies.extend(await self._load_proxies(self.v4_path, 'v4'))
        self.proxies.extend(await self._load_proxies(self.v6_path, 'v6'))
        
        random.shuffle(self.proxies)
        self._initialized = True
        logger.info(f"Loaded {len(self.proxies)} proxies")

    async def _load_proxies(self, path: str, ptype: str) -> List[Proxy]:
        loaded = []
        if not path or not os.path.exists(path):
            logger.warning(f"Proxy file not found: {path} (Type: {ptype})")
            return []

        try:
            async with aiofiles.open(path, mode='r') as f:
                async for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        loaded.append(Proxy(address=line, type=ptype))
        except Exception as e:
            logger.error(f"Error loading proxy file {path}", error=str(e))
        
        return loaded

    def get_proxy(self) -> Optional[Proxy]:
        """Returns a proxy using a basic rotation strategy."""
        if not self.proxies:
            return None
        
        # Simple health check filter: prioritize low fail counts
        # Sort by fail count to pick healthiest first (simple approach)
        # In high concurrency, exact sorting might be expensive, so we just pick random from top 50%
        candidates = sorted(self.proxies, key=lambda p: p.fail_count)[:max(1, len(self.proxies)//2)]
        return random.choice(candidates)

    def report_failure(self, proxy: Proxy):
        proxy.fail_count += 1
        logger.warning(f"Proxy failure reported", proxy=proxy.address, fails=proxy.fail_count)

    def report_success(self, proxy: Proxy):
        if proxy.fail_count > 0:
            proxy.fail_count -= 1
