# CHECKMATE — Barcode and Card Number Validator Lab

CHECKMATE is a beginner-friendly learning dashboard for checksum algorithms. It validates Luhn test numbers, EAN-13 product barcodes, and ISBN-10 book identifiers; it can simulate common typing errors and scan supported product/book barcodes with a camera.

## Run locally

1. Create and activate a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. Install the one dependency:

   ```bash
   pip install -r requirements.txt
   ```

3. Start the server:

   ```bash
   python main.py
   ```

4. Open <http://127.0.0.1:5000>.

## Run the tests

The project uses Python's built-in `unittest`, so no test dependency is required:

```bash
python -m unittest discover -s tests -v
```

The suite covers the three checksum algorithms, error simulation, API routes, input errors, and the rule that Luhn values are not echoed back in API responses.

## Camera notes

The scanner uses the browser's built-in `BarcodeDetector` API. Browser support varies. Camera access requires `https://` or `localhost`; `127.0.0.1` is accepted by most browsers for local development. Allow camera permission when prompted, use good lighting, and scan product/book barcodes only. If the API or permission is unavailable, the manual validator remains available.

## Privacy and safety

The Luhn card panel is for published or generated test numbers only. Do not enter a real payment card number. The server does not write submitted values to a database or log them, and the browser history stores only the algorithm, validity, and a masked last-four display for Luhn values. Barcode and ISBN values are not sensitive card data, but they also remain only in the browser's short local history.

## API examples

```bash
curl http://127.0.0.1:5000/api/health
curl -X POST http://127.0.0.1:5000/api/validate \
  -H 'Content-Type: application/json' \
  -d '{"type":"ean13","value":"4006381333931"}'
curl -X POST http://127.0.0.1:5000/api/simulate \
  -H 'Content-Type: application/json' \
  -d '{"type":"ean13","value":"4006381333931","mutations":["single_digit","adjacent_transposition"]}'
```

The API returns clear `400` errors for malformed input and does not echo Luhn values. It is intended for local learning, not payment processing or production barcode authentication.
