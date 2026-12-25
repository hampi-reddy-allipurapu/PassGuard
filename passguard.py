import getpass
import math
import re
import hashlib
import requests
import sqlite3
import time
from pathlib import Path

CACHE_DB = Path(__file__).resolve().parent / "hibp_cache.db"

CACHE_TTL = 24 * 60 * 60


def init_cache_db():
    with sqlite3.connect(CACHE_DB) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS hibp_cache (
                prefix TEXT PRIMARY KEY,
                response_text TEXT NOT NULL,
                cached_at REAL NOT NULL
            )
        """)


def get_cached_response(prefix):
    init_cache_db()

    with sqlite3.connect(CACHE_DB) as connection:
        row = connection.execute(
            "SELECT response_text, cached_at FROM hibp_cache WHERE prefix = ?",
            (prefix,)
        ).fetchone()

    if row is None:
        return None

    response_text, cached_at = row

    if time.time() - cached_at > CACHE_TTL:
        with sqlite3.connect(CACHE_DB) as connection:
            connection.execute(
                "DELETE FROM hibp_cache WHERE prefix = ?",
                (prefix,)
            )
        return None

    return response_text


def store_cached_response(prefix, response_text):
    init_cache_db()

    with sqlite3.connect(CACHE_DB) as connection:
        connection.execute(
            """
            INSERT OR REPLACE INTO hibp_cache
            (prefix, response_text, cached_at)
            VALUES (?, ?, ?)
            """,
            (prefix, response_text, time.time())
        )


def check_length(pw):
    if len(pw) < 8:
        return 0
    elif len(pw) < 12:
        return 1
    else:
        return 2


def check_lowercase(pw):
    for char in pw:
        if char.islower():
            return 1
    return 0


def check_uppercase(pw):
    for char in pw:
        if char.isupper():
            return 1
    return 0


def check_digits(pw):
    for char in pw:
        if char.isdigit():
            return 1
    return 0


def check_symbols(pw):
    for char in pw:
        if not char.isalnum():
            return 1
    return 0


def calculate_entropy(pw):
    pool_size = 0

    if check_lowercase(pw):
        pool_size += 26

    if check_uppercase(pw):
        pool_size += 26

    if check_digits(pw):
        pool_size += 10

    if check_symbols(pw):
        pool_size += 32

    if pool_size == 0:
        return 0

    entropy = len(pw) * math.log2(pool_size)

    return round(entropy, 2)


def check_common_password(pw):
    common_file = Path(__file__).resolve().parent / "common.txt"

    try:
        with open(common_file, "r", encoding="utf-8") as file:
            common_words = file.readlines()

    except FileNotFoundError:
        return 0

    pw = pw.lower()

    for word in common_words:
        word = word.strip().lower()

        if word and word in pw:
            return 1

    return 0


def check_keyboard(pw):
    patterns = [
        "qwerty",
        "asdf",
        "zxcv",
        "123",
        "321",
        "abcd",
        "dcba",
        "abcdef",
        "789",
        "098"
    ]

    pw = pw.lower()

    for pattern in patterns:
        if pattern in pw:
            return 1

    return 0


def check_repeated(pw):
    for i in range(len(pw) - 2):
        if pw[i] == pw[i + 1] and pw[i] == pw[i + 2]:
            return 1

    return 0


def check_year(pw):
    if re.search(r"(19|20)\d{2}", pw):
        return 1

    return 0


def detect_patterns(pw):
    detected = []

    if check_common_password(pw):
        detected.append("Common password or word")

    if check_keyboard(pw):
        detected.append("Keyboard or number sequence")

    if check_repeated(pw):
        detected.append("Repeated characters")

    if check_year(pw):
        detected.append("Year pattern")

    return detected


def calculate_score(pw):
    score = 0

    score += check_length(pw)
    score += check_lowercase(pw)
    score += check_uppercase(pw)
    score += check_digits(pw)
    score += check_symbols(pw)

    return score


def calculate_final_score(pw):
    score = calculate_score(pw)
    patterns = detect_patterns(pw)

    for pattern in patterns:
        score -= 2

    return max(score, 0)


def get_strength(score):
    if score <= 3:
        return "Weak"
    elif score <= 5:
        return "Medium"
    else:
        return "Strong"


def get_tips(pw):
    tips = []

    if check_length(pw) == 0:
        tips.append("Increase password length to at least 8 characters.")

    if check_lowercase(pw) == 0:
        tips.append("Add lowercase letters.")

    if check_uppercase(pw) == 0:
        tips.append("Add uppercase letters.")

    if check_digits(pw) == 0:
        tips.append("Add numbers.")

    if check_symbols(pw) == 0:
        tips.append("Add special characters.")

    if check_common_password(pw):
        tips.append("Avoid common passwords and dictionary words.")

    if check_keyboard(pw):
        tips.append("Avoid keyboard and number sequences.")

    if check_repeated(pw):
        tips.append("Avoid repeating characters.")

    if check_year(pw):
        tips.append("Avoid using years in your password.")

    return tips


def estimate_crack_time(entropy, guesses_per_second):
    if guesses_per_second <= 0:
        raise ValueError("Guessing speed must be greater than zero.")

    if entropy <= 0:
        return "Less than 1 second"

    if entropy > 1000:
        return "Extremely large theoretical time"

    total_combinations = 2 ** entropy
    average_guesses = total_combinations / 2

    seconds = average_guesses / guesses_per_second

    if seconds < 60:
        return f"{seconds:.2f} seconds"

    elif seconds < 3600:
        return f"{seconds / 60:.2f} minutes"

    elif seconds < 86400:
        return f"{seconds / 3600:.2f} hours"

    elif seconds < 31536000:
        return f"{seconds / 86400:.2f} days"

    else:
        years = seconds / 31536000
        return f"{years:.2f} years"

def check_breach(pw, timeout=5):
    sha1_hash = hashlib.sha1(pw.encode("utf-8")).hexdigest().upper()

    prefix = sha1_hash[:5]
    suffix = sha1_hash[5:]

    response_text = get_cached_response(prefix)
    if response_text is not None:
        cache_status = "HIT"
    else:
        cache_status = "MISS"

        url = f"https://api.pwnedpasswords.com/range/{prefix}"

        headers = {
            "Add-Padding": "true"
        }

        try:
            response = requests.get(
                url,
                headers=headers,
                timeout=timeout
            )

            response.raise_for_status()
            response_text = response.text

        except requests.exceptions.Timeout:
            return {"status": "error", "message": "Request timed out."}

        except requests.exceptions.RequestException:
            return {
                "status": "error",
                "message": "Unable to connect to breach database."
            }


    try:
        entries = []

        if not response_text.strip():
            raise ValueError("Empty response")

        for line in response_text.splitlines():
            returned_suffix, count_text = line.strip().split(":")

            if len(returned_suffix) != 35:
                raise ValueError("Invalid hash suffix")

            if any(char not in "0123456789ABCDEF" for char in returned_suffix):
                raise ValueError("Invalid hash suffix")

            count = int(count_text)

            if count < 0:
                raise ValueError("Invalid count")

            entries.append((returned_suffix, count))

        if not entries:
            raise ValueError("Empty response")

    except (ValueError, TypeError):
        return {
            "status": "error",
            "message": "Invalid response from breach database."
        }


    if cache_status == "MISS":
        store_cached_response(prefix, response_text)


    for returned_suffix, count in entries:
        if returned_suffix == suffix and count > 0:
            return {
                "status": "breached",
                "count": count,
                "cache": cache_status
            }

    return {
        "status": "not_found",
        "count": 0,
        "cache": cache_status
    }




def is_eff_passphrase(password):
    """
    Identify a 4–8 word passphrase made entirely
    from the EFF Diceware wordlist.
    """
    words = re.split(r"[^a-zA-Z]+", password.lower())

    if not 4 <= len(words) <= 8:
        return False

    try:
        from passphrase_generator import load_wordlist
        wordlist = set(load_wordlist())
        return all(word in wordlist for word in words)
    except (FileNotFoundError, ValueError):
        return False


def analyze_passphrase_data(passphrase, entropy=None):
    """
    Analyze a passphrase using word-based entropy,
    rather than traditional character variety.
    """
    words = re.split(r"[^a-zA-Z]+", passphrase.lower())
    word_count = len(words)

    if entropy is None:
        entropy = round(word_count * math.log2(7776), 2)

    # Map entropy to the existing 0–6 dashboard score.
    if entropy < 40:
        score = 2
    elif entropy < 60:
        score = 4
    else:
        score = 6

    strength = get_strength(score)

    # Do not penalize ordinary dictionary words:
    # they are expected in a Diceware passphrase.
    patterns = []

    if check_repeated(passphrase):
        patterns.append("Repeated characters")

    if check_year(passphrase):
        patterns.append("Year pattern")

    tips = []

    if entropy < 60:
        tips.append("Consider using more randomly selected words.")

    if patterns:
        tips.append("Review detected repetition or year patterns.")

    if not patterns and entropy >= 60:
        tips.append("Your passphrase has strong theoretical entropy.")

    breach_result = check_breach(passphrase)

    guess_rate = 1_000_000
    guess_time = estimate_crack_time(entropy, guess_rate)

    return {
        "analysis_type": "passphrase",
        "length": len(passphrase),
        "word_count": word_count,
        "original_score": score,
        "final_score": score,
        "strength": strength,
        "entropy": entropy,
        "patterns": patterns,
        "tips": tips,
        "breach_result": breach_result,
        "guess_time": guess_time,
        "guess_rate": guess_rate
    }


def analyze_password_data(password, entropy_override=None):
    """
    Analyze traditional passwords or recognize EFF
    Diceware passphrases automatically.
    """

    if is_eff_passphrase(password):
        return analyze_passphrase_data(
            password,
            entropy=entropy_override
        )

    original_score = calculate_score(password)
    final_score = calculate_final_score(password)

    if entropy_override is None:
        entropy = calculate_entropy(password)
    else:
        entropy = entropy_override

    strength = get_strength(final_score)
    patterns = detect_patterns(password)
    tips = get_tips(password)
    breach_result = check_breach(password)

    guess_rate = 1_000_000
    guess_time = estimate_crack_time(entropy, guess_rate)

    return {
        "analysis_type": "password",
        "length": len(password),
        "original_score": original_score,
        "final_score": final_score,
        "strength": strength,
        "entropy": entropy,
        "patterns": patterns,
        "tips": tips,
        "breach_result": breach_result,
        "guess_time": guess_time,
        "guess_rate": guess_rate
    }



def analyze_password(password):
    width = 58

    print("\n" + "=" * width)
    print("PASSGUARD".center(width))
    print("PASSWORD SECURITY ANALYSIS".center(width))
    print("=" * width)
    print("\nType 'exit' to quit or enter another password.")

    original_score = calculate_score(password)
    final_score = calculate_final_score(password)
    entropy = calculate_entropy(password)
    strength = get_strength(final_score)
    patterns = detect_patterns(password)
    tips = get_tips(password)
    breach_result = check_breach(password)


    guess_rate = 1_000_000
    guess_time = estimate_crack_time(entropy, guess_rate)

    print("\n" + "-" * width)
    print("OVERALL ASSESSMENT")
    print("-" * width)

    print(f"{'Security rating':<25}: {strength.upper()}")
    print(f"{'Security score':<25}: {final_score}/6")

    score_bar = "#" * final_score + "-" * (6 - final_score)
    print(f"{'Score indicator':<25}: [{score_bar}]")

    print("\n" + "-" * width)
    print("ANALYSIS DETAILS")
    print("-" * width)

    print(f"{'Password length':<25}: {len(password)} characters")
    print(f"{'Original score':<25}: {original_score}/6")
    print(f"{'Final score':<25}: {final_score}/6")
    print(f"{'Entropy estimate':<25}: {entropy} bits")

    print("\n" + "-" * width)
    print("RISK INDICATORS")
    print("-" * width)

    if patterns:
        for pattern in patterns:
            print(f"[!] {pattern}")
    else:
        print("No common patterns detected.")

    if not (Path(__file__).resolve().parent / "common.txt").exists():
        print("[!] common.txt is missing. Common-password checking was skipped.")

    print("\n" + "-" * width)
    print("BREACH DATABASE CHECK")
    print("-" * width)

    if breach_result["status"] != "error":
        print(f"[CACHE {breach_result['cache']}]")



    if breach_result["status"] == "breached":
        print("[!] WARNING: Password found in known breaches.")
        print(f"Breach occurrences: {breach_result['count']}")

    elif breach_result["status"] == "not_found":
        print("[+] No matching breach record found.")

    else:
        print("[!] Breach check unavailable.")
        print(breach_result["message"])

    if tips:
        for tip in tips:
            print(f"- {tip}")
    else:
        print("No improvements suggested by the current checks.")

    print("\n" + "-" * width)
    print("GUESSING TIME ESTIMATE")
    print("-" * width)

    print(f"Theoretical estimate: {guess_time}")
    print(f"Assumed guessing rate: {guess_rate:,} guesses per second")

    if patterns:
        print("\nWARNING:")
        print("Predictable patterns were detected.")
        print("Actual guessing time may be significantly shorter.")
    else:
        print("\nNo known patterns detected by current checks.")

    print("This is a theoretical estimate, not a guarantee.")

    print("\n" + "=" * width)
    print("PASSGUARD | PASSWORD SECURITY TOOL".center(width))
    print("Analysis completed successfully.".center(width))
    print("=" * width)


def main():
    width = 58

    print("\n" + "=" * width)
    print("PASSGUARD SESSION".center(width))
    print("PASSWORD SECURITY ANALYSIS".center(width))
    print("=" * width)

    while True:
        password = getpass.getpass("\nEnter your password: ")

        if password.lower() == "exit":
            print("\nThank you for using PassGuard!")
            break

        if not password:
            print("\nNo password entered. Please try again.")
            continue

        analyze_password(password)


if __name__ == "__main__":
    main()
