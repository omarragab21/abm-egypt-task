# Setup Instructions

## Install Dependencies

### Option 1: Using pip (Recommended)
```bash
pip install playwright aiofiles
```

Or if you need to use pip3:
```bash
pip3 install playwright aiofiles
```

### Option 2: Using requirements.txt
```bash
pip install -r requirements.txt
```

### Option 3: Using Virtual Environment (Best Practice)
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# OR
venv\Scripts\activate  # On Windows

# Install dependencies
pip install -r requirements.txt
```

## Install Playwright Browsers

After installing playwright, you need to install the browser binaries:

```bash
playwright install chromium
```

Or install all browsers:
```bash
playwright install
```

## Verify Installation

Test that everything is installed correctly:
```bash
python runner.py --url "https://cd.captchaaiplus.com/recaptcha-v3-2.php" --runs 1
```

## Troubleshooting

### Permission Errors
If you get permission errors, try:
- Using `--user` flag: `pip install --user playwright aiofiles`
- Using `sudo` (macOS/Linux): `sudo pip install playwright aiofiles`
- Creating a virtual environment (recommended)

### Module Not Found
If you still get `ModuleNotFoundError`:
1. Make sure you're using the correct Python interpreter
2. Check if packages are installed: `pip list | grep playwright`
3. Try reinstalling: `pip uninstall playwright && pip install playwright`
