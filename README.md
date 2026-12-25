# PassGuard – Password Security Analysis & Secure Passphrase Generator

## 🌐 Live Demo

**PassGuard is deployed and available online!**

🔗 **Live Application:** https://passguard-cznu.onrender.com/

💻 **GitHub Repository:** https://github.com/hampi-reddy-allipurapu/PassGuard

Explore the password strength analyser, breach detection feature and secure passphrase generator through the live web application.


PassGuard is a Python-based cybersecurity project that evaluates password strength, identifies security weaknesses, checks passwords against known data breaches using a privacy-preserving approach, and generates secure Diceware passphrases.

The project combines password security analysis, privacy-preserving breach detection, secure random passphrase generation, and an interactive Flask web interface.

## Features

### 1. Password Strength Analysis
- Password length and character diversity checks.
- Entropy estimation.
- Common-password detection.
- Keyboard sequence detection.
- Repeated-character detection.
- Year-pattern detection.
- Password strength scoring and risk penalties.
- Theoretical password guessing-time estimation.
- Security recommendations.

### 2. Privacy-Preserving Breach Detection
- Checks passwords against the Have I Been Pwned (HIBP) database.
- Uses the k-anonymity model.
- Calculates SHA-1 hashes locally.
- Sends only the first five characters of the hash to HIBP.
- Compares returned hash suffixes locally.
- Handles network errors and timeouts.
- Uses SQLite caching to reduce repeated API requests.
- Does not store original passwords or complete password hashes in the cache.

**Privacy note:** SHA-1 is used only for the HIBP range-query protocol, not for password storage.

### 3. Secure Passphrase Generator – Week 4
- Generates random passphrases using Python's `secrets` module.
- Uses the EFF Diceware wordlist.
- Supports 4–8 randomly selected words.
- Supports custom word separators.
- Calculates word-based entropy.
- Analyses generated passphrase strength.
- Checks generated passphrases against the breach database.

### 4. Interactive Flask Web Interface
- Password analysis dashboard.
- Live password strength indicator.
- Security score and entropy display.
- Risk indicators and breach-check results.
- Security recommendations.
- Passphrase generation interface.
- Generated passphrase analysis.

### 5. Interactive CLI Session
- Analyse multiple passwords in one session.
- Secure password input using `getpass`.
- Type `exit` to quit.
- Handles empty input gracefully.

## Technologies Used

- Python
- Flask
- HTML
- CSS
- JavaScript
- Regular Expressions
- Requests
- hashlib
- SQLite
- Python `secrets` module
- Have I Been Pwned API
- EFF Diceware wordlist
- pytest

## Project Structure

```text
PassGuard/
├── app.py
├── passguard.py
├── passphrase_generator.py
├── wordlist.txt
├── common.txt
├── requirements.txt
├── requirements-dev.txt
├── pytest.ini
├── test_passguard.py
├── test_passphrase_analysis.py
├── test_passphrase_generator.py
├── templates/
│   └── index.html
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
├── Screenshots/
└── README.md
```

## Installation

Clone the repository:

```bash
git clone https://github.com/hampi-reddy-allipurapu/PassGuard.git
cd PassGuard
```

Create a virtual environment:

```bash
python3 -m venv venv
```

Activate it:

```bash
source venv/bin/activate
```

Install application dependencies:

```bash
pip install -r requirements.txt
```

For development and testing:

```bash
pip install -r requirements-dev.txt
```

## Running PassGuard

### Web Application

Start the Flask application:

```bash
python app.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000
```

### Command-Line Interface

Run:

```bash
python passguard.py
```

Enter a password when prompted.

## API Endpoints

| Endpoint | Method | Purpose |
|---|---|---|
| `/` | GET | Web dashboard |
| `/api/health` | GET | Application health check |
| `/api/analyze` | POST | Password analysis |
| `/api/generate` | POST | Passphrase generation |

## Run Automated Tests

Run:

```bash
pytest -v
```

### Latest Test Results

**47 tests passed.**

The test suite covers:

- Password strength analysis.
- Entropy calculation.
- Pattern detection.
- Password breach detection.
- Network errors and timeout handling.
- SQLite caching.
- Interactive session behaviour.
- Passphrase generation.
- Word-count validation.
- Separator validation.
- Wordlist integrity.
- Secure random selection.
- Passphrase strength analysis.

## Security Considerations

- Passwords are analysed locally by the application.
- HIBP checks use the k-anonymity range-query approach.
- SQLite caching stores hash prefixes and breach-response data, not original passwords or complete hashes.
- Passphrases are generated using Python's cryptographically secure `secrets` module.
- Password strength and cracking-time estimates are theoretical and depend on assumptions about attacker capabilities and guessing rates.


## Demonstration Videos

### PassGuard Demonstration

[Watch PassGuard Demo – Original](https://youtu.be/YuUFg2lWPeo)

[Watch PassGuard Demo – Updated](https://youtube.com/shorts/KMvcTWI3ERM?feature=share)

### Week 3 – Password Breach Detection

[Watch PassGuard Week 3 Demonstration](https://youtube.com/shorts/AfH1N6nFJAg?feature=share)

This demonstration covers privacy-preserving password breach detection using the Have I Been Pwned (HIBP) Range API and k-anonymity.

**Features demonstrated:**
- SHA-1 password hashing.
- Sending only the first five characters of the hash to the HIBP API.
- Local hash suffix comparison.
- SQLite caching to reduce repeated API requests.
- Graceful network-error and timeout handling.
- Interactive password analysis session.

**Week 3 testing:** 28 automated tests passed.

**Technologies:** Python, hashlib, Requests, SQLite, pytest, HIBP API.

## Author

**Hampi Reddy Allipurapu**

GitHub: https://github.com/hampi-reddy-allipurapu/PassGuard



## LinkedIn Updates

[Original Cybersecurity Internship Post](https://www.linkedin.com/posts/hampi-reddy-allipurapu-765580395_skillme-cybersecurityinternship-cybersecurity-ugcPost-7538637060685991937-GBja/)

[PassGuard Week 2 Update](https://www.linkedin.com/posts/hampi-reddy-allipurapu-765580395_passguard-week-2-update-skillme-cybersecurity-ugcPost-7538653295909924864-NkXs/)

## Disclaimer

Password strength scores and guessing-time estimates are theoretical. A password not found in the checked breach data is not guaranteed to be secure. Always use unique passwords and protect generated passphrases.
