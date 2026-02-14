# reCAPTCHA v3: Technical Analysis & Integration Guide

## Q1: Factors Influencing v3 Scores & key Verification Parameters

### Ethical Scoring Factors
reCAPTCHA v3 returns a score (0.0 to 1.0) indicating the likelihood that an interaction is legitimate. This system relies on behavioral analysis rather than simple challenges. Key legitimate (ethical) factors influencing this score include:

1.  **Interaction History**: The user's previous interactions with the site and other Google properties (if signed in). A long history of human-like behavior improves scores.
2.  **Mouse & Touch Movements**: Natural distinctness in cursor trajectory, acceleration, and click timing versus programmatic/linear movements.
3.  **Environment Consistency**:
    *   **User-Agent**: Valid, non-headless browser signatures.
    *   **IP Address**: Reputation of the IP (residential vs. data center/proxy).
4.  **Site Navigation**: How the user arrived at the page (Referer headers) and their navigation flow within the site.
5.  **Timing**: Realistic time gaps between page load, interaction, and form submission.

### Key Verification Parameters
When the token is verified server-side (`siteverify`), the response includes:

*   **`score`**: The risk analysis score (0.0 - 1.0).
*   **`action`**: The action name specified during client-side execution (e.g., 'login', 'checkout'). Crucial for preventing token reuse across different site contexts.
*   **`challenge_ts`**: Timestamp of the challenge load. Helps in detecting replay attacks or expired tokens.
*   **`hostname`**: The hostname where the token was generated. prevents token harvesting on malicious sites for use on valid sites.
*   **`error-codes`**: Specific errors if validation fails (e.g., `invalid-input-secret`, `timeout-or-duplicate`).

### Integration Issue & Solution Table

| Parameter | Common Issue | Solution |
| :--- | :--- | :--- |
| **Score** | Legitimate users getting low scores (< 0.5) | **Threshold Tuning**: Do not hard-block low scores immediately. Use 2FA or email verification as a fallback for the 0.3-0.5 range. Train the model by sending traffic to standard pages. |
| **Action** | Action Mismatch (e.g. token generated for 'home' used on 'login') | **Strict Mapping**: Ensure the Frontend `grecaptcha.execute('login')` string exactly matches the Backend expectation. Segregate tokens by use-case. |
| **Hostname** | "hostname-mismatch" on staging/dev environments | **Environment Checks**: Whitelist dev domains in the admin console or verify `hostname` dynamically in backend logic (allow `localhost` only in dev mode). |
| **Challenge_ts** | "timeout-or-duplicate" errors | **Freshness**: The token is valid for ~2 minutes. Ensure `execute()` is called *just before* the user submits the form, not on page load, to prevent expiration. |
| **Error-Codes** | `missing-input-secret` | **Config review**: Ensure the Secret Key is securely stored (env vars) and not committed to source code or confused with the Site Key. |

---

## Q2: reCAPTCHA Types & Token Transmission

### Standard v3 vs. Enterprise
| Feature | Standard v3 | Enterprise |
| :--- | :--- | :--- |
| **Cost** | Free (up to 1M calls/month) | Paid (after 1M calls, typically). |
| **Granularity** | Basic score (0.0 - 1.0) | Detailed reason codes (e.g., `automation`, `unexpected_environment`, `profile_match`). |
| **Protection** | General abuse protection. | Granular protection (ATO, credential stuffing, card fraud). |
| **Tuning** | Limited. | Custom risk models, granular score tuning per action. |
| **Encryption** | Standard token. | Can use encrypted tokens for higher security. |

### Parameter-Issue-Solution (Type-Specific)

**Standard v3**
*   **Issue**: Sudden drop in global scores.
*   **Solution**: Check for site-wide changes (new JS framework loading styles) that might look robotic. Re-verify implementation of script loading order.

**Enterprise**
*   **Issue**: High friction for specific legitimate user segments.
*   **Solution**: Use "Reason Codes" returned by the API to identify *why* they failed (e.g., `LOW_CONFIDENCE_SCORE`). create specific exemption policies or alternative verification (SMS) for that specific reason code.

### Legitimate Token Transmission Methods

**1. Hidden Form Field (Synchronous Submission)**
*   **Mechanism**: A hidden input `<input type="hidden" name="g-recaptcha-response">` is injected into the DOM.
*   **Flow**: JavaScript calls `execute()`. On promise resolution, the token is written to the value of the hidden input. Then, `form.submit()` is called.
*   **Pros**: Works with standard HTML forms without AJAX.
*   **Cons**: Requires page reload on failure; slightly more complex timing (must wait for token before submit).

**2. AJAX / Fetch (Header or Body)**
*   **Mechanism**: The token is sent as part of a JSON payload or a custom HTTP header (e.g., `X-Recaptcha-Token`) in an asynchronous request.
*   **Flow**: `await grecaptcha.execute(...)` -> Get token -> `fetch('/api/login', { body: JSON.stringify({ token: token, ... }) })`.
*   **Pros**: Cleaner UX (no reload), allows easy retry logic if token fails or expires, separates UI from logic.
*   **Cons**: Requires JavaScript-enabled clients (standard for modern web apps).

### Server-Side Verification Note
Regardless of the transmission method, the **server must never trust the client's claim of success**. The server must take the received token and make a backend-to-backend POST request to `https://www.google.com/recaptcha/api/siteverify` (Standard) or the generic Google Cloud API (Enterprise) to obtain the authoritative score and validity.
