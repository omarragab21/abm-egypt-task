import asyncio
import argparse
import time
from modules.logger import StructuredLogger
from modules.browser_manager import BrowserManager
from modules.proxy_manager import ProxyManager
from modules.collector import Collector
from modules.result_store import ResultStore
from modules.retry_policy import RetryPolicy
from modules.analyzer import Analyzer

logger = StructuredLogger("Runner")

async def worker(
    run_id: int, 
    url: str,
    browser_manager: BrowserManager, 
    proxy_manager: ProxyManager,
    result_store: ResultStore,
    retry_policy: RetryPolicy,
    semaphore: asyncio.Semaphore
):
    async with semaphore:
        proxy = proxy_manager.get_proxy()
        start_time = time.time()
        result = {
            "run_id": run_id, 
            "proxy": proxy.address if proxy else "direct",
            "proxy_type": proxy.type if proxy else "none",
            "timestamp": start_time,
            "success": False
        }

        context = None
        try:
            # 1. Create Context
            context = await browser_manager.create_context(proxy)
            
            # 2. Execute Collection with Retry
            collector = Collector(url)
            
            # Wrap collect in retry policy
            data = await retry_policy.execute(collector.collect, context)
            
            result.update(data)
            result["success"] = result.get("has_token", False)
            
            if proxy and result["success"]:
                proxy_manager.report_success(proxy)

            logger.info(f"Run {run_id} finished", success=result["success"])

        except Exception as e:
            result["error"] = str(e)
            logger.error(f"Run {run_id} failed", error=result["error"])
            if proxy:
                proxy_manager.report_failure(proxy)
        finally:
            if context:
                await context.close()
            result["duration"] = time.time() - start_time
            await result_store.save(result)

async def main():
    parser = argparse.ArgumentParser(description="reCAPTCHA v3 Test Harness")
    parser.add_argument("--runs", type=int, default=1, help="Total number of runs")
    parser.add_argument("--concurrency", type=int, default=1, help="Concurrent browser sessions")
    parser.add_argument("--url", type=str, required=True, help="Target AUTHORIZED URL")
    parser.add_argument("--proxy-v4", type=str, default="proxies_v4.txt", help="Path to IPv4 proxies")
    parser.add_argument("--proxy-v6", type=str, default="proxies_v6.txt", help="Path to IPv6 proxies")
    args = parser.parse_args()

    # 1. Setup
    logger.info("Starting Test Harness", config=vars(args))
    
    proxy_manager = ProxyManager(args.proxy_v4, args.proxy_v6)
    await proxy_manager.initialize()
    
    browser_manager = BrowserManager()
    await browser_manager.start()
    
    result_store = ResultStore("output/results.jsonl")
    retry_policy = RetryPolicy(max_retries=2)
    semaphore = asyncio.Semaphore(args.concurrency)

    # 2. Execution
    tasks = []
    for i in range(args.runs):
        task = asyncio.create_task(
            worker(i+1, args.url, browser_manager, proxy_manager, result_store, retry_policy, semaphore)
        )
        tasks.append(task)
    
    await asyncio.gather(*tasks)

    # 3. Teardown
    await browser_manager.stop()
    
    # 4. Analysis
    logger.info("Running post-analysis...")
    analyzer = Analyzer("output/results.jsonl", "output/summary.json")
    analyzer.run()
    logger.info("Done.")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
