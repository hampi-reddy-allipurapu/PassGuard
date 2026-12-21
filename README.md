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
- Caches validated HIBP prefix responses locally using SQLite to reduce repeated API requests.
- Uses the five-character hash prefix as the cache key; passwords and complete hashes are not stored in the cache.

**Privacy note:** The original password and complete hash are never sent to the HIBP API. SHA-1 is used only for the HIBP range-query protocol, not for password storage.

### Interactive Session Mode
- Analyze multiple passwords in one session without restarting the program.
- Secure password input using `getpass`.
- Type `exit` to quit the session.
- Handles empty password input gracefully.

## Technologies

- Python
- Regular Expressions
- Requests
- hashlib
- SQLite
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

Run PassGuard:

```bash
python3 passguard.py
```

Enter a password when prompted. After each analysis, you can enter another password or type `exit` to quit.

## Run Tests

```bash
pytest -v
```

**Test Results: 28 tests passed.**

Tests include:
- Password analysis and strength evaluation.
- Breach detection with mocked API responses.
- Timeout and network-error handling.
- Cache reuse and separate prefix caching.
- Invalid API response handling.
- Interactive session exit, multiple-password analysis, and empty input handling.

## Disclaimer

Password strength and guessing-time estimates are theoretical and depend on assumptions about attacker capabilities and guessing rates. A password not found in the breach database is not guaranteed to be secure.

## Author

Hampi Reddy Allipurapu

GitHub: https://github.com/hampi-reddy-allipurapu/PassGuard

## Demonstration Videos

[Watch PassGuard Demo](https://youtube.com/shorts/KMvcTWI3ERM?feature=share)

### Week 3 Demonstration – Password Breach Detection

This video demonstrates PassGuard's privacy-preserving password breach detection using the Have I Been Pwned (HIBP) Range API and k-anonymity.

**Features demonstrated:**
- SHA-1 password hashing.
- Sending only the first five characters of the hash to the HIBP API.
- Local hash suffix comparison.
- SQLite caching to reduce repeated API requests.
- Graceful network-error and timeout handling.
- Interactive password analysis session.

**Testing:** 28 automated tests passed.

🎥 [Watch PassGuard Week 3 Demonstration](https://youtube.com/shorts/KMvcTWI3ERM?si=gTu7EOEyK9FarvAW)

**Technologies:** Python, hashlib, Requests, SQLite, pytest, HIBP API.

## LinkedIn Updates

[Original Internship Post](https://www.linkedin.com/posts/hampi-reddy-allipurapu-765580395_skillme-cybersecurityinternship-cybersecurity-ugcPost-7538637060685991937-GBja/)

[PassGuard Week 2 Update – Screenshots](https://www.linkedin.com/posts/hampi-reddy-allipurapu-765580395_passguard-week-2-update-skillme-cybersecurity-ugcPost-7538653295909924864-NkXs/)
