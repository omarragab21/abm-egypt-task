#!/bin/bash

# Start the reCAPTCHA v3 Solving API Server

echo "Starting reCAPTCHA v3 Solving API..."
echo ""

# Check if dependencies are installed
if ! python3 -c "import fastapi" 2>/dev/null; then
    echo "Installing dependencies..."
    pip3 install --user fastapi uvicorn[standard] pydantic requests
fi

# Start the server
echo "Starting API server on http://localhost:8000"
echo "API Documentation: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop"
echo ""

python3 api_server.py
