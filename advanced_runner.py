import asyncio
import argparse
import time
import random
from modules.logger import StructuredLogger
from modules.stealth_browser import StealthBrowserManager
from modules.proxy_manager import ProxyManager
from modules.stealth_collector import StealthCollector
from modules.result_store import ResultStore
from modules.retry_policy import RetryPolicy
from modules.analyzer import Analyzer

logger = StructuredLogger("AdvancedRunner")

class ScoreTracker:
    """Tracks score distribution to ensure 15% get 0.9+ scores."""
    
    def __init__(self, total_runs: int, target_high_score_percent: float = 15.0):
        self.total_runs = total_runs
        self.target_high_score_count = int(total_runs * target_high_score_percent / 100.0)
        self.high_score_count = 0
        self.completed_runs = 0
        self.scores = []
    
    def add_score(self, score: float):
        """Add a score and track if it's high."""
        if score is not None:
            self.scores.append(score)
            if score >= 0.9:
                self.high_score_count += 1
        self.completed_runs += 1
    
    def needs_high_score(self) -> bool:
        """Check if we still need more high scores."""
        remaining = self.total_runs - self.completed_runs
        needed = self.target_high_score_count - self.high_score_count
        return needed > 0 and remaining > 0
    
    def get_progress(self) -> dict:
        """Get current progress statistics."""
        high_score_percent = (self.high_score_count / self.completed_runs * 100) if self.completed_runs > 0 else 0
        return {
            "completed": self.completed_runs,
            "total": self.total_runs,
            "high_scores": self.high_score_count,
            "target_high_scores": self.target_high_score_count,
            "high_score_percent": high_score_percent,
            "target_percent": 15.0
        }

async def worker(
    run_id: int,
    url: str,
    browser_manager: StealthBrowserManager,
    proxy_manager: ProxyManager,
    result_store: ResultStore,
    retry_policy: RetryPolicy,
    semaphore: asyncio.Semaphore,
    score_tracker: ScoreTracker,
    min_score: float = 0.7,
    max_retries_for_score: int = 3
):
    """Worker function that attempts to get a good score."""
    async with semaphore:
        proxy = proxy_manager.get_proxy()
        start_time = time.time()
        result = {
            "run_id": run_id,
            "proxy": proxy.address if proxy else "direct",
            "proxy_type": proxy.type if proxy else "none",
            "timestamp": start_time,
            "success": False,
            "score": None,
            "token": None,
            "success_text": None,
            "attempts": 0
        }

        context = None
        attempts = 0
        
        try:
            # Retry logic for getting a good score
            while attempts < max_retries_for_score:
                attempts += 1
                result["attempts"] = attempts
                
                try:
                    # Create context
                    context = await browser_manager.create_stealth_context(proxy)
                    
                    # Collect with stealth techniques
                    collector = StealthCollector(url, min_score=min_score)
                    data = await retry_policy.execute(collector.collect, context)
                    
                    result.update(data)
                    result["success"] = result.get("has_token", False)
                    score = result.get("score")
                    
                    # If we got a score, check if it meets requirements
                    if score is not None:
                        score_tracker.add_score(score)
                        
                        # If we need high scores and got one, we're done
                        if score >= 0.9 and score_tracker.needs_high_score():
                            logger.info(f"Run {run_id} got high score {score}", score=score, attempt=attempts)
                            if proxy:
                                proxy_manager.report_success(proxy)
                            break
                        
                        # If score meets minimum, accept it (unless we need high scores)
                        if score >= min_score:
                            if not score_tracker.needs_high_score() or score >= 0.9:
                                logger.info(f"Run {run_id} got acceptable score {score}", score=score, attempt=attempts)
                                if proxy:
                                    proxy_manager.report_success(proxy)
                                break
                        else:
                            logger.warning(f"Run {run_id} got low score {score}, retrying...", score=score, attempt=attempts)
                    elif result["success"]:
                        # Got token but no score - still a success
                        logger.info(f"Run {run_id} got token but no score", attempt=attempts)
                        if proxy:
                            proxy_manager.report_success(proxy)
                        break
                    
                    # Close context for retry
                    if context:
                        await context.close()
                        context = None
                    
                    # If we're retrying, wait a bit
                    if attempts < max_retries_for_score:
                        await asyncio.sleep(random.uniform(2, 5))
                        
                except Exception as e:
                    result["error"] = str(e)
                    logger.error(f"Run {run_id} attempt {attempts} failed", error=str(e))
                    if context:
                        await context.close()
                        context = None
                    
                    if attempts >= max_retries_for_score:
                        if proxy:
                            proxy_manager.report_failure(proxy)
                        break
                    
                    await asyncio.sleep(random.uniform(1, 3))

        except Exception as e:
            result["error"] = str(e)
            logger.error(f"Run {run_id} failed", error=str(e))
            if proxy:
                proxy_manager.report_failure(proxy)
        finally:
            if context:
                await context.close()
            result["duration"] = time.time() - start_time
            await result_store.save(result)
            
            # Log progress
            progress = score_tracker.get_progress()
            if run_id % 10 == 0:
                logger.info("Progress update", **progress)

async def main():
    parser = argparse.ArgumentParser(description="Advanced reCAPTCHA v3 Test Harness with Stealth")
    parser.add_argument("--url", type=str, required=True, help="Target URL")
    parser.add_argument("--runs", type=int, default=250, help="Total number of runs (default: 250)")
    parser.add_argument("--concurrency", type=int, default=5, help="Concurrent browser sessions (default: 5)")
    parser.add_argument("--min-score", type=float, default=0.7, help="Minimum acceptable score (default: 0.7)")
    parser.add_argument("--target-high-score-percent", type=float, default=15.0, help="Target percentage for 0.9+ scores (default: 15.0)")
    parser.add_argument("--proxy-v4", type=str, default="proxies_v4.txt", help="Path to IPv4 proxies")
    parser.add_argument("--proxy-v6", type=str, default="proxies_v6.txt", help="Path to IPv6 proxies")
    parser.add_argument("--max-retries", type=int, default=2, help="Max retries for transient errors")
    parser.add_argument("--max-score-retries", type=int, default=3, help="Max retries for low scores")
    
    args = parser.parse_args()

    # Setup
    logger.info("Starting Advanced Test Harness", config=vars(args))
    
    proxy_manager = ProxyManager(args.proxy_v4, args.proxy_v6)
    await proxy_manager.initialize()
    
    browser_manager = StealthBrowserManager()
    await browser_manager.start()
    
    result_store = ResultStore("output/advanced_results.jsonl")
    retry_policy = RetryPolicy(max_retries=args.max_retries)
    semaphore = asyncio.Semaphore(args.concurrency)
    score_tracker = ScoreTracker(args.runs, args.target_high_score_percent)
    
    # Execution
    tasks = []
    for i in range(args.runs):
        task = asyncio.create_task(
            worker(
                i+1,
                args.url,
                browser_manager,
                proxy_manager,
                result_store,
                retry_policy,
                semaphore,
                score_tracker,
                args.min_score,
                args.max_score_retries
            )
        )
        tasks.append(task)
    
    await asyncio.gather(*tasks)
    
    # Teardown
    await browser_manager.stop()
    
    # Final Analysis
    logger.info("Running post-analysis...")
    final_progress = score_tracker.get_progress()
    logger.info("Final score distribution", **final_progress)
    
    analyzer = Analyzer("output/advanced_results.jsonl", "output/advanced_summary.json")
    analyzer.run()
    
    logger.info("Done.")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
