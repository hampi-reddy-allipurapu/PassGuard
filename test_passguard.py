import pytest
import passguard
import hashlib

@pytest.fixture(autouse=True)
def isolated_cache(tmp_path, monkeypatch):
    monkeypatch.setattr(
        passguard,
        "CACHE_DB",
        tmp_path / "test_hibp_cache.db"
    )
    yield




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




def test_breach_found(monkeypatch):
    password = "password"
    full_hash = hashlib.sha1(password.encode()).hexdigest().upper()
    prefix = full_hash[:5]
    suffix = full_hash[5:]

    class FakeResponse:
        text = f"{suffix}:42"

        def raise_for_status(self):
            pass

    def fake_get(url, headers, timeout):
        assert url.endswith(prefix)
        assert headers == {"Add-Padding": "true"}
        assert timeout == 5
        return FakeResponse()

    monkeypatch.setattr(passguard.requests, "get", fake_get)

    result = passguard.check_breach(password)

    assert result == {
        "status": "breached",
        "count": 42,
        "cache":"MISS"
    }


def test_password_not_found(monkeypatch):
    class FakeResponse:
        text = "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA:10"

        def raise_for_status(self):
            pass

    monkeypatch.setattr(
        passguard.requests,
        "get",
        lambda *args, **kwargs: FakeResponse()
    )

    result = passguard.check_breach("unique-test-password")

    assert result == {"status": "not_found", "count": 0, "cache": "MISS"}


def test_breach_timeout(monkeypatch):
    def fake_get(*args, **kwargs):
        raise passguard.requests.exceptions.Timeout

    monkeypatch.setattr(passguard.requests, "get", fake_get)

    result = passguard.check_breach("password")

    assert result["status"] == "error"
    assert "timed out" in result["message"].lower()


def test_breach_network_error(monkeypatch):
    def fake_get(*args, **kwargs):
        raise passguard.requests.exceptions.ConnectionError

    monkeypatch.setattr(passguard.requests, "get", fake_get)

    result = passguard.check_breach("password")

    assert result["status"] == "error"

def test_breach_cache_hit(monkeypatch):
    password = "cache-test-password"

    full_hash = hashlib.sha1(password.encode()).hexdigest().upper()
    prefix = full_hash[:5]
    suffix = full_hash[5:]

    calls = []

    class FakeResponse:
        text = f"{suffix}:7"

        def raise_for_status(self):
            pass

    def fake_get(url, headers, timeout):
        calls.append(url)
        return FakeResponse()

    monkeypatch.setattr(passguard.requests, "get", fake_get)

    first = passguard.check_breach(password)
    second = passguard.check_breach(password)

    assert first == {"status": "breached", "count": 7, "cache": "MISS"}
    assert second == {"status": "breached", "count": 7, "cache": "HIT"}
    assert len(calls) == 1
    assert passguard.get_cached_response(prefix) is not None

def test_different_prefixes_make_separate_requests(monkeypatch):
    passwords = ["cache-prefix-one", "cache-prefix-two"]

    prefix_one = hashlib.sha1(passwords[0].encode()).hexdigest().upper()[:5]
    prefix_two = hashlib.sha1(passwords[1].encode()).hexdigest().upper()[:5]

    assert prefix_one != prefix_two

    calls = []

    class FakeResponse:
        text = "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA:1"

        def raise_for_status(self):
            pass

    def fake_get(url, headers, timeout):
        calls.append(url)
        return FakeResponse()

    monkeypatch.setattr(passguard.requests, "get", fake_get)

    passguard.check_breach(passwords[0])
    passguard.check_breach(passwords[1])

    assert len(calls) == 2
    assert passguard.get_cached_response(prefix_one) is not None
    assert passguard.get_cached_response(prefix_two) is not None

def test_invalid_breach_response_not_cached(monkeypatch):
    password = "invalid-cache-test"

    full_hash = hashlib.sha1(password.encode()).hexdigest().upper()
    prefix = full_hash[:5]

    calls = []

    class FakeResponse:
        text = "INVALID:DATA"

        def raise_for_status(self):
            pass

    def fake_get(url, headers, timeout):
        calls.append(url)
        return FakeResponse()

    monkeypatch.setattr(passguard.requests, "get", fake_get)

    first = passguard.check_breach(password)
    second = passguard.check_breach(password)

    assert first["status"] == "error"
    assert second["status"] == "error"
    assert len(calls) == 2
    assert passguard.get_cached_response(prefix) is None

def test_session_exits_on_exit(monkeypatch, capsys):
    inputs = iter(["exit"])

    monkeypatch.setattr(
        passguard.getpass,
        "getpass",
        lambda prompt: next(inputs)
    )

    passguard.main()

    output = capsys.readouterr().out
    assert "Thank you for using PassGuard!" in output


def test_session_analyzes_multiple_passwords(monkeypatch):
    inputs = iter(["FirstTest123!", "SecondTest456!", "exit"])
    analyzed = []

    monkeypatch.setattr(
        passguard.getpass,
        "getpass",
        lambda prompt: next(inputs)
    )

    monkeypatch.setattr(
        passguard,
        "analyze_password",
        lambda password: analyzed.append(password)
    )

    passguard.main()

    assert analyzed == ["FirstTest123!", "SecondTest456!"]


def test_session_handles_empty_password(monkeypatch, capsys):
    inputs = iter(["", "exit"])

    monkeypatch.setattr(
        passguard.getpass,
        "getpass",
        lambda prompt: next(inputs)
    )

    passguard.main()

    output = capsys.readouterr().out
    assert "No password entered" in output
