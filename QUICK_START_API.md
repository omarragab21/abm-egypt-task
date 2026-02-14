# Quick Start: API Server

## The Error

If you see:
```
Connection refused: [Errno 61] Connection refused
```

**The API server is not running!** You need to start it first.

## Solution: Start the API Server

### Option 1: Use the startup script (Recommended)

```bash
./run_api.sh
```

### Option 2: Run directly with Python

```bash
python3 api_server.py
```

### Option 3: Use uvicorn directly

```bash
uvicorn api_server:app --host 0.0.0.0 --port 8000
```

## Complete Workflow

### Terminal 1: Start API Server
```bash
cd /Users/omarragab/Projects/abm-egypt-task
python3 api_server.py
```

You should see:
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Terminal 2: Run Client
```bash
cd /Users/omarragab/Projects/abm-egypt-task
python3 api_client.py --url "https://cd.captchaaiplus.com/recaptcha-v3-2.php"
```

## Verify Server is Running

```bash
# Check health
curl http://localhost:8000/health

# Or open in browser
open http://localhost:8000/docs
```

## Troubleshooting

### Port 8000 already in use?
```bash
# Find what's using port 8000
lsof -i :8000

# Kill it
kill -9 <PID>

# Or use a different port
uvicorn api_server:app --host 0.0.0.0 --port 8001
```

### Dependencies not installed?
```bash
pip3 install --user fastapi 'uvicorn[standard]' pydantic requests
```

### Import errors?
```bash
# Check if modules can be imported
python3 -c "import api_server; print('OK')"
```

## Expected Output

**Server:**
```
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Stealth browser started
INFO:     API server ready
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

**Client:**
```
============================================================
reCAPTCHA v3 API - Customer Simulation
============================================================

[Step 1] Checking API health...
[+] API is healthy
    Browser ready: True
    Active tasks: 0

[Step 2] Creating reCAPTCHA solving task...
[*] Creating reCAPTCHA solving task for: https://cd.captchaaiplus.com/recaptcha-v3-2.php
[+] Task created: 550e8400-e29b-41d4-a716-446655440000
    Status: pending
    Message: Task created and processing started

[Step 3] Waiting for reCAPTCHA to be solved...
[*] Waiting for task 550e8400-e29b-41d4-a716-446655440000 to complete...
[+] Task completed successfully!
    Token: 0cAFcWeA4a-cAnZDQNoi6xemGIIW4OaruS_1PzTYEbIQZ...
    Score: N/A
    Duration: 12.45s

[Step 4] Using token to scrape target site...
[+] Token received: 0cAFcWeA4a-cAnZDQNoi6xemGIIW4OaruS_1PzTYEbIQZ...
[+] Token length: 2084 characters
[+] Score: N/A
[+] Success text: N/A

[*] Simulating site scraping with token...
    POST https://cd.captchaaiplus.com/recaptcha-v3-2.php
    Headers: {'X-Recaptcha-Token': '0cAFcWeA4a-cAnZDQNoi6xemGIIW4O...'}
    [Simulated] Site scraping successful!

============================================================
✓ Workflow completed successfully!
============================================================
```
