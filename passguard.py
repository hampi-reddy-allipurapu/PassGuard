import getpass

def check_length(password):
    if len(password) < 8:
        return 0
    elif len(password) < 12:
        return 1
    else:
        return 2



def check_lowercase(password):
    if any(char.islower() for char in password):
        return 1
    return 0
def check_uppercase(password):
    if any(char.isupper() for char in password):
        return 1
    return 0
def check_digits(password):
    if any(char.isdigit() for char in password):
        return 1
    return 0
def check_symbols(password):
    if any(not char.isalnum() for char in password):
        return 1
    return 0

def calculate_score(password):
    score = 0

    score += check_length(password)
    score += check_lowercase(password)
    score += check_uppercase(password)
    score += check_digits(password)
    score += check_symbols(password)

    return score

def get_strength(score):
    if score <= 3:
        return "Weak"
    elif score <= 5:
        return "Medium"
    else:
        return "Strong"

def get_tips(password):
    tips = []

    if check_length(password) == 0:
        tips.append("Use at least 8 characters.")

    if check_lowercase(password) == 0:
        tips.append("Add a lowercase letter.")

    if check_uppercase(password) == 0:
        tips.append("Add an uppercase letter.")

    if check_digits(password) == 0:
        tips.append("Add at least one digit.")

    if check_symbols(password) == 0:
        tips.append("Add at least one symbol.")

    return tips

Password = getpass.getpass("Enter a sample Password: ")

score = calculate_score(Password)
strength = get_strength(score)

print("\nPassword Strength:", strength)
print("Score:", score, "/ 5")

tips = get_tips(Password)

if tips:
    print("\nSuggestions:")
    for tip in tips:
        print("-", tip)
else:
    print("Great! All basic rules are satisfied.")
