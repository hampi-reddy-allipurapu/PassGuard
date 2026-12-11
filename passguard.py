import getpass

def check_length(pw):
    if len(pw) < 8:
        return 0
    elif len(pw) < 12:
        return 1
    else:
        return 2



def check_lowercase(pw):
    if any(char.islower() for char in pw):
        return 1
    return 0
def check_uppercase(pw):
    if any(char.isupper() for char in pw):
        return 1
    return 0
def check_digits(pw):
    if any(char.isdigit() for char in pw):
        return 1
    return 0
def check_symbols(pw):
    if any(not char.isalnum() for char in pw):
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
        tips.append("Use at least 8 characters.")

    if check_lowercase(pw) == 0:
        tips.append("Add a lowercase letter.")

    if check_uppercase(pw) == 0:
        tips.append("Add an uppercase letter.")

    if check_digits(pw) == 0:
        tips.append("Add at least one digit.")

    if check_symbols(pw) == 0:
        tips.append("Add at least one symbol.")

    return tips

password = getpass.getpass("Enter a sample password: ")

score = calculate_score(password)
strength = get_strength(score)

print("\nPassword Strength:", strength)
print("Score:", score, "/ 5")

tips = get_tips(password)

if tips:
    print("\nSuggestions:")
    for tip in tips:
        print("-", tip)
else:
    print("Great! All basic rules are satisfied.")