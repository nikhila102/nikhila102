# Invoice arithmetic checker

A printed subtotal of $125.50 plus $8.75 in tax should come to $134.25. What happens when the invoice says $134.26?

This offline demo reads a cropped invoice summary with Tesseract OCR (optical character recognition). Python matches English labels, converts USD amounts to integer cents and reports the difference with the original OCR lines. A positive difference means the printed total exceeds the calculated total.

## Reproduce on Linux

Tested with Python 3.12.16, Pillow 13.0.0 and Tesseract 5.5.0. Install Tesseract and its English data first (Debian or Ubuntu packages `tesseract-ocr` and `tesseract-ocr-eng`). From the repository root run

```sh
cd invoice-check
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
tesseract --list-langs
python -m unittest -v
python evaluate.py --keep samples
python invoice.py samples/case-01.png
```

The language list should include `eng`. Use a new directory for each saved run or omit `--keep samples` for temporary images. Case 01 returns `review` with `difference_cents` equal to 1. Missing, repeated, malformed or unfamiliar OCR lines also trigger review. A balanced result only checks arithmetic. No payment action is taken.

## What the evaluation measures

The generator crosses two label sets, two font sizes and three total adjustments (zero, one cent high, one dollar low). Each image goes through the OCR executable. The evaluator compares all three extracted fields to the original amounts separately from the review decision.

| Check | Observed |
| --- | ---: |
| Images with all amounts exact | 12/12 |
| Incorrect totals flagged | 8/8 |
| Balanced examples flagged | 0/4 |

This small synthetic check reuses the same subtotal, tax and column positions. It excludes full pages, skew, handwriting, discounts and other currencies. OCR can omit entire lines or make errors that still balance. Results may vary with the OCR model and font version.
