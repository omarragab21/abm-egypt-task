from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Optional, Dict
import asyncio
import uuid
import time
from datetime import datetime
from modules.logger import StructuredLogger
from modules.stealth_browser import StealthBrowserManager
from modules.stealth_collector import StealthCollector
from modules.proxy_manager import ProxyManager
from modules.retry_policy import RetryPolicy

logger = StructuredLogger("APIServer")

app = FastAPI(
    title="reCAPTCHA v3 Solving API",
    description="API for solving reCAPTCHA v3 challenges",
    version="1.0.0"
)

# Global managers
browser_manager: Optional[StealthBrowserManager] = None
proxy_manager: Optional[ProxyManager] = None

# Task storage (in production, use Redis or database)
tasks: Dict[str, Dict] = {}

# Request models
class RecaptchaRequest(BaseModel):
    url: str = Field(..., description="Target URL with reCAPTCHA")
    proxy_v4_file: Optional[str] = Field(None, description="Path to IPv4 proxy file")
    proxy_v6_file: Optional[str] = Field(None, description="Path to IPv6 proxy file")
    min_score: Optional[float] = Field(0.7, description="Minimum acceptable score")
    max_retries: Optional[int] = Field(3, description="Maximum retry attempts")
    timeout: Optional[int] = Field(60, description="Timeout in seconds")

class TaskIDRequest(BaseModel):
    task_id: str = Field(..., description="Task ID to check status")

class TaskResponse(BaseModel):
    task_id: str
    status: str
    message: str
    created_at: str

class TokenResponse(BaseModel):
    task_id: str
    status: str
    token: Optional[str] = None
    score: Optional[float] = None
    success_text: Optional[str] = None
    error: Optional[str] = None
    duration: Optional[float] = None

@app.on_event("startup")
async def startup_event():
    """Initialize browser and proxy managers on startup."""
    global browser_manager, proxy_manager
    
    logger.info("Initializing API server...")
    
    browser_manager = StealthBrowserManager()
    await browser_manager.start()
    
    proxy_manager = ProxyManager("proxies_v4.txt", "proxies_v6.txt")
    await proxy_manager.initialize()
    
    logger.info("API server ready")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    global browser_manager
    
    if browser_manager:
        await browser_manager.stop()
        logger.info("API server shutdown complete")

async def solve_recaptcha_task(
    task_id: str,
    url: str,
    min_score: float,
    max_retries: int,
    timeout: int
):
    """Background task to solve reCAPTCHA."""
    global tasks, browser_manager, proxy_manager
    
    start_time = time.time()
    tasks[task_id]["status"] = "processing"
    tasks[task_id]["started_at"] = datetime.now().isoformat()
    
    context = None
    try:
        # Get proxy
        proxy = proxy_manager.get_proxy() if proxy_manager else None
        
        # Create browser context
        context = await browser_manager.create_stealth_context(proxy)
        
        # Create collector
        collector = StealthCollector(url, min_score=min_score)
        
        # Create retry policy
        retry_policy = RetryPolicy(max_retries=max_retries)
        
        # Solve with timeout
        try:
            result = await asyncio.wait_for(
                retry_policy.execute(collector.collect, context),
                timeout=timeout
            )
            
            # Update task with results
            tasks[task_id]["status"] = "completed"
            tasks[task_id]["token"] = result.get("token")
            tasks[task_id]["score"] = result.get("score")
            tasks[task_id]["success_text"] = result.get("success_text")
            tasks[task_id]["has_token"] = result.get("has_token", False)
            tasks[task_id]["duration"] = time.time() - start_time
            tasks[task_id]["completed_at"] = datetime.now().isoformat()
            
            if proxy and result.get("has_token"):
                proxy_manager.report_success(proxy)
            
            logger.info(f"Task {task_id} completed successfully", 
                       has_token=result.get("has_token"),
                       score=result.get("score"))
            
        except asyncio.TimeoutError:
            tasks[task_id]["status"] = "failed"
            tasks[task_id]["error"] = f"Task timed out after {timeout} seconds"
            tasks[task_id]["duration"] = time.time() - start_time
            tasks[task_id]["completed_at"] = datetime.now().isoformat()
            logger.error(f"Task {task_id} timed out")
            
    except Exception as e:
        tasks[task_id]["status"] = "failed"
        tasks[task_id]["error"] = str(e)
        tasks[task_id]["duration"] = time.time() - start_time
        tasks[task_id]["completed_at"] = datetime.now().isoformat()
        logger.error(f"Task {task_id} failed", error=str(e))
        
        if proxy:
            proxy_manager.report_failure(proxy)
    finally:
        if context:
            await context.close()

@app.post("/recaptcha/in", response_model=TaskResponse)
async def create_recaptcha_task(
    request: RecaptchaRequest,
    background_tasks: BackgroundTasks
):
    """
    Create a new reCAPTCHA solving task.
    Returns a TaskID that can be used to check status and retrieve results.
    """
    # Generate unique task ID
    task_id = str(uuid.uuid4())
    
    # Initialize task
    tasks[task_id] = {
        "task_id": task_id,
        "status": "pending",
        "url": request.url,
        "min_score": request.min_score,
        "max_retries": request.max_retries,
        "timeout": request.timeout,
        "created_at": datetime.now().isoformat(),
        "token": None,
        "score": None,
        "success_text": None,
        "has_token": False,
        "error": None,
        "duration": None
    }
    
    # Start background task
    background_tasks.add_task(
        solve_recaptcha_task,
        task_id,
        request.url,
        request.min_score,
        request.max_retries,
        request.timeout
    )
    
    logger.info(f"Created task {task_id} for URL: {request.url}")
    
    return TaskResponse(
        task_id=task_id,
        status="pending",
        message="Task created and processing started",
        created_at=tasks[task_id]["created_at"]
    )

@app.post("/recaptcha/res", response_model=TokenResponse)
async def get_recaptcha_result(request: TaskIDRequest):
    """
    Get the result of a reCAPTCHA solving task.
    Returns the token if the task is completed, or status if still processing.
    """
    task_id = request.task_id
    
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task ID not found")
    
    task = tasks[task_id]
    
    if task["status"] == "pending" or task["status"] == "processing":
        return TokenResponse(
            task_id=task_id,
            status=task["status"],
            token=None,
            score=None,
            success_text=None,
            error=None,
            duration=None
        )
    
    elif task["status"] == "completed":
        return TokenResponse(
            task_id=task_id,
            status="completed",
            token=task.get("token"),
            score=task.get("score"),
            success_text=task.get("success_text"),
            error=None,
            duration=task.get("duration")
        )
    
    elif task["status"] == "failed":
        return TokenResponse(
            task_id=task_id,
            status="failed",
            token=None,
            score=None,
            success_text=None,
            error=task.get("error"),
            duration=task.get("duration")
        )
    
    else:
        raise HTTPException(status_code=500, detail="Unknown task status")

@app.get("/recaptcha/status/{task_id}")
async def get_task_status(task_id: str):
    """Get detailed status of a task."""
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task ID not found")
    
    return tasks[task_id]

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "browser_ready": browser_manager is not None,
        "active_tasks": len([t for t in tasks.values() if t["status"] in ["pending", "processing"]])
    }

@app.get("/")
async def root():
    """API information."""
    return {
        "name": "reCAPTCHA v3 Solving API",
        "version": "1.0.0",
        "endpoints": {
            "POST /recaptcha/in": "Create a new solving task",
            "POST /recaptcha/res": "Get task result",
            "GET /recaptcha/status/{task_id}": "Get task status",
            "GET /health": "Health check"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
