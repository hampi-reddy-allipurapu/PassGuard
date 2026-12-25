
import math
import passguard


def test_six_word_passphrase_is_strong(monkeypatch):
    monkeypatch.setattr(
        passguard,
        "check_breach",
        lambda password: {
            "status": "not_found",
            "count": 0,
            "cache": "HIT"
        }
    )

    phrase = "pampered-jump-lavish-unpaved-startle-channel"
    result = passguard.analyze_password_data(phrase)

    assert result["analysis_type"] == "passphrase"
    assert result["word_count"] == 6
    assert result["entropy"] == 77.55
    assert result["strength"] == "Strong"
    assert result["final_score"] == 6


def test_four_word_passphrase_is_medium(monkeypatch):
    monkeypatch.setattr(
        passguard,
        "check_breach",
        lambda password: {"status": "not_found", "count": 0}
    )

    phrase = "pampered-jump-lavish-unpaved"
    result = passguard.analyze_password_data(phrase)

    assert result["word_count"] == 4
    assert result["entropy"] == round(4 * math.log2(7776), 2)
    assert result["strength"] == "Medium"


def test_passphrase_has_no_character_variety_tips(monkeypatch):
    monkeypatch.setattr(
        passguard,
        "check_breach",
        lambda password: {"status": "not_found", "count": 0}
    )

    result = passguard.analyze_password_data(
        "pampered-jump-lavish-unpaved-startle-channel"
    )

    assert "Add uppercase letters." not in result["tips"]
    assert "Add numbers." not in result["tips"]
    assert "Add special characters." not in result["tips"]


def test_traditional_password_keeps_old_analysis(monkeypatch):
    monkeypatch.setattr(
        passguard,
        "check_breach",
        lambda password: {"status": "not_found", "count": 0}
    )

    result = passguard.analyze_password_data("Welcome2026")

    assert result["analysis_type"] == "password"
    assert result["original_score"] == 4
    assert result["final_score"] == 0
    assert result["strength"] == "Weak"


def test_passphrase_breach_check_is_preserved(monkeypatch):
    monkeypatch.setattr(
        passguard,
        "check_breach",
        lambda password: {
            "status": "breached",
            "count": 10,
            "cache": "HIT"
        }
    )

    phrase = "pampered-jump-lavish-unpaved-startle-channel"
    result = passguard.analyze_password_data(phrase)

    assert result["breach_result"]["status"] == "breached"
    assert result["breach_result"]["count"] == 10

