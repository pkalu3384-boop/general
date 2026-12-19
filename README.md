# MedAtlas 3D

Full local demo with PDF/OCR report reader, unslop design audit, FastAPI backend, SQLite database, and 3D DNA helix frontend.

## Run on Windows
1. Extract the ZIP. Install Python 3.11+ and Tesseract OCR (add Tesseract to PATH).
2. Open PowerShell in this directory.
3. Run `py -m venv .venv`; then `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`.
4. Run `.\.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8000`.
5. Open http://127.0.0.1:8000. Enter any non-empty email and password. Try **Load synthetic sample reports**.

Linux/macOS: create a venv, install requirements, install Tesseract via your OS package manager, then run `python -m uvicorn app:app --host 127.0.0.1 --port 8000`.

## Optional external AI
Set a Gemini API key in the server environment (PowerShell: `$env:GEMINI_API_KEY="YOUR_KEY"`); optionally set GEMINI_MODEL to an available provider model. Restart the server. API charges/quotas may apply. Never put keys in HTML or JavaScript. Explicit consent is required every request; only use synthetic or carefully de-identified text and filenames. No automated anonymization is guaranteed. No key is bundled and the external service was not live-tested. Local extraction works without it.

## Architecture
FastAPI with SQLite backend, PyMuPDF + Tesseract OCR for text extraction, ReportLab for PDF exports, 3D DNA helix canvas frontend, unslop nine-pass design audit applied (gradients/glows removed, 4px grid, standardized fonts/colors). Django-style session cookies, local file uploads with type/size checks, conservative numeric row matching with status classification.

## Limitations and privacy
This is a local educational prototype, **not for real patient information or clinical use**. Demo sign-in is not authentication. Records are scoped to random session IDs, cleared on logout, and expired records purged on startup or next login. SQLite and its free pages are not encrypted or securely erased; remove the local private_data directory after testing. Keep the server bound to localhost. Before production: real identity/authentication and authorization, HTTPS, encryption and key management, validated clinical workflows, retention and deletion policy, auditing, consent, privacy/legal review, security testing, abuse controls and monitoring.

Extraction recognizes explicit same-line test/value/unit/lower-upper patterns; other layouts, OCR errors, qualitative results, inequalities, missing ranges, and complex reports may require manual review. Do not assume a missing row is normal. OCR works on images and pages with little text; mixed scan/text pages may not be fully captured. Date and lab are supplied by user; same-patient identity is user-confirmed, not independently verified. Comparison is same-patient, same lab name, same unit and test name, separate synthetic data; changes are descriptive, not clinically significant. AI output is unverified and may be incorrect. Do not diagnose, prescribe, change medications or restrict diet using this tool. PDF shows extracted data and stored AI output if generated. Reference: https://medlineplus.gov/lab-tests/how-to-understand-your-lab-results/

## Test
`python test_app.py` exercises login, session isolation, synthetic PDFs, image OCR, extraction, comparison, missing-key handling, PDF export and logout.
