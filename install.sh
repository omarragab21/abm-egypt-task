#!/bin/bash

# Installation script for reCAPTCHA v3 Test Harness

echo "Installing Python dependencies..."

# Install Python packages
pip3 install playwright aiofiles

# Install Playwright browsers
echo "Installing Playwright browsers..."
playwright install chromium

echo "Installation complete!"
echo ""
echo "You can now run the script with:"
echo "python3 runner.py --url 'https://cd.captchaaiplus.com/recaptcha-v3-2.php' --runs 5 --concurrency 2"
