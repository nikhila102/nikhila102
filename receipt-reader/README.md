# Receipt Reader

Can a small vision model read the entire total correctly? This offline OCR (optical character recognition) demo learns digit shapes from synthetic receipts and reports both digit accuracy and exact totals. A single wrong digit changes the amount.

## Run locally

Tested on Linux with Python 3.12.16. From the repository root in a POSIX shell, use a fresh sample filename.

```sh
cd receipt-reader
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python reader.py --sample sample.png
python reader.py --read sample.png
python -m unittest -v
python reader.py
```

The example returns `{"total_cents": 12345}` for $123.45. No network access is required after installation.

## How it works

The renderer creates 200 × 96 grayscale images with five known digit positions. Each crop is aligned to the first row and column containing dark pixels. Training averages 40 examples per digit into a prototype. At inference the nearest prototype by mean squared pixel difference wins. The decimal position is fixed.

## Reproduce the evaluation

The final command retrains with seed 42 and compares the same 100 unique amounts (seed 17) across conditions. Training amounts are excluded. Each condition resets seed 91 for image generation. Noise is Gaussian with the standard deviation shown in grayscale units.

| Maximum shift per axis | Noise | Correct digits | Exact totals |
| --- | ---: | ---: | ---: |
| 1 px | 8 | 500/500 | 100/100 |
| 3 px | 8 | 500/500 | 100/100 |
| 3 px | 40 | 385/500 | 29/100 |

Inspect `first_errors` in the JSON output. For example, the noisy reader predicted $425.32 for $422.04. A stray dark pixel can move the crop boundary.

These are development results using one shared font and template. The alignment change was informed by the first two conditions. The model cannot locate arbitrary totals or reliably reject unfamiliar layouts. Use only generated demo images, never real financial records.
