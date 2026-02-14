# Quick Start Guide - Advanced reCAPTCHA Automation

## Prerequisites

1. **Install Dependencies**
   ```bash
   pip3 install playwright aiofiles
   python3 -m playwright install chromium
   ```

2. **Optional: Set Up Proxies** (See `PROXY_SETUP.md`)
   - Create `proxies_v4.txt` with IPv4 proxies
   - Create `proxies_v6.txt` with IPv6 proxies
   - Format: `http://username:password@host:port`

## Run the Advanced Script

### Test Run (10 runs)
```bash
python3 advanced_runner.py \
  --url "https://cd.captchaaiplus.com/recaptcha-v3-2.php" \
  --runs 10 \
  --concurrency 2
```

### Full Run (250 runs, 15% target for 0.9+ scores)
```bash
python3 advanced_runner.py \
  --url "https://cd.captchaaiplus.com/recaptchaaiplus.com/recaptcha-v3-2.php" \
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

## What the Script Does

1. **Opens the page** with stealth techniques
2. **Simulates human behavior** (mouse movements, scrolling, delays)
3. **Clicks the "Run reCAPTCHA v3 test" button**
4. **Extracts the token** from the page
5. **Retries if needed** to get better scores
6. **Saves results** to `output/advanced_results.jsonl`
7. **Generates summary** in `output/advanced_summary.json`

## Expected Output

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
Done.
```

## Check Results

```bash
# View summary
cat output/advanced_summary.json

# View individual results
tail -f output/advanced_results.jsonl
```

## Troubleshooting

**No proxies?** The script works without proxies (uses direct connection).

**Low scores?** Try:
- Lower concurrency: `--concurrency 2`
- More retries: `--max-score-retries 5`
- Better proxies (residential > datacenter)

**Errors?** Check:
- Internet connection
- Proxy credentials
- Browser installation: `playwright install chromium`
