from playwright.async_api import async_playwright, Playwright, Browser
from typing import Optional, Dict
from modules.logger import StructuredLogger
from modules.proxy_manager import Proxy

logger = StructuredLogger(__name__)

class BrowserManager:
    def __init__(self):
        self.playwright: Optional[Playwright] = None
        self.browser: Optional[Browser] = None

    async def start(self):
        """Initializes Playwright and Browser."""
        self.playwright = await async_playwright().start()
        # Using chromium for standard reCAPTCHA testing
        self.browser = await self.playwright.chromium.launch(
            headless=True,
            args=[
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-blink-features=AutomationControlled' # Basic evasion avoidance check (standard practice even for authorized)
            ]
        )
        logger.info("Browser started")

    async def stop(self):
        """Closes browser and Playwright."""
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
        logger.info("Browser stopped")

    async def create_context(self, proxy: Optional[Proxy] = None):
        """Creates a new isolated browser context."""
        if not self.browser:
            raise RuntimeError("Browser not started")

        proxy_config = None
        if proxy:
            # Simple parsing: assume proxy.address is a valid proxy string for Playwright
            # If authentication is needed, it should be part of the URL or parsed here
            proxy_config = {"server": proxy.address}

        context = await self.browser.new_context(
            proxy=proxy_config,
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            # Determine viewport randomly or standard to vary fingerprints slightly
            viewport={"width": 1280, "height": 720},
            locale="en-US",
            timezone_id="America/New_York"
        )
        
        return context
