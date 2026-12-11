# e-Stamp Certificate Extractor

This application processes a scanned multi-page PDF and extracts the **Certificate Number** from Uttar Pradesh e-Stamp pages.

The supplied sample has a layout where the certificate number is printed next to:

    Certificate No.

Example:

    IN-UP54376915230361Y

## 1. Install Python

Install Python 3.11 or 3.12 on Windows.

During installation, enable:

    Add Python to PATH

## 2. Install Tesseract OCR

Install Tesseract OCR for Windows.

A common installation location is:

    C:\Program Files\Tesseract-OCR\tesseract.exe

If Tesseract is installed elsewhere, edit `app.py` and add near the imports:

    pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

## 3. Install Python packages

Open Command Prompt in this folder:

    python -m pip install --upgrade pip
    pip install -r requirements.txt

## 4. Run

Double-click:

    run_windows.bat

Or:

    python -m streamlit run app.py

The browser will open the application.

## 5. Use

1. Upload the scanned 200-page PDF.
2. Click Start extraction.
3. Wait for processing.
4. Review the results.
5. Download the Excel file.

## How extraction works

The application does NOT OCR the whole PDF first.

For each page:

1. Render page to an image.
2. OCR the upper/middle e-Stamp information area.
3. Search for `Certificate No.` and an `IN-UP...` pattern.
4. If unsuccessful, OCR a tighter certificate-number region.
5. If still unsuccessful, OCR the complete page as a fallback.
6. Validate the candidate and assign a review status.
7. Export all pages to Excel.

## Important

The confidence number is an application-level quality score, not Tesseract's native OCR confidence. It should be treated as a review indicator.

For production use, the next version should add:

- barcode/QR decoding and cross-checking
- automatic e-Stamp page classification
- a visual review screen for low-confidence pages
- duplicate certificate detection
- configurable state/layout profiles
- parallel processing for faster 200-page jobs
- audit log with cropped certificate images

## Troubleshooting

### `TesseractNotFoundError`

Install Tesseract and set `pytesseract.pytesseract.tesseract_cmd` in `app.py`.

### OCR misses numbers

Try Render DPI 280 or 300. Also make sure the scan is reasonably sharp and not heavily compressed.

### Pages are rotated

A future version can add automatic orientation detection. For the supplied sample, the expected orientation is portrait.

## Project structure

    estamp_certificate_extractor/
    ├── app.py
    ├── requirements.txt
    ├── run_windows.bat
    └── README.md
