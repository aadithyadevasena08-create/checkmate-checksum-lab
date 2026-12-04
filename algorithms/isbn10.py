"""ISBN-10 validation helpers."""


def normalize(value):
    if not isinstance(value, str):
        raise ValueError("An ISBN must be text.")

    cleaned = value.replace(" ", "").replace("-", "").upper()
    if not cleaned or any(character not in "0123456789X" for character in cleaned):
        raise ValueError("ISBN-10 uses digits and an optional final X.")
    if "X" in cleaned[:-1]:
        raise ValueError("X is only allowed as the final ISBN-10 digit.")

    return cleaned


def calculate_check_digit(payload):
    digits = normalize(payload)
    if len(digits) != 9 or not digits.isdigit():
        raise ValueError("ISBN-10 check digits require exactly 9 payload digits.")

    weighted = sum(int(digit) * (10 - index) for index, digit in enumerate(digits))
    remainder = (11 - weighted % 11) % 11
    return "X" if remainder == 10 else str(remainder)


def is_valid(value):
    digits = normalize(value)
    if len(digits) != 10:
        return False

    total = sum(
        (10 - index) * (10 if digit == "X" else int(digit))
        for index, digit in enumerate(digits)
    )
    return total % 11 == 0


def validate(value):
    digits = normalize(value)

    return {
        "valid": len(digits) == 10 and is_valid(digits),
        "normalized": digits,
        "length": len(digits),
        "expected_check_digit": (
            calculate_check_digit(digits[:9])
            if len(digits) == 10 and digits[:9].isdigit()
            else None
        ),
    }
