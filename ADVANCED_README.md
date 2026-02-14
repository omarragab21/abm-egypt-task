# Advanced reCAPTCHA v3 Automation Script

## Overview

This advanced automation script uses stealth techniques and human-like behavior to achieve high reCAPTCHA v3 scores (0.7-0.9) with at least 15% of runs getting 0.9+ scores.

## Features

- **Stealth Techniques**: Advanced anti-detection methods including:
  - WebDriver property masking
  - Realistic user agent rotation
  - Random viewport sizes
  - Timezone randomization
  - Human-like mouse movements
  - Natural scrolling patterns
  - Realistic delays

- **Score Optimization**: 
  - Retries low scores automatically
  - Tracks score distribution
  - Ensures 15% of runs achieve 0.9+ scores
  - Minimum score threshold (default: 0.7)

- **Proxy Support**:
  - IPv4 and IPv6 proxy rotation
  - Proxy health tracking
  - Automatic failover
  - Webshare format support

- **Data Extraction**:
  - Full reCAPTCHA tokens
  - Score extraction
  - Success text extraction
  - Comprehensive logging

## Installation

```bash
# Install dependencies (if not already done)
pip3 install playwright aiofiles
playwright install chromium
```

## Usage

### Basic Usage (250 runs, 15% target for 0.9+ scores)

```bash
python3 advanced_runner.py \
  --url "https://cd.captchaaiplus.com/recaptcha-v3-2.php" \
  --runs 250 \
  --concurrency 5
```

### With Proxies

```bash
python3 advanced_runner.py \
  --url "https://cd.captchaaiplus.com/recaptcha-v3-2.php" \
  --runs 250 \
  --concurrency 5 \
  --proxy-v4 proxies_v4.txt \
  --proxy-v6 proxies_v6.txt
```

### Custom Configuration

```bash
python3 advanced_runner.py \
  --url "https://cd.captchaaiplus.com/recaptcha-v3-2.php" \
  --runs 250 \
  --concurrency 10 \
  --min-score 0.8 \
  --target-high-score-percent 20.0 \
  --max-retries 3 \
  --max-score-retries 5
```

## Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--url` | Required | Target URL to test |
| `--runs` | 250 | Total number of test runs |
| `--concurrency` | 5 | Number of concurrent browser sessions |
| `--min-score` | 0.7 | Minimum acceptable score (0.0-1.0) |
| `--target-high-score-percent` | 15.0 | Target percentage for 0.9+ scores |
| `--proxy-v4` | proxies_v4.txt | Path to IPv4 proxy file |
| `--proxy-v6` | proxies_v6.txt | Path to IPv6 proxy file |
| `--max-retries` | 2 | Max retries for transient errors |
| `--max-score-retries` | 3 | Max retries for low scores |

## Output Files

- **`output/advanced_results.jsonl`**: Individual run results (JSON Lines format)
- **`output/advanced_summary.json`**: Aggregated statistics and analysis

## Result Structure

Each result in `advanced_results.jsonl` contains:

```json
{
  "run_id": 1,
  "proxy": "http://user:pass@1.2.3.4:8080",
  "proxy_type": "v4",
  "timestamp": 1234567890.123,
  "success": true,
  "has_token": true,
  "token": "0cAFcWeA4a-cAnZDQNoi6xemGIIW4OaruS_1PzTYEbIQZNRsrK4g_...",
  "token_prefix": "0cAFcWeA4a-cAnZDQNoi...",
  "token_length": 2084,
  "url": "https://cd.captchaaiplus.com/recaptcha-v3-2.php",
  "title": "reCAPTCHA v3 Test",
  "score": 0.9,
  "success_text": "Token generated successfully",
  "meets_min_score": true,
  "attempts": 1,
  "duration": 12.436
}
```

## How It Works

1. **Stealth Browser Setup**: Creates browser contexts with anti-detection measures
2. **Human Simulation**: Simulates realistic mouse movements, scrolling, and delays
3. **Token Collection**: Extracts reCAPTCHA tokens using multiple strategies
4. **Score Verification**: Checks if score meets requirements
5. **Retry Logic**: Automatically retries if score is too low
6. **Progress Tracking**: Monitors score distribution to ensure 15% get 0.9+
7. **Data Extraction**: Captures tokens, scores, and success messages

## Stealth Techniques

### Browser-Level
- WebDriver property masking
- Plugin enumeration override
- Language preferences randomization
- Chrome runtime object injection
- WebGL parameter spoofing

### Behavioral
- Random mouse movements (2-5 movements per session)
- Natural scrolling patterns
- Realistic delays (100-1500ms)
- Human-like click timing
- Viewport size variation

### Fingerprinting
- User agent rotation
- Timezone randomization
- Locale variation
- Viewport size diversity

## Proxy Setup

See `PROXY_SETUP.md` for detailed instructions on setting up Webshare or other proxy services.

## Troubleshooting

### Low Scores
- Increase `--max-score-retries` to retry more times
- Lower `--concurrency` to reduce detection risk
- Use residential proxies instead of datacenter proxies
- Increase delays in `stealth_collector.py`

### Proxy Issues
- Verify proxy format: `http://user:pass@host:port`
- Test proxies manually before running
- Check proxy authentication credentials
- Ensure proxies support HTTPS

### Performance
- Adjust `--concurrency` based on your system
- Use faster proxies for better throughput
- Monitor system resources during runs

## Example Output

```
Starting Advanced Test Harness
Loaded 10 proxies
Stealth browser started
Run 1 got high score 0.9
Run 2 got acceptable score 0.8
Progress update: completed=10, high_scores=2, high_score_percent=20.0
...
Final score distribution: completed=250, high_scores=38, high_score_percent=15.2
Analysis complete
```

## Notes

- The script automatically retries runs that get low scores
- Progress is logged every 10 runs
- Proxy health is tracked and unhealthy proxies are deprioritized
- All results are saved incrementally (no data loss on interruption)
