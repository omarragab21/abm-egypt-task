"""
Full cycle client script that simulates a customer using the API to scrape the site.
This script demonstrates the complete workflow:
1. Submit a reCAPTCHA solving request
2. Poll for results
3. Use the token to scrape the target site
"""
import requests
import time
import json
from typing import Optional, Dict
import argparse

class RecaptchaAPIClient:
    """Client for interacting with the reCAPTCHA solving API."""
    
    def __init__(self, api_base_url: str = "http://localhost:8000"):
        self.api_base_url = api_base_url.rstrip('/')
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
    
    def create_task(
        self,
        url: str,
        min_score: float = 0.7,
        max_retries: int = 3,
        timeout: int = 60
    ) -> Dict:
        """
        Create a new reCAPTCHA solving task.
        
        Args:
            url: Target URL with reCAPTCHA
            min_score: Minimum acceptable score
            max_retries: Maximum retry attempts
            timeout: Timeout in seconds
            
        Returns:
            Task response with task_id
        """
        endpoint = f"{self.api_base_url}/recaptcha/in"
        
        payload = {
            "url": url,
            "min_score": min_score,
            "max_retries": max_retries,
            "timeout": timeout
        }
        
        print(f"[*] Creating reCAPTCHA solving task for: {url}")
        response = self.session.post(endpoint, json=payload)
        response.raise_for_status()
        
        result = response.json()
        print(f"[+] Task created: {result['task_id']}")
        print(f"    Status: {result['status']}")
        print(f"    Message: {result['message']}")
        
        return result
    
    def get_result(self, task_id: str) -> Dict:
        """
        Get the result of a reCAPTCHA solving task.
        
        Args:
            task_id: Task ID from create_task
            
        Returns:
            Result with token if completed, or status if processing
        """
        endpoint = f"{self.api_base_url}/recaptcha/res"
        
        payload = {"task_id": task_id}
        
        response = self.session.post(endpoint, json=payload)
        response.raise_for_status()
        
        return response.json()
    
    def wait_for_result(
        self,
        task_id: str,
        poll_interval: float = 2.0,
        max_wait: int = 120
    ) -> Dict:
        """
        Poll for task result until completed or failed.
        
        Args:
            task_id: Task ID to wait for
            poll_interval: Seconds between polls
            max_wait: Maximum seconds to wait
            
        Returns:
            Final result with token
        """
        start_time = time.time()
        
        print(f"[*] Waiting for task {task_id} to complete...")
        
        while True:
            elapsed = time.time() - start_time
            
            if elapsed > max_wait:
                raise TimeoutError(f"Task {task_id} did not complete within {max_wait} seconds")
            
            result = self.get_result(task_id)
            status = result["status"]
            
            if status == "completed":
                print(f"[+] Task completed successfully!")
                print(f"    Token: {result['token'][:50]}..." if result.get('token') else "    No token")
                print(f"    Score: {result.get('score', 'N/A')}")
                print(f"    Duration: {result.get('duration', 0):.2f}s")
                return result
            
            elif status == "failed":
                print(f"[-] Task failed: {result.get('error', 'Unknown error')}")
                return result
            
            elif status in ["pending", "processing"]:
                print(f"[*] Status: {status} (elapsed: {elapsed:.1f}s)", end='\r')
                time.sleep(poll_interval)
            
            else:
                raise ValueError(f"Unknown status: {status}")
    
    def get_status(self, task_id: str) -> Dict:
        """Get detailed task status."""
        endpoint = f"{self.api_base_url}/recaptcha/status/{task_id}"
        response = self.session.get(endpoint)
        response.raise_for_status()
        return response.json()
    
    def health_check(self) -> Dict:
        """Check API health."""
        endpoint = f"{self.api_base_url}/health"
        response = self.session.get(endpoint)
        response.raise_for_status()
        return response.json()


def simulate_customer_workflow(
    api_url: str,
    target_url: str,
    min_score: float = 0.7,
    max_retries: int = 3,
    timeout: int = 60
):
    """
    Simulate a complete customer workflow:
    1. Create reCAPTCHA solving task
    2. Wait for completion
    3. Use token to scrape site (simulated)
    """
    print("=" * 60)
    print("reCAPTCHA v3 API - Customer Simulation")
    print("=" * 60)
    print()
    
    client = RecaptchaAPIClient(api_url)
    
    # Step 1: Health check
    print("[Step 1] Checking API health...")
    try:
        health = client.health_check()
        print(f"[+] API is healthy")
        print(f"    Browser ready: {health.get('browser_ready', False)}")
        print(f"    Active tasks: {health.get('active_tasks', 0)}")
    except Exception as e:
        print(f"[-] API health check failed: {e}")
        return
    print()
    
    # Step 2: Create task
    print("[Step 2] Creating reCAPTCHA solving task...")
    try:
        task_response = client.create_task(
            url=target_url,
            min_score=min_score,
            max_retries=max_retries,
            timeout=timeout
        )
        task_id = task_response["task_id"]
    except Exception as e:
        print(f"[-] Failed to create task: {e}")
        return
    print()
    
    # Step 3: Wait for result
    print("[Step 3] Waiting for reCAPTCHA to be solved...")
    try:
        result = client.wait_for_result(task_id, poll_interval=2.0, max_wait=timeout + 30)
    except Exception as e:
        print(f"[-] Failed to get result: {e}")
        return
    print()
    
    # Step 4: Use token (simulate scraping)
    if result["status"] == "completed" and result.get("token"):
        print("[Step 4] Using token to scrape target site...")
        token = result["token"]
        
        # Simulate using the token
        print(f"[+] Token received: {token[:50]}...")
        print(f"[+] Token length: {len(token)} characters")
        print(f"[+] Score: {result.get('score', 'N/A')}")
        print(f"[+] Success text: {result.get('success_text', 'N/A')}")
        print()
        
        # In a real scenario, you would:
        # 1. Submit the token to the target site's form
        # 2. Or include it in API requests
        # 3. Or use it for authentication
        
        print("[*] Simulating site scraping with token...")
        print(f"    POST {target_url}")
        print(f"    Headers: {{'X-Recaptcha-Token': '{token[:30]}...'}}")
        print(f"    [Simulated] Site scraping successful!")
        
        return {
            "success": True,
            "task_id": task_id,
            "token": token,
            "score": result.get("score"),
            "duration": result.get("duration")
        }
    else:
        print("[Step 4] Cannot proceed - no token available")
        print(f"    Status: {result['status']}")
        print(f"    Error: {result.get('error', 'N/A')}")
        return {
            "success": False,
            "task_id": task_id,
            "error": result.get("error")
        }


def main():
    parser = argparse.ArgumentParser(
        description="reCAPTCHA v3 API Client - Simulate customer workflow"
    )
    parser.add_argument(
        "--api-url",
        type=str,
        default="http://localhost:8000",
        help="API server URL (default: http://localhost:8000)"
    )
    parser.add_argument(
        "--url",
        type=str,
        default="https://cd.captchaaiplus.com/recaptcha-v3-2.php",
        help="Target URL with reCAPTCHA"
    )
    parser.add_argument(
        "--min-score",
        type=float,
        default=0.7,
        help="Minimum acceptable score (default: 0.7)"
    )
    parser.add_argument(
        "--max-retries",
        type=int,
        default=3,
        help="Maximum retry attempts (default: 3)"
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=60,
        help="Timeout in seconds (default: 60)"
    )
    
    args = parser.parse_args()
    
    try:
        result = simulate_customer_workflow(
            api_url=args.api_url,
            target_url=args.url,
            min_score=args.min_score,
            max_retries=args.max_retries,
            timeout=args.timeout
        )
        
        print()
        print("=" * 60)
        if result and result.get("success"):
            print("✓ Workflow completed successfully!")
        else:
            print("✗ Workflow failed")
        print("=" * 60)
        
    except KeyboardInterrupt:
        print("\n[!] Interrupted by user")
    except Exception as e:
        print(f"\n[-] Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
