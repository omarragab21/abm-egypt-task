import asyncio
import random
from typing import Type, Callable, Optional, Awaitable
from modules.logger import StructuredLogger

logger = StructuredLogger(__name__)

class RetryException(Exception):
    """Base class for retryable errors."""
    pass

class PermanentException(Exception):
    """Base class for non-retryable errors."""
    pass

class RetryPolicy:
    """
    Implements exponential backoff with jitter.
    """
    def __init__(self, max_retries: int = 3, base_delay: float = 1.0, max_delay: float = 10.0):
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay

    async def execute(self, func: Callable[..., Awaitable], *args, **kwargs):
        attempt = 0
        last_exception = None

        while attempt <= self.max_retries:
            try:
                return await func(*args, **kwargs)
            except PermanentException as e:
                logger.error("Permanent failure", error=str(e))
                raise e
            except Exception as e:
                last_exception = e
                attempt += 1
                
                if attempt > self.max_retries:
                    logger.error("Max retries exceeded", error=str(e), attempts=attempt)
                    break
                
                # Exponential backoff with jitter
                delay = min(self.max_delay, self.base_delay * (2 ** (attempt - 1)))
                jitter = random.uniform(0, 0.5 * delay)
                sleep_time = delay + jitter
                
                logger.warning(f"Retryable error: {str(e)}. Retrying...", 
                             attempt=attempt, 
                             sleep_time=f"{sleep_time:.2f}s")
                
                await asyncio.sleep(sleep_time)
        
        raise last_exception or Exception("Unknown retry error")
