# Task 2: Python API Framework Assessment

## Overview

This task implements a FastAPI-based REST API for solving reCAPTCHA v3 challenges, with a complete client simulation script.

## Architecture

```
┌─────────────────┐
│   API Client    │  (api_client.py)
│  (Customer)     │
└────────┬────────┘
         │ HTTP REST API
         ▼
┌─────────────────┐
│   API Server    │  (api_server.py)
│    FastAPI      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Task Manager   │  (Background Tasks)
│  + Browser      │
│  + Collector    │
└─────────────────┘
```

## Components

### 1. API Server (`api_server.py`)

FastAPI application with two main endpoints:

#### POST `/recaptcha/in`
- **Purpose**: Create a new reCAPTCHA solving task
- **Input**: URL, min_score, max_retries, timeout
- **Output**: TaskID
- **Behavior**: Starts background task to solve reCAPTCHA

#### POST `/recaptcha/res`
- **Purpose**: Get task result
- **Input**: TaskID
- **Output**: Token (if completed) or status
- **Behavior**: Returns token when task completes

### 2. Client Script (`api_client.py`)

Simulates a complete customer workflow:
1. Health check
2. Create task
3. Poll for result
4. Use token to scrape site

## Quick Start

### Step 1: Install Dependencies

```bash
pip3 install --user fastapi uvicorn[standard] pydantic requests
```

### Step 2: Start API Server

```bash
# Option 1: Use startup script
./start_api.sh

# Option 2: Direct Python
python3 api_server.py

# Option 3: Uvicorn
uvicorn api_server:app --host 0.0.0.0 --port 8000 --reload
```

### Step 3: Run Client Simulation

In another terminal:

```bash
python3 api_client.py --url "https://cd.captchaaiplus.com/recaptcha-v3-2.php"
```

## API Usage Examples

### Using curl

**Create Task:**
```bash
curl -X POST "http://localhost:8000/recaptcha/in" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://cd.captchaaiplus.com/recaptcha-v3-2.php",
    "min_score": 0.7,
    "max_retries": 3,
    "timeout": 60
  }'
```

**Get Result:**
```bash
curl -X POST "http://localhost:8000/recaptcha/res" \
  -H "Content-Type: application/json" \
  -d '{"task_id": "YOUR_TASK_ID"}'
```

### Using Python

```python
import requests
import time

# Create task
response = requests.post(
    "http://localhost:8000/recaptcha/in",
    json={"url": "https://cd.captchaaiplus.com/recaptcha-v3-2.php"}
)
task_id = response.json()["task_id"]

# Poll for result
while True:
    response = requests.post(
        "http://localhost:8000/recaptcha/res",
        json={"task_id": task_id}
    )
    result = response.json()
    
    if result["status"] == "completed":
        print(f"Token: {result['token']}")
        break
    elif result["status"] == "failed":
        print(f"Error: {result['error']}")
        break
    
    time.sleep(2)
```

## API Endpoints Summary

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/recaptcha/in` | POST | Create solving task |
| `/recaptcha/res` | POST | Get task result |
| `/recaptcha/status/{task_id}` | GET | Get detailed status |
| `/health` | GET | Health check |
| `/` | GET | API info |
| `/docs` | GET | Swagger UI |
| `/redoc` | GET | ReDoc documentation |

## Task Lifecycle

```
1. Client → POST /recaptcha/in
   ↓
2. Server creates task (status: "pending")
   ↓
3. Background task starts (status: "processing")
   ↓
4. Browser automation solves reCAPTCHA
   ↓
5. Task completes (status: "completed" or "failed")
   ↓
6. Client → POST /recaptcha/res
   ↓
7. Server returns token or error
```

## Features

✅ **Async Processing**: Non-blocking task creation  
✅ **Background Tasks**: FastAPI BackgroundTasks for solving  
✅ **Task Management**: In-memory task storage with status tracking  
✅ **Stealth Integration**: Uses existing stealth browser and collector  
✅ **Error Handling**: Comprehensive error messages  
✅ **Health Monitoring**: Health check endpoint  
✅ **API Documentation**: Auto-generated Swagger/ReDoc  
✅ **Client Simulation**: Complete workflow demonstration  

## Testing

### Test 1: Basic Flow

```bash
# Terminal 1: Start server
python3 api_server.py

# Terminal 2: Run client
python3 api_client.py
```

### Test 2: Multiple Tasks

```bash
# Create multiple tasks
for i in {1..5}; do
  curl -X POST "http://localhost:8000/recaptcha/in" \
    -H "Content-Type: application/json" \
    -d '{"url": "https://cd.captchaaiplus.com/recaptcha-v3-2.php"}' &
done
```

### Test 3: Health Check

```bash
curl http://localhost:8000/health
```

## Production Considerations

1. **Task Storage**: Replace in-memory dict with Redis or database
2. **Authentication**: Add API keys or OAuth
3. **Rate Limiting**: Implement rate limiting middleware
4. **Logging**: Enhanced logging and monitoring
5. **Error Recovery**: Task retry mechanisms
6. **Scaling**: Multiple worker processes
7. **Security**: Input validation, CORS configuration

## Files Created

- `api_server.py`: FastAPI server with endpoints
- `api_client.py`: Client simulation script
- `API_README.md`: Detailed API documentation
- `start_api.sh`: Startup script
- `TASK2_README.md`: This file

## Integration with Task 1

The API uses the same components from Task 1:
- `StealthBrowserManager`: Browser automation
- `StealthCollector`: reCAPTCHA solving
- `ProxyManager`: Proxy rotation
- `RetryPolicy`: Error handling

This ensures consistency and reusability across both tasks.
