# 🛂 Passport Data Extractor

Upload a photo or scan of a passport and get its details in seconds. The app reads the
**MRZ** (the two lines of `<<<` text at the bottom of the photo page), **checks the check
digits** to catch OCR mistakes, and shows a clean table you can download as JSON.

Images are processed in memory only. Nothing is saved or sent anywhere.

## What you get

- Name, surname, nationality, issuing country, passport number, personal (NIC) number
- Date of birth with age, expiry date with Valid / Expired status
- ✅ / ⚠️ check-digit validation (ICAO 9303), so you know when OCR misread something
- Works with JPG, PNG and iPhone HEIC photos, and retries sideways photos automatically
- Full OCR text and raw MRZ for checking

## How it works

```
Photo ──► PassportEye finds the MRZ ──► Tesseract reads it
      ──► mrz_utils.py: check digits, dates, names ──► table + JSON
```

## Quick start

1. Install Tesseract OCR:
   - Ubuntu/Debian: `sudo apt install tesseract-ocr`
   - macOS: `brew install tesseract`
   - Windows: install from the [UB Mannheim build](https://github.com/UB-Mannheim/tesseract/wiki)
2. Install and run:

```bash
git clone https://github.com/FathirAMM/OCR_Passport.git
cd OCR_Passport
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

`packages.txt` lets Streamlit Community Cloud install Tesseract for you when you deploy.

## Run the tests

```bash
python -m unittest discover -s tests -v
```

The tests use the official ICAO specimen passport, so no real personal data is involved.

## Privacy note

Passports hold sensitive personal data. Use only images you have permission to process,
and don't deploy this publicly without adding access control.
