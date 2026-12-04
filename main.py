"""CHECKMATE's small Flask web server and JSON API."""

from flask import Flask, jsonify, render_template, request

from algorithms import ean13, isbn10, luhn
from simulator.error_simulator import simulate


app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024

ALGORITHMS = {"luhn": luhn, "ean13": ean13, "isbn10": isbn10}
ALIASES = {"card": "luhn", "ean": "ean13", "isbn": "isbn10"}


def json_error(message, status=400):
    return jsonify({"ok": False, "error": message}), status


def request_payload():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        raise ValueError("Send a JSON object in the request body.")
    value = payload.get("value")
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Enter a number to validate.")
    if len(value) > 64:
        raise ValueError("Input is too long.")
    return payload, value


def choose_algorithm(payload):
    requested = str(payload.get("type", "")).lower().strip()
    algorithm_name = ALIASES.get(requested, requested)
    if algorithm_name not in ALGORITHMS:
        raise ValueError("Choose luhn, ean13, or isbn10.")
    return algorithm_name, ALGORITHMS[algorithm_name]


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/health")
def health():
    return jsonify({"ok": True, "service": "CHECKMATE", "status": "ready"})


@app.post("/api/validate")
def validate_number():
    try:
        payload, value = request_payload()
        algorithm_name, algorithm = choose_algorithm(payload)
        result = algorithm.validate(value)
    except ValueError as error:
        return json_error(str(error))

    response = {"ok": True, "algorithm": algorithm_name, **result}
    if algorithm_name == "luhn":
        response["message"] = (
            "Valid test number ending in ••••" + result["last4"]
            if result["valid"]
            else "The Luhn check digit does not match."
        )
        response.pop("last4", None)

    return jsonify(response)


@app.post("/api/simulate")
def simulate_errors():
    try:
        payload, value = request_payload()
        algorithm_name, algorithm = choose_algorithm(payload)
        normalized = algorithm.normalize(value)
        if not algorithm.is_valid(normalized):
            raise ValueError("Start with a valid number before simulating errors.")

        mutations = payload.get("mutations", ["single_digit", "adjacent_transposition"])
        allowed_mutations = {"single_digit", "adjacent_transposition"}
        if not isinstance(mutations, list) or not set(mutations).issubset(allowed_mutations):
            raise ValueError("Choose single_digit and/or adjacent_transposition.")
        reports = simulate(
            normalized,
            algorithm.is_valid,
            include_values=algorithm_name != "luhn",
            mutations=mutations,
        )

    except ValueError as error:
        return json_error(str(error))

    return jsonify({"ok": True, "algorithm": algorithm_name, "reports": reports})


@app.errorhandler(413)
def too_large(_error):
    return json_error("Request is too large.", 413)


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5002)
