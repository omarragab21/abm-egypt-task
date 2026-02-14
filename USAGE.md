# Usage Guide for reCAPTCHA v3 Scraper

## Target Website
https://cd.captchaaiplus.com/recaptcha-v3-2.php

## How to Run

### Basic Usage (No Proxies)
```bash
python runner.py --url "https://cd.captchaaiplus.com/recaptcha-v3-2.php" --runs 5 --concurrency 2
```

### With Proxies
```bash
# Create proxy files (optional)
# proxies_v4.txt - one proxy per line (format: http://user:pass@host:port)
# proxies_v6.txt - IPv6 proxies (optional)

python runner.py \
  --url "https://cd.captchaaiplus.com/recaptcha-v3-2.php" \
  --runs 10 \
  --concurrency 3 \
  --proxy-v4 proxies_v4.txt \
  --proxy-v6 proxies_v6.txt
```

## Parameters

- `--url`: Target URL (required)
- `--runs`: Number of test runs to execute (default: 1)
- `--concurrency`: Number of concurrent browser sessions (default: 1)
- `--proxy-v4`: Path to IPv4 proxy file (default: proxies_v4.txt)
- `--proxy-v6`: Path to IPv6 proxy file (default: proxies_v6.txt)

## Output

Results are saved to:
- `output/results.jsonl` - Individual run results (JSON Lines format)
- `output/summary.json` - Aggregated statistics

## Example Output Structure

Each result in `results.jsonl` contains:
```json
{
  "run_id": 1,
  "proxy": "http://proxy.example.com:8080",
  "proxy_type": "v4",
  "timestamp": 1234567890.123,
  "success": true,
  "has_token": true,
  "token": "03AGdBq24...",
  "token_prefix": "03AGdBq24...",
  "token_length": 200,
  "url": "https://cd.captchaaiplus.com/recaptcha-v3-2.php",
  "title": "reCAPTCHA v3 Test",
  "score": 0.9,
  "duration": 5.234
}
```

## How It Works

1. **Navigation**: Opens the target URL in a headless browser
2. **Button Click**: Clicks the "Run reCAPTCHA v3 test" button
3. **Token Extraction**: Waits for and extracts the reCAPTCHA token from the page
4. **Data Collection**: Captures token, score (if available), and metadata
5. **Retry Logic**: Automatically retries on transient failures
6. **Analysis**: Generates summary statistics after all runs complete
