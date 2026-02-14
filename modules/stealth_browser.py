from playwright.async_api import async_playwright, Playwright, Browser, BrowserContext
from typing import Optional
import random
from modules.logger import StructuredLogger
from modules.proxy_manager import Proxy

logger = StructuredLogger(__name__)

class StealthBrowserManager:
    """Advanced browser manager with stealth techniques for higher reCAPTCHA scores."""
    
    def __init__(self):
        self.playwright: Optional[Playwright] = None
        self.browser: Optional[Browser] = None

    async def start(self):
        """Initializes Playwright with stealth configuration."""
        self.playwright = await async_playwright().start()
        
        # Launch with stealth arguments
        self.browser = await self.playwright.chromium.launch(
            headless=True,
            args=[
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--disable-accelerated-2d-canvas',
                '--no-first-run',
                '--no-zygote',
                '--disable-gpu',
                '--disable-web-security',
                '--disable-features=IsolateOrigins,site-per-process',
            ]
        )
        logger.info("Stealth browser started")

    async def stop(self):
        """Closes browser and Playwright."""
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
        logger.info("Stealth browser stopped")

    def _get_random_user_agent(self) -> str:
        """Returns a random realistic user agent."""
        user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15",
        ]
        return random.choice(user_agents)

    def _get_random_viewport(self) -> dict:
        """Returns a random realistic viewport size."""
        viewports = [
            {"width": 1920, "height": 1080},
            {"width": 1366, "height": 768},
            {"width": 1536, "height": 864},
            {"width": 1440, "height": 900},
            {"width": 1280, "height": 720},
        ]
        return random.choice(viewports)

    def _get_random_timezone(self) -> str:
        """Returns a random timezone."""
        timezones = [
            "America/New_York",
            "America/Los_Angeles",
            "America/Chicago",
            "Europe/London",
            "Europe/Paris",
            "Asia/Tokyo",
            "Australia/Sydney",
        ]
        return random.choice(timezones)

    async def create_stealth_context(self, proxy: Optional[Proxy] = None) -> BrowserContext:
        """Creates a browser context with advanced stealth features."""
        if not self.browser:
            raise RuntimeError("Browser not started")

        proxy_config = None
        if proxy:
            # Parse proxy URL if it contains authentication
            proxy_url = proxy.address
            if "@" in proxy_url:
                # Format: http://user:pass@host:port
                parts = proxy_url.split("://")
                if len(parts) == 2:
                    auth_and_server = parts[1].split("@")
                    if len(auth_and_server) == 2:
                        auth = auth_and_server[0].split(":")
                        server = auth_and_server[1]
                        proxy_config = {
                            "server": f"{parts[0]}://{server}",
                            "username": auth[0] if len(auth) > 0 else None,
                            "password": auth[1] if len(auth) > 1 else None,
                        }
                    else:
                        proxy_config = {"server": proxy_url}
                else:
                    proxy_config = {"server": proxy_url}
            else:
                proxy_config = {"server": proxy_url}

        viewport = self._get_random_viewport()
        context = await self.browser.new_context(
            proxy=proxy_config,
            user_agent=self._get_random_user_agent(),
            viewport=viewport,
            locale=random.choice(["en-US", "en-GB", "en-CA"]),
            timezone_id=self._get_random_timezone(),
            permissions=[],
            geolocation=None,
            color_scheme="light",
        )

        # Inject stealth scripts to avoid detection
        await context.add_init_script("""
            // Override webdriver property
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });

            // Override plugins
            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5]
            });

            // Override languages
            Object.defineProperty(navigator, 'languages', {
                get: () => ['en-US', 'en']
            });

            // Override permissions
            const originalQuery = window.navigator.permissions.query;
            window.navigator.permissions.query = (parameters) => (
                parameters.name === 'notifications' ?
                    Promise.resolve({ state: Notification.permission }) :
                    originalQuery(parameters)
            );

            // Chrome runtime
            window.chrome = {
                runtime: {}
            };

            // Override toString methods
            const getParameter = WebGLRenderingContext.prototype.getParameter;
            WebGLRenderingContext.prototype.getParameter = function(parameter) {
                if (parameter === 37445) {
                    return 'Intel Inc.';
                }
                if (parameter === 37446) {
                    return 'Intel Iris OpenGL Engine';
                }
                return getParameter(parameter);
            };
        """)

        return context
