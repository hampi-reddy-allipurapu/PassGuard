# PassGuard – Password Security Analysis Tool

PassGuard is a Python-based password security analysis tool that evaluates password strength, identifies common security weaknesses, and checks whether a password appears in known data breaches using a privacy-preserving approach.

## Features

### Password Strength Analysis
- Password length and character diversity checks.
- Entropy estimation.
- Common-password detection.
- Keyboard sequence, repeated-character, and year-pattern detection.
- Password strength scoring with risk penalties.
- Theoretical password guessing-time estimation.
- Security recommendations.

### Privacy-Preserving Breach Detection
- Checks passwords against the Have I Been Pwned (HIBP) database.
- Uses the k-anonymity model to protect password privacy.
- Calculates a SHA-1 hash locally.
- Sends only the first five characters of the hash to the HIBP API.
- Compares the returned hash suffixes locally.
- Handles network errors and request timeouts gracefully.

- Caches validated HIBP prefix responses locally to reduce repeated API requests.
- Uses an in-memory cache keyed by the five-character hash prefix; no passwords or complete hashes are cached.

**Privacy note:** The original password and complete hash are never sent to the HIBP API. SHA-1 is used only for the HIBP range-query protocol, not for password storage.

## Technologies

- Python
- Regular Expressions
- Requests
- hashlib
- Have I Been Pwned API
- pytest

## Installation

Clone the repository:

```bash
git clone https://github.com/hampi-reddy-allipurapu/PassGuard.git
cd PassGuard
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

```bash
python3 passguard.py
```

## Run Tests

```bash
pytest -v
```

**Test Results:** 25 tests passed.

Tests include password analysis, breach detection, mocked API responses, timeout handling, network-error handling, cache reuse, separate prefix caching, and invalid-response handling.

## Disclaimer

Password strength and guessing-time estimates are theoretical and depend on assumptions about attacker capabilities and guessing rates. A password not found in the breach database is not guaranteed to be secure.

## Author

Hampi Reddy Allipurapu
GitHub: https://github.com/hampi-reddy-allipurapu/PassGuard

**Note**: If the demo video above doesn't play or open, you can watch the same demonstration here:

### Demonstration Video
[Watch PassGuard Demo](https://youtu.be/YuUFg2lWPeo)

### LinkedIn Updates
[Original Internship Post](https://www.linkedin.com/posts/hampi-reddy-allipurapu-765580395_skillme-cybersecurityinternship-cybersecurity-ugcPost-7538637060685991937-GBja/)

[PassGuard Week 2 Update-screenshots](https://www.linkedin.com/posts/hampi-reddy-allipurapu-765580395_passguard-week-2-update-skillme-cybersecurity-ugcPost-7538653295909924864-NkXs/)

### Week 3 Demonstration – Password Breach Detection

[Watch PassGuard Week 3 Demo](https://youtube.com/shorts/AfH1N6nFJAg?feature=share)
