#!/bin/bash

# Start the reCAPTCHA v3 Solving API Server
# This script starts the server in the foreground so you can see logs

echo "=========================================="
echo "Starting reCAPTCHA v3 Solving API Server"
echo "=========================================="
echo ""
echo "Server will be available at: http://localhost:8000"
echo "API Documentation: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo "=========================================="
echo ""

cd "$(dirname "$0")"

# Check if FastAPI is installed
if ! python3 -c "import fastapi" 2>/dev/null; then
    echo "Installing dependencies..."
    pip3 install --user fastapi 'uvicorn[standard]' pydantic requests
fi

# Start the server
python3 api_server.py
