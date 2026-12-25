
import secrets
from pathlib import Path


WORDLIST_PATH = Path(__file__).resolve().parent / "wordlist.txt"


def load_wordlist():
    """Load words from the EFF Diceware wordlist."""

    if not WORDLIST_PATH.exists():
        raise FileNotFoundError("Wordlist file is missing.")

    words = []

    with open(WORDLIST_PATH, "r", encoding="utf-8") as file:
        for line in file:
            parts = line.strip().split()

            if len(parts) == 2:
                code, word = parts

                if code.isdigit():
                    words.append(word)

    if len(words) != 7776 or len(set(words)) != 7776:
        raise ValueError("Invalid or incomplete wordlist.")

    return words


def generate_passphrase(word_count=6, separator="-"):
    """
    Generate a secure passphrase using secrets.choice().
    """

    if not isinstance(word_count, int) or isinstance(word_count, bool):
        raise ValueError("Word count must be an integer.")

    if not 4 <= word_count <= 8:
        raise ValueError("Word count must be between 4 and 8.")

    if not isinstance(separator, str):
        raise ValueError("Separator must be a string.")

    if len(separator) > 5 or any(char.isalnum() for char in separator):
        raise ValueError("Use a separator of up to 5 non-alphanumeric characters.")

    words = load_wordlist()

    selected_words = [
        secrets.choice(words)
        for _ in range(word_count)
    ]

    return separator.join(selected_words)


def calculate_passphrase_entropy(word_count):
    """Calculate theoretical entropy from independent word selection."""

    if not isinstance(word_count, int) or isinstance(word_count, bool):
        raise ValueError("Word count must be an integer.")

    if not 4 <= word_count <= 8:
        raise ValueError("Word count must be between 4 and 8.")

    import math

    return round(word_count * math.log2(7776), 2)

