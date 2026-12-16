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
python reader.py --compare
```

The example returns `{"total_cents": 12345}` for $123.45. No network access is required after installation.

## How it works

The renderer creates 200 × 96 grayscale images with five known digit positions. By default, only dark pixels with a dark neighbor directly above, below, left or right determine the crop boundary. The original grayscale values inside the crop are preserved. Each crop is aligned to the first row and column containing qualifying pixels. Training averages 40 examples per digit into a prototype. At inference the nearest prototype by mean squared pixel difference wins. The decimal position is fixed.

## Reproduce the evaluation

The final command retrains with seed 42 and compares the same 100 unique amounts (seed 17) across conditions. Training amounts are excluded. Each condition resets seed 91 for image generation. Noise is Gaussian with the standard deviation shown in grayscale units.

The comparison runs both methods on identical images. The baseline lets any dark pixel set the boundary, so one stray pixel can move the whole digit.

| Maximum shift per axis | Noise | Baseline exact totals | Filtered exact totals | Filtered digits |
| --- | ---: | ---: | ---: | ---: |
| 1 px | 8 | 100/100 | 100/100 | 500/500 |
| 3 px | 8 | 100/100 | 100/100 | 500/500 |
| 3 px | 40 | 29/100 | 99/100 | 499/500 |

Inspect `first_errors` in the JSON output. The filtered reader still misread $567.16 as $667.16. Adjacent noise pixels can survive the filter. The noisy examples informed this change, so the comparison measures improvement on known cases.

These are development results using one shared font and template. The alignment change was informed by the first two conditions. The model cannot locate arbitrary totals or reliably reject unfamiliar layouts. Use only generated demo images, never real financial records.
