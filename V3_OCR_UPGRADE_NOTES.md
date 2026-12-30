# BillDecoder AI v3 OCR and verification patch

This patch improves OCR image preparation and rule-based parsing for common Indian bills, including two-column service tables such as `Procedure 5,850.00`. It also prevents `Amount Paid` from being interpreted as the invoice grand total.

## Windows setup

The OCR module automatically uses `C:\Program Files\Tesseract-OCR\tesseract.exe` when present, so a PATH change is not required for the Python app. If Tesseract is installed elsewhere, set `TESSERACT_CMD` to the full executable path before starting the app.

## Important limitations

- OCR output is an estimate. Always compare extracted fields with the original bill.
- Layouts, handwriting, low-resolution scans, stamps, and multi-column tables may still require manual correction.
- The parser supports common layouts; it is not a universal invoice understanding model.
- A green result means the recognized line-item arithmetic matches the recognized total. It does not prove that the bill is genuine or medically/legally valid.
- Some documents may contain inconsistent source values. BillDecoder flags arithmetic differences but cannot determine which source field is correct.

## Verification

Backend tests: `python -m pytest backend/tests -q`
