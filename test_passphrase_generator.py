
import pytest
import passphrase_generator as pg


def test_generate_default_passphrase():
    phrase = pg.generate_passphrase()

    assert len(phrase.split("-")) == 6


@pytest.mark.parametrize("count", [4, 5, 6, 7, 8])
def test_word_count(count):
    phrase = pg.generate_passphrase(count)

    assert len(phrase.split("-")) == count


def test_custom_separator():
    phrase = pg.generate_passphrase(4, separator=".")

    assert len(phrase.split(".")) == 4
    assert "-" not in phrase


def test_invalid_word_count():
    for count in [0, 3, 9, -1]:
        with pytest.raises(ValueError):
            pg.generate_passphrase(count)


def test_invalid_word_count_type():
    for count in [4.5, "six", True]:
        with pytest.raises(ValueError):
            pg.generate_passphrase(count)


def test_invalid_separator():
    with pytest.raises(ValueError):
        pg.generate_passphrase(4, separator="abc")

    with pytest.raises(ValueError):
        pg.generate_passphrase(4, separator="------")


def test_entropy_calculation():
    assert pg.calculate_passphrase_entropy(4) == 51.7
    assert pg.calculate_passphrase_entropy(6) == 77.55
    assert pg.calculate_passphrase_entropy(8) == 103.4


def test_invalid_entropy_count():
    with pytest.raises(ValueError):
        pg.calculate_passphrase_entropy(3)


def test_wordlist_integrity():
    words = pg.load_wordlist()

    assert len(words) == 7776
    assert len(set(words)) == 7776


def test_secure_random_selection(monkeypatch):
    calls = []

    def fake_choice(words):
        calls.append(words)
        return words[0]

    monkeypatch.setattr(pg.secrets, "choice", fake_choice)

    phrase = pg.generate_passphrase(4)

    assert len(calls) == 4
    assert len(phrase.split("-")) == 4

