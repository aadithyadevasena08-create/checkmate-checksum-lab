"""Luhn checksum helpers for safe test-number validation."""


def normalize(value):
    """Return digits with common visual separators removed."""
    if not isinstance(value, str):
        raise ValueError("A number must be text.")

    cleaned = value.replace(" ", "").replace("-", "")
    if not cleaned or not cleaned.isdigit():
        raise ValueError("Use digits with optional spaces or hyphens.")

    return cleaned


def calculate_check_digit(payload):
    """Calculate the Luhn digit for a string of digits without its check digit."""
    digits = normalize(payload)
    total = 0

    for index, digit in enumerate(reversed(digits)):
        number = int(digit)
        if index % 2 == 0:
            number *= 2
            if number > 9:
                number -= 9
        total += number
    return str((10 - total % 10) % 10)


def is_valid(value):
    """Check a 2–19 digit Luhn number."""
    digits = normalize(value)
    if not 2 <= len(digits) <= 19:
        return False

    total = 0
    for index, digit in enumerate(reversed(digits)):
        number = int(digit)
        if index % 2 == 1:
            number *= 2
            if number > 9:
                number -= 9
        total += number
    return total % 10 == 0


def validate(value):
    """Return a compact validation result without retaining the input."""
    digits = normalize(value)

    return {
        "valid": 2 <= len(digits) <= 19 and is_valid(digits),
        "length": len(digits),
        "last4": digits[-4:],
    }
