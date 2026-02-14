from playwright.async_api import BrowserContext, Page, TimeoutError as PlaywrightTimeoutError
import random
import asyncio
from modules.logger import StructuredLogger
from modules.retry_policy import RetryException, PermanentException

logger = StructuredLogger(__name__)

class StealthCollector:
    """Advanced collector with human-like behavior for higher scores."""
    
    def __init__(self, url: str, min_score: float = 0.7):
        self.url = url
        self.min_score = min_score

    async def _human_delay(self, min_ms: int = 100, max_ms: int = 500):
        """Random human-like delay."""
        delay = random.randint(min_ms, max_ms)
        await asyncio.sleep(delay / 1000.0)

    async def _human_mouse_move(self, page: Page):
        """Simulate human-like mouse movements."""
        try:
            # Get viewport size
            viewport = page.viewport_size
            if not viewport:
                return
            
            # Random mouse movements
            for _ in range(random.randint(2, 5)):
                x = random.randint(0, viewport['width'])
                y = random.randint(0, viewport['height'])
                await page.mouse.move(x, y, steps=random.randint(10, 20))
                await self._human_delay(50, 150)
        except Exception as e:
            logger.warning(f"Mouse movement failed: {str(e)}")

    async def _human_scroll(self, page: Page):
        """Simulate human-like scrolling."""
        try:
            viewport = page.viewport_size
            if not viewport:
                return
            
            # Random scrolls
            scroll_amount = random.randint(100, 500)
            scroll_direction = random.choice([-1, 1])
            
            for _ in range(random.randint(1, 3)):
                await page.mouse.wheel(0, scroll_amount * scroll_direction)
                await self._human_delay(200, 400)
        except Exception as e:
            logger.warning(f"Scrolling failed: {str(e)}")

    async def _simulate_human_behavior(self, page: Page):
        """Simulate various human behaviors before interacting."""
        # Random delay before any action
        await self._human_delay(500, 1500)
        
        # Random mouse movements
        if random.random() > 0.3:  # 70% chance
            await self._human_mouse_move(page)
        
        # Random scrolling
        if random.random() > 0.5:  # 50% chance
            await self._human_scroll(page)
        
        # Another delay
        await self._human_delay(300, 800)

    async def collect(self, context: BrowserContext) -> dict:
        """
        Navigates to the page with human-like behavior and extracts reCAPTCHA token/score.
        Returns a dict with token, score, and success text.
        """
        page: Page = await context.new_page()
        try:
            # Navigate with realistic timing
            await page.goto(self.url, wait_until="domcontentloaded", timeout=30000)
            await self._human_delay(1000, 2000)
            
            # Simulate human behavior before clicking
            await self._simulate_human_behavior(page)
            
            token = None
            score = None
            success_text = None
            
            # Find and click the button with human-like behavior
            try:
                button_selectors = [
                    'button:has-text("Run reCAPTCHA")',
                    'button:has-text("Run")',
                    'input[type="button"]:has-text("Run")',
                    'button',
                    'input[type="button"]'
                ]
                
                button = None
                for selector in button_selectors:
                    try:
                        button = await page.wait_for_selector(selector, timeout=3000)
                        if button:
                            button_text = await button.inner_text()
                            if "run" in button_text.lower() or "recaptcha" in button_text.lower():
                                # Move mouse to button before clicking
                                box = await button.bounding_box()
                                if box:
                                    await page.mouse.move(
                                        box['x'] + box['width'] / 2,
                                        box['y'] + box['height'] / 2,
                                        steps=random.randint(5, 15)
                                    )
                                    await self._human_delay(100, 300)
                                
                                await button.click()
                                logger.info("Clicked reCAPTCHA test button")
                                
                                # Wait for reCAPTCHA to execute with human-like delays
                                await self._human_delay(2000, 4000)
                                
                                # Simulate some post-click behavior
                                if random.random() > 0.5:
                                    await self._human_mouse_move(page)
                                
                                break
                    except PlaywrightTimeoutError:
                        continue
            except Exception as e:
                logger.warning(f"Could not click button: {str(e)}")
            
            # Wait for token to appear
            await self._human_delay(1000, 2000)
            
            # Extract token
            try:
                # Try standard reCAPTCHA elements first
                token_el = await page.wait_for_selector(
                    'textarea[name="g-recaptcha-response"], textarea#g-recaptcha-response, textarea[id*="recaptcha"]',
                    timeout=5000
                )
                if token_el:
                    token = await token_el.input_value()
                    logger.info("Found token in textarea element")
            except PlaywrightTimeoutError:
                pass
            
            # Fallback: check all textboxes
            if not token:
                try:
                    textboxes = await page.query_selector_all('input[type="text"], textarea, input:not([type])')
                    for textbox in textboxes:
                        value = await textbox.input_value()
                        if value and len(value) > 100:
                            token = value
                            logger.info("Found token in textbox")
                            break
                except Exception as e:
                    logger.warning(f"Error checking textboxes: {str(e)}")
            
            # JavaScript extraction as last resort
            if not token:
                try:
                    token = await page.evaluate("""
                        () => {
                            const textarea = document.querySelector('textarea[name="g-recaptcha-response"]') || 
                                          document.querySelector('#g-recaptcha-response') ||
                                          document.querySelector('textarea[id*="recaptcha"]');
                            if (textarea && textarea.value) return textarea.value;
                            
                            const inputs = document.querySelectorAll('input[type="text"], textarea, input:not([type])');
                            for (let input of inputs) {
                                if (input.value && input.value.length > 100) {
                                    return input.value;
                                }
                            }
                            
                            if (window.grecaptcha && window.grecaptcha.getResponse) {
                                try {
                                    return window.grecaptcha.getResponse();
                                } catch(e) {}
                            }
                            
                            return null;
                        }
                    """)
                except Exception as e:
                    logger.warning(f"Error extracting token via JavaScript: {str(e)}")

            # Extract score and success text from page
            try:
                content = await page.content()
                page_text = await page.inner_text('body')
                
                # Look for score patterns
                import re
                score_patterns = [
                    r'score[:\s]*([0-9.]+)',
                    r'Score[:\s]*([0-9.]+)',
                    r'([0-9]\.[0-9]+)\s*score',
                ]
                
                for pattern in score_patterns:
                    score_match = re.search(pattern, content, re.IGNORECASE)
                    if score_match:
                        try:
                            score = float(score_match.group(1))
                            break
                        except (ValueError, IndexError):
                            continue
                
                # Extract success text - look for common success indicators
                success_indicators = [
                    'success',
                    'passed',
                    'verified',
                    'valid',
                    'completed',
                ]
                
                # Check page text for success messages
                for indicator in success_indicators:
                    if indicator.lower() in page_text.lower():
                        # Try to extract the full success message
                        lines = page_text.split('\n')
                        for line in lines:
                            if indicator.lower() in line.lower():
                                success_text = line.strip()
                                break
                        if success_text:
                            break
                
                # If no explicit success text, check if token exists (implicit success)
                if not success_text and token:
                    success_text = "Token generated successfully"
                    
            except Exception as e:
                logger.warning(f"Error extracting score/success text: {str(e)}")

            return {
                "token": token,
                "token_prefix": token[:20] + "..." if token else None,
                "has_token": bool(token),
                "token_length": len(token) if token else 0,
                "url": page.url,
                "title": await page.title(),
                "score": score,
                "success_text": success_text,
                "meets_min_score": score is not None and score >= self.min_score
            }

        except PlaywrightTimeoutError as e:
            raise RetryException(f"Timeout navigating to {self.url}") from e
        except Exception as e:
            raise RetryException(f"Navigation error: {str(e)}") from e
        finally:
            await page.close()
