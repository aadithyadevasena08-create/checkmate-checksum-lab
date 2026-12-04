"""EAN-13 product barcode validation helpers."""


def normalize(value):
    if not isinstance(value, str):
        raise ValueError("A barcode must be text.")

    digits = value.replace(" ", "").replace("-", "")
    if not digits or not digits.isdigit():
        raise ValueError("EAN-13 uses digits with optional spaces or hyphens.")

    return digits


def calculate_check_digit(payload):
    digits = normalize(payload)
    if len(digits) != 12:
        raise ValueError("EAN-13 check digits require exactly 12 payload digits.")

    weighted = sum(
        int(digit) * (1 if index % 2 == 0 else 3)
        for index, digit in enumerate(digits)
    )
    return str((10 - weighted % 10) % 10)


def is_valid(value):
    digits = normalize(value)
    if len(digits) != 13:
        return False

    return calculate_check_digit(digits[:12]) == digits[-1]


def validate(value):
    digits = normalize(value)

    return {
        "valid": len(digits) == 13 and is_valid(digits),
        "normalized": digits,
        "length": len(digits),
        "expected_check_digit": (
            calculate_check_digit(digits[:12]) if len(digits) == 13 else None
        ),
    }
