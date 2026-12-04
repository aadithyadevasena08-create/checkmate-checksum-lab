"""Simulate common typing errors against a supplied validator."""


def _example(original, changed, detected, position, kind, include_values):
    example = {
        "kind": kind,
        "position": position,
        "detected": detected,
    }
    if include_values:
        example["original"] = original
        example["changed"] = changed
    return example


def single_digit_substitutions(value, validator, include_values=True, limit=40):
    """Try each alternative digit in each numeric position."""
    results = []
    attempted = 0
    for position, original_digit in enumerate(value):
        if not original_digit.isdigit():
            continue
        for replacement in "0123456789":
            if replacement == original_digit:
                continue
            changed = value[:position] + replacement + value[position + 1:]
            detected = not validator(changed)
            attempted += 1
            if len(results) < limit:
                results.append(
                    _example(
                        value,
                        changed,
                        detected,
                        position + 1,
                        "single_digit",
                        include_values,
                    )
                )

    undetected = sum(1 for result in results if not result["detected"])
    return {
        "kind": "single_digit",
        "attempted": attempted,
        "caught": attempted - undetected,
        "undetected": undetected,
        "examples": results,
    }


def adjacent_transpositions(value, validator, include_values=True, limit=40):
    """Swap each pair of adjacent characters and check the result."""
    results = []
    attempted = 0
    for position in range(len(value) - 1):
        if value[position] == value[position + 1]:
            continue
        changed = value[:position] + value[position + 1] + value[position] + value[position + 2:]
        detected = not validator(changed)
        attempted += 1
        if len(results) < limit:
            results.append(
                _example(
                    value,
                    changed,
                    detected,
                    position + 1,
                    "adjacent_transposition",
                    include_values,
                )
            )

    undetected = sum(1 for result in results if not result["detected"])
    return {
        "kind": "adjacent_transposition",
        "attempted": attempted,
        "caught": attempted - undetected,
        "undetected": undetected,
        "examples": results,
    }


def simulate(value, validator, include_values=True, mutations=None):
    selected = mutations or ["single_digit", "adjacent_transposition"]
    reports = []
    if "single_digit" in selected:
        reports.append(single_digit_substitutions(value, validator, include_values))

    if "adjacent_transposition" in selected:
        reports.append(adjacent_transpositions(value, validator, include_values))

    return reports
