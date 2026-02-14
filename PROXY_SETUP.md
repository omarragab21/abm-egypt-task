# Proxy Setup Guide for Advanced Runner

## Webshare Free Trial Setup

### Getting Webshare Proxies

1. **Sign up for Webshare Free Trial**
   - Go to https://www.webshare.io/
   - Sign up for a free account (usually includes 10 proxies)

2. **Get Your Proxy Credentials**
   - After signing up, go to your dashboard
   - Navigate to "Proxy List" or "My Proxies"
   - You'll see your proxy list with format: `host:port:username:password`

3. **Format for This Script**
   The script expects proxies in the format:
   ```
   http://username:password@host:port
   ```
   
   Example:
   ```
   http://user123:pass456@123.45.67.89:8080
   ```

### Creating Proxy Files

1. **IPv4 Proxies** (`proxies_v4.txt`)
   ```
   http://user:pass@1.2.3.4:8080
   http://user:pass@5.6.7.8:8080
   http://user:pass@9.10.11.12:8080
   ```

2. **IPv6 Proxies** (`proxies_v6.txt`)
   ```
   http://user:pass@[2001:0db8:85a3:0000:0000:8a2e:0370:7334]:8080
   http://user:pass@[2001:0db8:85a3:0000:0000:8a2e:0370:7335]:8080
   ```

### Converting Webshare Format

If Webshare gives you `host:port:username:password`, convert it to:
```
http://username:password@host:port
```

You can use this Python script to convert:

```python
# convert_proxies.py
with open('webshare_proxies.txt', 'r') as f_in:
    with open('proxies_v4.txt', 'w') as f_out:
        for line in f_in:
            line = line.strip()
            if line:
                parts = line.split(':')
                if len(parts) == 4:
                    host, port, user, pwd = parts
                    f_out.write(f"http://{user}:{pwd}@{host}:{port}\n")
```

### Testing Proxies

Before running the full test, verify your proxies work:

```bash
# Test a single proxy
curl -x http://user:pass@host:port https://httpbin.org/ip
```

### Running Without Proxies

If you don't have proxies yet, the script will work without them (using direct connection):

```bash
python3 advanced_runner.py --url "https://cd.captchaaiplus.com/recaptcha-v3-2.php" --runs 10
```

The script will automatically use direct connections if proxy files are not found.
