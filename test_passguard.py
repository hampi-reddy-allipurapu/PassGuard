import pytest
import passguard


def test_short_password():
    assert passguard.check_length("abc123") == 0


def test_medium_password():
    assert passguard.check_length("Hampi1234") == 1


def test_long_password():
    assert passguard.check_length("Hampi123456789") == 2


def test_lowercase():
    assert passguard.check_lowercase("hello") == 1


def test_uppercase():
    assert passguard.check_uppercase("HELLO") == 1


def test_digits():
    assert passguard.check_digits("hello123") == 1


def test_symbols():
    assert passguard.check_symbols("hello@") == 1


def test_entropy():
    assert passguard.calculate_entropy("abc") == 14.1


def test_keyboard_sequence():
    assert passguard.check_keyboard("helloqwerty") == 1


def test_repeated_characters():
    assert passguard.check_repeated("hellooo") == 1


def test_year():
    assert passguard.check_year("Hampi2004!") == 1


def test_strength():
    assert passguard.get_strength(2) == "Weak"
    assert passguard.get_strength(4) == "Medium"
    assert passguard.get_strength(6) == "Strong"

def test_common_password():
    assert passguard.check_common_password("Password2024!") == 1


def test_pattern_detection():
    patterns = passguard.detect_patterns("Password2024!")
    assert len(patterns) > 0


def test_final_score_penalty():
    password = "Password2024!"
    original_score = passguard.calculate_score(password)
    final_score = passguard.calculate_final_score(password)

    assert final_score < original_score

def test_guessing_time():
    passwords = [
        "abc123",
        "Hello123",
        "R8#mQ2!vL9@x",
        "MyNewPassword!45"
    ]

    for password in passwords:
        entropy = passguard.calculate_entropy(password)

        guess_time = passguard.estimate_crack_time(
            entropy, 1_000_000
        )

        assert isinstance(guess_time, str)
        assert len(guess_time) > 0

def test_zero_guessing_speed():
    with pytest.raises(ValueError):
        passguard.estimate_crack_time(50, 0)


def test_negative_guessing_speed():
    with pytest.raises(ValueError):
        passguard.estimate_crack_time(50, -100)
