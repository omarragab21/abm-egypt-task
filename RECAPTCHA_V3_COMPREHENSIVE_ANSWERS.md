# Comprehensive Answers: reCAPTCHA v3 Score Improvement & Types

## Q1: How to Improve or Lower reCAPTCHA v3 Scores

### Understanding Score Ranges
- **0.9 - 1.0**: Very likely human (high confidence)
- **0.7 - 0.9**: Likely human (good confidence)
- **0.5 - 0.7**: Suspicious (moderate risk)
- **0.3 - 0.5**: Likely bot (high risk)
- **0.0 - 0.3**: Very likely bot (very high risk)

### Parameters That Improve Scores (Higher Scores)

#### 1. **Behavioral Parameters**

| Parameter | Description | Implementation |
|-----------|-------------|----------------|
| **Mouse Movement Patterns** | Natural cursor trajectory with acceleration/deceleration | Use Bezier curves, random pauses, variable speeds |
| **Click Timing** | Realistic delays between actions | 100-500ms delays, not instant clicks |
| **Scroll Behavior** | Human-like scrolling patterns | Gradual scrolling with pauses, not instant jumps |
| **Dwell Time** | Time spent on page before action | 2-5 seconds minimum before interacting |
| **Interaction Sequence** | Natural flow of actions | Click → wait → scroll → wait → click |

#### 2. **Browser Environment Parameters**

| Parameter | Description | Implementation |
|-----------|-------------|----------------|
| **User-Agent** | Realistic browser signature | Rotate between Chrome, Firefox, Safari versions |
| **Viewport Size** | Screen resolution | Use common resolutions (1920x1080, 1366x768, etc.) |
| **Timezone** | Geographic location indicator | Match timezone to IP location |
| **Language/Locale** | Browser language settings | Set to match user's region |
| **WebDriver Property** | Automation detection flag | Mask `navigator.webdriver` = undefined |
| **Plugins** | Browser plugin enumeration | Inject realistic plugin list |
| **Canvas Fingerprint** | WebGL/Canvas rendering | Spoof GPU renderer information |

#### 3. **Network Parameters**

| Parameter | Description | Implementation |
|-----------|-------------|----------------|
| **IP Reputation** | IP address quality | Use residential proxies, not datacenter |
| **IP Consistency** | Same IP for session | Don't switch IPs mid-session |
| **Referer Headers** | Navigation flow | Include realistic referer chain |
| **Request Timing** | Network request patterns | Add realistic delays between requests |

#### 4. **Interaction History Parameters**

| Parameter | Description | Implementation |
|-----------|-------------|----------------|
| **Session Duration** | Time spent on site | Maintain sessions for 5+ minutes |
| **Page Views** | Multiple page visits | Navigate through 2-3 pages before action |
| **Action Context** | reCAPTCHA action names | Use specific actions ('login', 'checkout', 'submit') |
| **Token Freshness** | Token generation timing | Generate token just before submission (not on page load) |

#### 5. **Stealth Parameters (Our Implementation)**

| Parameter | Description | Implementation in Script |
|-----------|-------------|-------------------------|
| **WebDriver Masking** | Hide automation detection | `navigator.webdriver = undefined` |
| **Plugin Enumeration** | Fake plugin list | Inject realistic plugins array |
| **Chrome Runtime** | Browser runtime object | Inject `window.chrome.runtime` |
| **WebGL Spoofing** | GPU renderer info | Override `getParameter()` for WebGL |
| **Permissions API** | Browser permissions | Override `permissions.query()` |

### Parameters That Lower Scores (Bot Detection)

#### Negative Indicators:
1. **Instant Actions**: No delays between clicks/actions
2. **Linear Mouse Movement**: Perfectly straight cursor paths
3. **Headless Browser Detection**: `navigator.webdriver = true`
4. **Datacenter IPs**: Low-reputation proxy IPs
5. **Rapid Automation**: Multiple actions in <100ms
6. **Missing Browser Properties**: Incomplete browser fingerprint
7. **Suspicious Timing**: Actions at exact intervals
8. **No Interaction History**: First-time visitor with immediate action

### Implementation in Our Script

Our `stealth_collector.py` implements these parameters:

```python
# Human-like delays
await self._human_delay(100, 500)  # Random delays

# Mouse movements
await self._human_mouse_move(page)  # Natural cursor paths

# Scrolling
await self._human_scroll(page)  # Gradual scrolling

# Timing
await page.wait_for_timeout(random.randint(2000, 4000))  # Dwell time
```

Our `stealth_browser.py` implements:

```python
# User agent rotation
user_agent = self._get_random_user_agent()

# Viewport randomization
viewport = self._get_random_viewport()

# Timezone variation
timezone = self._get_random_timezone()

# WebDriver masking
Object.defineProperty(navigator, 'webdriver', { get: () => undefined })
```

---

## Q2: reCAPTCHA v3 Types, Differences & Solutions

### Types of reCAPTCHA v3

There are **two main types** of reCAPTCHA v3:

1. **reCAPTCHA v3 Standard** (Free)
2. **reCAPTCHA v3 Enterprise** (Paid)

### Detailed Comparison

| Feature | Standard v3 | Enterprise v3 |
|---------|-------------|---------------|
| **Cost** | Free (up to 1M calls/month) | Paid (after 1M calls, typically $1-2 per 1000 calls) |
| **Score Granularity** | Basic score (0.0 - 1.0) | Detailed score + reason codes |
| **Reason Codes** | Not available | Available (e.g., `automation`, `unexpected_environment`, `profile_match`) |
| **Protection Types** | General abuse protection | Granular protection (ATO, credential stuffing, card fraud) |
| **Score Tuning** | Limited (global threshold) | Custom risk models per action |
| **Token Encryption** | Standard token | Optional encrypted tokens |
| **API Endpoint** | `https://www.google.com/recaptcha/api/siteverify` | Google Cloud API |
| **Customization** | Minimal | Advanced (per-action thresholds, exemptions) |
| **Analytics** | Basic | Advanced analytics dashboard |
| **Support** | Community/forums | Enterprise support |

### Parameter-Issue-Solution Reports

#### **Standard reCAPTCHA v3**

##### Issue 1: Sudden Global Score Drop
**Parameter**: Global score threshold  
**Symptoms**: All users suddenly getting scores < 0.5  
**Root Causes**:
- Site-wide JavaScript changes
- New framework loading patterns
- Changed script loading order
- Network infrastructure changes

**Solutions**:
1. **Verify Script Loading Order**
   ```html
   <!-- Correct order -->
   <script src="https://www.google.com/recaptcha/api.js?render=SITE_KEY"></script>
   <script>
     grecaptcha.ready(function() {
       // Your code here
     });
   </script>
   ```

2. **Check for Framework Changes**
   - Review recent deployments
   - Test with different JS frameworks
   - Verify no conflicting scripts

3. **Gradual Rollback**
   - Revert recent changes
   - Monitor score recovery
   - Implement changes incrementally

##### Issue 2: Legitimate Users Getting Low Scores
**Parameter**: Score threshold (typically 0.5)  
**Symptoms**: Real users blocked with scores 0.3-0.5  
**Root Causes**:
- VPN users
- Mobile users on cellular
- Users in specific regions
- New users without history

**Solutions**:
1. **Implement Score Ranges**
   ```javascript
   // Don't hard-block low scores
   if (score >= 0.7) {
     // Allow immediately
   } else if (score >= 0.5) {
     // Allow with additional verification (2FA, email)
   } else if (score >= 0.3) {
     // Require 2FA or email verification
   } else {
     // Block or require manual review
   }
   ```

2. **Train the Model**
   - Send legitimate traffic to standard pages
   - Allow low-score users to complete actions
   - Google learns from your traffic patterns

3. **Use Action-Specific Thresholds**
   ```javascript
   // Different thresholds for different actions
   grecaptcha.execute('SITE_KEY', {action: 'login'})  // Stricter
   grecaptcha.execute('SITE_KEY', {action: 'homepage'})  // More lenient
   ```

##### Issue 3: Token Expiration Errors
**Parameter**: `challenge_ts` (timestamp)  
**Symptoms**: "timeout-or-duplicate" errors  
**Root Causes**:
- Token generated on page load
- Token reused across requests
- Token older than 2 minutes

**Solutions**:
1. **Generate Token Just Before Submission**
   ```javascript
   // ❌ Wrong: Generate on page load
   grecaptcha.execute('SITE_KEY', {action: 'submit'});
   
   // ✅ Correct: Generate on form submit
   form.addEventListener('submit', async (e) => {
     e.preventDefault();
     const token = await grecaptcha.execute('SITE_KEY', {action: 'submit'});
     // Submit form with token
   });
   ```

2. **One-Time Token Usage**
   - Verify token immediately after generation
   - Don't reuse tokens
   - Generate new token for each submission

#### **Enterprise reCAPTCHA v3**

##### Issue 1: High Friction for Specific User Segments
**Parameter**: Reason codes (`LOW_CONFIDENCE_SCORE`, `AUTOMATION`, etc.)  
**Symptoms**: Legitimate users in specific regions/devices getting blocked  
**Root Causes**:
- Overly strict custom risk models
- Regional bias in training data
- Device-specific detection issues

**Solutions**:
1. **Use Reason Codes for Exemptions**
   ```python
   # Server-side verification response
   {
     "success": false,
     "score": 0.4,
     "reason-codes": ["LOW_CONFIDENCE_SCORE", "UNEXPECTED_ENVIRONMENT"]
   }
   
   # Custom exemption logic
   if "LOW_CONFIDENCE_SCORE" in reason_codes and score >= 0.4:
       # Allow with 2FA
       require_2fa()
   elif "UNEXPECTED_ENVIRONMENT" in reason_codes:
       # Allow if from known device
       check_device_fingerprint()
   ```

2. **Per-Action Risk Models**
   - Configure different thresholds per action
   - Use Enterprise dashboard to tune models
   - Create exemption policies for specific reason codes

3. **Alternative Verification**
   - SMS verification for low scores
   - Email verification
   - Device fingerprinting
   - Behavioral biometrics

##### Issue 2: Encrypted Token Issues
**Parameter**: Token encryption  
**Symptoms**: Token verification failures  
**Root Causes**:
- Incorrect encryption key
- Token format mismatch
- Decryption errors

**Solutions**:
1. **Verify Encryption Configuration**
   ```python
   # Ensure encryption key matches
   encrypted_token = grecaptcha.enterprise.executeEncrypted(
       'SITE_KEY',
       encryption_key,
       {action: 'submit'}
   )
   ```

2. **Fallback to Standard Tokens**
   - Use standard tokens if encryption fails
   - Implement retry logic
   - Log encryption errors for debugging

##### Issue 3: Custom Risk Model Tuning
**Parameter**: Custom risk models per action  
**Symptoms**: Inconsistent blocking across actions  
**Root Causes**:
- Poorly configured risk models
- Mismatched action names
- Incorrect threshold settings

**Solutions**:
1. **Action Name Consistency**
   ```javascript
   // Frontend
   grecaptcha.execute('SITE_KEY', {action: 'checkout'})
   
   // Backend - must match exactly
   verify_token(token, expected_action='checkout')
   ```

2. **Gradual Threshold Adjustment**
   - Start with lenient thresholds
   - Monitor false positive rates
   - Adjust incrementally
   - Use A/B testing

3. **Analytics Dashboard**
   - Monitor score distributions per action
   - Track reason code frequencies
   - Adjust models based on data

---

## Two Ways to Inject/Execute reCAPTCHA Tokens

### Method 1: Automatic Button Binding (Easiest)

**Mechanism**: HTML attributes automatically handle token generation and callback.

**Implementation**:
```html
<!-- Load reCAPTCHA API -->
<script src="https://www.google.com/recaptcha/api.js"></script>

<!-- Button with automatic binding -->
<button class="g-recaptcha" 
        data-sitekey="YOUR_SITE_KEY" 
        data-callback="onSubmit" 
        data-action="submit">
  Submit Form
</button>

<script>
function onSubmit(token) {
  // Token is automatically passed to this callback
  document.getElementById('recaptcha-response').value = token;
  document.getElementById('my-form').submit();
}
</script>
```

**How It Works**:
1. User clicks button
2. reCAPTCHA automatically executes
3. Token generated
4. `data-callback` function called with token
5. Form submitted

**Pros**:
- Simple implementation
- Works with standard HTML forms
- No JavaScript required for basic use
- Automatic error handling

**Cons**:
- Less control over timing
- Requires page reload on failure
- Limited customization
- Not ideal for automation

**Use Case**: Simple forms, traditional web applications

---

### Method 2: Programmatic Execution (More Control)

**Mechanism**: JavaScript API allows manual control over when and how reCAPTCHA executes.

**Implementation**:
```html
<!-- Load reCAPTCHA API with render parameter -->
<script src="https://www.google.com/recaptcha/api.js?render=YOUR_SITE_KEY"></script>

<script>
grecaptcha.ready(function() {
  // Method 2a: Direct execution
  grecaptcha.execute('YOUR_SITE_KEY', {action: 'submit'})
    .then(function(token) {
      // Use token immediately
      document.getElementById('recaptcha-response').value = token;
    });
  
  // Method 2b: Execute on form submit
  document.getElementById('my-form').addEventListener('submit', function(e) {
    e.preventDefault();
    
    grecaptcha.execute('YOUR_SITE_KEY', {action: 'submit'})
      .then(function(token) {
        // Add token to form
        const input = document.createElement('input');
        input.type = 'hidden';
        input.name = 'g-recaptcha-response';
        input.value = token;
        this.appendChild(input);
        
        // Submit form
        this.submit();
      }.bind(this));
  });
});
</script>
```

**Advanced: Async/Await Pattern**:
```javascript
async function submitForm() {
  try {
    // Execute reCAPTCHA
    const token = await grecaptcha.execute('YOUR_SITE_KEY', {
      action: 'submit'
    });
    
    // Send token to server
    const response = await fetch('/api/submit', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        formData: getFormData(),
        recaptchaToken: token
      })
    });
    
    const result = await response.json();
    if (result.success) {
      // Handle success
    }
  } catch (error) {
    // Handle error
    console.error('reCAPTCHA error:', error);
  }
}
```

**How It Works**:
1. `grecaptcha.ready()` ensures API is loaded
2. `grecaptcha.execute()` generates token
3. Returns Promise with token
4. Token used in form submission or API call

**Pros**:
- Full control over timing
- Works with AJAX/Fetch
- No page reload required
- Better for automation
- Can retry on failure
- Supports async/await

**Cons**:
- More complex implementation
- Requires JavaScript
- Must handle errors manually

**Use Case**: Modern web apps, SPAs, automation scripts, AJAX forms

---

### Comparison Table

| Aspect | Automatic Button Binding | Programmatic Execution |
|--------|-------------------------|------------------------|
| **Complexity** | Low | Medium-High |
| **Control** | Limited | Full control |
| **Timing** | On button click | Any time |
| **AJAX Support** | Limited | Full support |
| **Error Handling** | Automatic | Manual |
| **Automation** | Difficult | Easy |
| **Page Reload** | Usually required | Not required |
| **Retry Logic** | Limited | Full support |

---

### Our Implementation (Programmatic)

In our automation script, we use **Method 2 (Programmatic)** because:

1. **Full Control**: We can execute reCAPTCHA at the exact right moment
2. **No Page Reload**: Works seamlessly with automation
3. **Error Handling**: We can retry on failure
4. **Timing**: We generate tokens just before submission
5. **Integration**: Works with our stealth techniques

**Example from our script**:
```python
# We click the button (which triggers reCAPTCHA)
await button.click()

# Wait for token to appear
await page.wait_for_timeout(3000)

# Extract token from DOM
token = await page.evaluate("""
    () => {
        if (window.grecaptcha && window.grecaptcha.getResponse) {
            return window.grecaptcha.getResponse();
        }
        // Fallback: extract from textarea
        const textarea = document.querySelector('textarea[name="g-recaptcha-response"]');
        return textarea ? textarea.value : null;
    }
""")
```

---

## Summary

### Score Improvement Parameters:
1. **Behavioral**: Mouse movements, delays, scrolling, dwell time
2. **Browser**: User-agent, viewport, timezone, WebDriver masking
3. **Network**: IP reputation, referer headers, request timing
4. **History**: Session duration, page views, action context
5. **Stealth**: Automation detection masking

### reCAPTCHA v3 Types:
- **Standard**: Free, basic scores, limited tuning
- **Enterprise**: Paid, reason codes, custom models, encrypted tokens

### Token Injection Methods:
1. **Automatic Button Binding**: Simple, HTML-based, limited control
2. **Programmatic Execution**: Complex, JavaScript-based, full control (recommended for automation)
