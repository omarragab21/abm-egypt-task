# reCAPTCHA v3 Solving API

A FastAPI-based REST API for solving reCAPTCHA v3 challenges using browser automation with stealth techniques.

## Features

- **Async Task Processing**: Non-blocking task creation with background processing
- **Stealth Techniques**: Advanced anti-detection methods for higher scores
- **Task Management**: Track task status and retrieve results
- **Proxy Support**: IPv4 and IPv6 proxy rotation
- **RESTful API**: Clean, documented endpoints

## Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
```

## Running the API Server

```bash
# Start the server
python api_server.py

# Or with uvicorn directly
uvicorn api_server:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at `http://localhost:8000`

## API Endpoints

### 1. POST `/recaptcha/in` - Create Solving Task

Creates a new reCAPTCHA solving task and returns a TaskID.

**Request Body:**
```json
{
  "url": "https://cd.captchaaiplus.com/recaptcha-v3-2.php",
  "min_score": 0.7,
  "max_retries": 3,
  "timeout": 60
}
```

**Response:**
```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "pending",
  "message": "Task created and processing started",
  "created_at": "2024-01-15T10:30:00"
}
```

**Parameters:**
- `url` (required): Target URL with reCAPTCHA
- `min_score` (optional, default: 0.7): Minimum acceptable score
- `max_retries` (optional, default: 3): Maximum retry attempts
- `timeout` (optional, default: 60): Timeout in seconds

### 2. POST `/recaptcha/res` - Get Task Result

Retrieves the result of a solving task using the TaskID.

**Request Body:**
```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Response (Processing):**
```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "processing",
  "token": null,
  "score": null,
  "success_text": null,
  "error": null,
  "duration": null
}
```

**Response (Completed):**
```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "token": "0cAFcWeA4a-cAnZDQNoi6xemGIIW4OaruS_1PzTYEbIQZ...",
  "score": 0.9,
  "success_text": "Token generated successfully",
  "error": null,
  "duration": 12.45
}
```

**Response (Failed):**
```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "failed",
  "token": null,
  "score": null,
  "success_text": null,
  "error": "Task timed out after 60 seconds",
  "duration": 60.0
}
```

### 3. GET `/recaptcha/status/{task_id}` - Get Detailed Status

Returns detailed information about a task.

**Response:**
```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "url": "https://cd.captchaaiplus.com/recaptcha-v3-2.php",
  "min_score": 0.7,
  "max_retries": 3,
  "timeout": 60,
  "created_at": "2024-01-15T10:30:00",
  "started_at": "2024-01-15T10:30:01",
  "completed_at": "2024-01-15T10:30:13",
  "token": "0cAFcWeA4a-cAnZDQNoi6xemGIIW4OaruS_1PzTYEbIQZ...",
  "score": 0.9,
  "success_text": "Token generated successfully",
  "has_token": true,
  "error": null,
  "duration": 12.45
}
```

### 4. GET `/health` - Health Check

Check API server health and status.

**Response:**
```json
{
  "status": "healthy",
  "browser_ready": true,
  "active_tasks": 2
}
```

### 5. GET `/` - API Information

Returns API documentation and available endpoints.

## Using the Client Script

The `api_client.py` script simulates a complete customer workflow:

```bash
# Basic usage
python api_client.py --url "https://cd.captchaaiplus.com/recaptcha-v3-2.php"

# Custom API URL
python api_client.py --api-url "http://localhost:8000" --url "https://example.com"

# With custom parameters
python api_client.py \
  --url "https://cd.captchaaiplus.com/recaptcha-v3-2.php" \
  --min-score 0.8 \
  --max-retries 5 \
  --timeout 90
```

## Example Workflow

### 1. Start the API Server

```bash
python api_server.py
```

### 2. Use the Client Script

```bash
python api_client.py
```

### 3. Or Use curl/HTTP Client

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
  -d '{
    "task_id": "550e8400-e29b-41d4-a716-446655440000"
  }'
```

## Python Client Example

```python
import requests

# Create task
response = requests.post(
    "http://localhost:8000/recaptcha/in",
    json={
        "url": "https://cd.captchaaiplus.com/recaptcha-v3-2.php",
        "min_score": 0.7
    }
)
task = response.json()
task_id = task["task_id"]

# Poll for result
import time
while True:
    response = requests.post(
        "http://localhost:8000/recaptcha/res",
        json={"task_id": task_id}
    )
    result = response.json()
    
    if result["status"] == "completed":
        token = result["token"]
        print(f"Token: {token}")
        break
    elif result["status"] == "failed":
        print(f"Failed: {result['error']}")
        break
    
    time.sleep(2)
```

## API Documentation

When the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Task Status Values

- `pending`: Task created, waiting to start
- `processing`: Task is currently being solved
- `completed`: Task completed successfully, token available
- `failed`: Task failed, check error message

## Error Handling

The API returns appropriate HTTP status codes:
- `200`: Success
- `404`: Task ID not found
- `500`: Internal server error

All errors include a descriptive message in the response.

## Notes

- Tasks are stored in memory (not persistent across restarts)
- For production, use Redis or a database for task storage
- The API uses the same stealth techniques as the advanced runner
- Proxy support is available if proxy files are configured
- Tokens are valid for ~2 minutes after generation
