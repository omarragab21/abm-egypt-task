from playwright.async_api import BrowserContext, Page, TimeoutError as PlaywrightTimeoutError
from modules.logger import StructuredLogger
from modules.retry_policy import RetryException, PermanentException

logger = StructuredLogger(__name__)

class Collector:
    def __init__(self, url: str):
        self.url = url

    async def collect(self, context: BrowserContext) -> dict:
        """
        Navigates to the page and extracts reCAPTCHA token/score.
        Returns a dict of collected data.
        """
        page: Page = await context.new_page()
        try:
            # Navigate with timeout
            await page.goto(self.url, wait_until="networkidle", timeout=30000)
            
            # Wait for page to fully load
            await page.wait_for_load_state("domcontentloaded")
            
            token = None
            score = None
            
            # Strategy 1: Try to find and click the "Run reCAPTCHA v3 test" button
            # This is specific to https://cd.captchaaiplus.com/recaptcha-v3-2.php
            try:
                # Look for button with text containing "Run reCAPTCHA" or "Run"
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
                        button = await page.wait_for_selector(selector, timeout=2000)
                        if button:
                            button_text = await button.inner_text()
                            if "run" in button_text.lower() or "recaptcha" in button_text.lower():
                                await button.click()
                                logger.info("Clicked reCAPTCHA test button")
                                # Wait for reCAPTCHA to execute
                                await page.wait_for_timeout(3000)
                                break
                    except PlaywrightTimeoutError:
                        continue
            except Exception as e:
                logger.warning(f"Could not click button: {str(e)}")
            
            # Strategy 2: Try to find token in common reCAPTCHA elements
            try:
                # Look for textarea with g-recaptcha-response name or id
                token_el = await page.wait_for_selector(
                    'textarea[name="g-recaptcha-response"], textarea#g-recaptcha-response, textarea[id*="recaptcha"]',
                    timeout=5000
                )
                if token_el:
                    token = await token_el.input_value()
                    logger.info("Found token in textarea element")
            except PlaywrightTimeoutError:
                pass
            
            # Strategy 3: Look for token in any textbox/input that might contain it
            if not token:
                try:
                    # Wait a bit for token to populate
                    await page.wait_for_timeout(1000)
                    # The token appears in a textbox after clicking the button
                    textboxes = await page.query_selector_all('input[type="text"], textarea, input:not([type])')
                    for textbox in textboxes:
                        value = await textbox.input_value()
                        # reCAPTCHA v3 tokens are typically long strings (200+ chars)
                        if value and len(value) > 100:
                            token = value
                            logger.info("Found token in textbox")
                            break
                except Exception as e:
                    logger.warning(f"Error checking textboxes: {str(e)}")
            
            # Strategy 4: Try to extract token from page content/JavaScript
            if not token:
                try:
                    # Check if token is in page content or can be extracted via JavaScript
                    token = await page.evaluate("""
                        () => {
                            // Try to find token in various places
                            const textarea = document.querySelector('textarea[name="g-recaptcha-response"]') || 
                                          document.querySelector('#g-recaptcha-response') ||
                                          document.querySelector('textarea[id*="recaptcha"]');
                            if (textarea && textarea.value) return textarea.value;
                            
                            // Check all inputs/textareas for long values
                            const inputs = document.querySelectorAll('input[type="text"], textarea, input:not([type])');
                            for (let input of inputs) {
                                if (input.value && input.value.length > 100) {
                                    return input.value;
                                }
                            }
                            
                            // Try to get from grecaptcha if available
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

            # Extract score if available on the page
            try:
                content = await page.content()
                # Look for score patterns in the HTML
                import re
                score_match = re.search(r'score[:\s]*([0-9.]+)', content, re.IGNORECASE)
                if score_match:
                    score = float(score_match.group(1))
            except Exception:
                pass

            return {
                "token": token,  # Full token for verification
                "token_prefix": token[:20] + "..." if token else None,
                "has_token": bool(token),
                "token_length": len(token) if token else 0,
                "url": page.url,
                "title": await page.title(),
                "score": score
            }

        except PlaywrightTimeoutError as e:
            raise RetryException(f"Timeout navigating to {self.url}") from e
        except Exception as e:
            raise RetryException(f"Navigation error: {str(e)}") from e
        finally:
            await page.close()
