# Quick test helper.
# Run after installing requirements and Tesseract:
#
#     python test_sample.py
#
# Change SAMPLE_PATH if your sample is stored elsewhere.

from pathlib import Path
import cv2
import pytesseract
import re

SAMPLE_PATH = Path("UP Sample.jfif")

if not SAMPLE_PATH.exists():
    print("Copy UP Sample.jfif into this folder or change SAMPLE_PATH.")
    raise SystemExit(1)

img = cv2.imread(str(SAMPLE_PATH))
h, w = img.shape[:2]

# Same normalized region used by the application.
header = img[int(.13*h):int(.33*h), int(.04*w):int(.88*w)]
gray = cv2.cvtColor(header, cv2.COLOR_BGR2GRAY)
gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
_, th = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

text = pytesseract.image_to_string(th, config="--oem 3 --psm 6")
print("OCR TEXT:")
print(text)

m = re.search(r"IN[-\s]?UP[A-Z0-9]{8,30}", text.upper())
print("\nCertificate candidate:", m.group(0) if m else "NOT FOUND")
