
import getpass

print("====================================")
print("             PASSGUARD")
print("       PASSWORD STRENGTH ANALYZER")
print("====================================")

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

def check_patterns(pw):
    patterns = ["123", "abc", "qwerty",
                "password", "111", "abcdef"]

    pw = pw.lower()

    for pattern in patterns:
        if pattern in pw:
            return 1

    return 0


def calculate_score(pw):
    score = 0

    score += check_length(pw)
    score += check_lowercase(pw)
    score += check_uppercase(pw)
    score += check_digits(pw)
    score += check_symbols(pw)

    return score



def get_strength(score, pattern):
    if pattern == 1:
        return "Weak"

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

    if check_patterns(pw) == 1:
        tips.append("Avoid predictable patterns.")

    return tips


password = getpass.getpass("\nEnter your password: ")


score = calculate_score(password)
pattern = check_patterns(password)
strength = get_strength(score, pattern)

print("\n====================================")
print("       PASSWORD ANALYSIS RESULT")
print("====================================")

print("\nPassword analysis completed!")
print("\nStrength       :", strength)
print("Security Score :", score, "/ 6")

tips = get_tips(password)

if tips:
    print("\nSuggestions:")
    for tip in tips:
        print("-", tip)
else:
    print("\nGreat! All basic rules are satisfied.")

print("\n====================================")
print("       Stay Safe. Stay Secure.")
print("====================================")
