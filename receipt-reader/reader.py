"""Fixed-layout receipt OCR using a nearest-centroid digit classifier."""
import argparse
import json

import numpy as np
from PIL import Image, ImageDraw, ImageFont

CELLS = (60, 84, 108, 140, 164)
SIZE = (200, 96)
FONT = ImageFont.load_default(size=24)


def render(cents, rng, shift=1, noise=8):
    if not 0 <= cents <= 99999:
        raise ValueError("Expected a five-digit amount in cents")
    image = Image.new("L", SIZE, 255)
    draw = ImageDraw.Draw(image)
    draw.text((8, 8), "DEMO STORE", fill=0)
    draw.line((8, 32, 190, 32), fill=0)
    draw.text((5, 60), "TOTAL $", fill=0)
    draw.text((132, 48), ".", fill=0, font=FONT)
    for x, digit in zip(CELLS, f"{cents:05d}"):
        dx, dy = rng.integers(-shift, shift + 1, size=2)
        draw.text((x + 5 + int(dx), 48 + int(dy)), digit, font=FONT, fill=0)
    pixels = np.asarray(image) + rng.normal(0, noise, image.size[::-1])
    return Image.fromarray(np.clip(pixels, 0, 255).astype("uint8"))


def features(image, *, denoise=True):
    if image.size != SIZE:
        raise ValueError("Expected a 200 by 96 receipt")
    gray = np.asarray(image.convert("L"), dtype=float)
    cells = []
    for x in CELLS:
        patch = gray[44:80, x:x+24]
        dark = patch < 128
        if denoise:
            # Only connected ink should determine the crop. Zero padding
            # prevents opposite edges from counting as adjacent pixels.
            padded = np.pad(dark, 1)
            neighbors = (padded[:-2, 1:-1] | padded[2:, 1:-1] |
                         padded[1:-1, :-2] | padded[1:-1, 2:])
            dark &= neighbors
        rows, cols = np.where(dark)
        if not len(rows):
            raise ValueError("Missing digit")
        ink = patch[rows.min():rows.max()+1, cols.min():cols.max()+1]
        canvas = np.full_like(patch, 255)
        canvas[:ink.shape[0], :ink.shape[1]] = ink
        cells.append(canvas.ravel())
    return np.stack(cells)


def train(*, denoise=True):
    rng = np.random.default_rng(42)
    samples = [[] for _ in range(10)]
    for digit in range(10):
        for _ in range(8):
            samples[digit].extend(features(render(digit * 11111, rng), denoise=denoise))
    return np.mean(samples, axis=1)


def read_cents(image, model, *, denoise=True):
    distances = ((features(image, denoise=denoise)[:, None, :] - model) ** 2).mean(axis=2)
    return int("".join(map(str, distances.argmin(axis=1))))


def evaluate(model, count=100, *, denoise=True):
    amounts = np.random.default_rng(17).choice(
        np.setdiff1d(np.arange(100000), np.arange(10) * 11111), count, replace=False)
    results = {}
    for label, shift, noise in [("standard", 1, 8), ("shifted", 3, 8), ("noisy", 3, 40)]:
        rng = np.random.default_rng(91)
        errors = []
        digits = 0
        for amount in amounts:
            expected = int(amount)
            predicted = read_cents(render(expected, rng, shift, noise), model, denoise=denoise)
            digits += sum(a == b for a, b in zip(f"{expected:05d}", f"{predicted:05d}"))
            if expected != predicted:
                errors.append(dict(expected_cents=expected, predicted_cents=predicted))
        results[label] = dict(receipts=count, exact=count-len(errors),
                              correct_digits=digits, total_digits=count*5,
                              first_errors=errors[:3])
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--sample", help="Save a synthetic PNG to a new path")
    mode.add_argument("--read", help="Read a fixed-layout demo PNG")
    mode.add_argument("--compare", action="store_true",
                      help="Evaluate both crop methods on identical images")
    args = parser.parse_args()
    if args.compare:
        print(json.dumps({
            "baseline": evaluate(train(denoise=False), denoise=False),
            "filtered": evaluate(train()),
        }, indent=2))
    elif args.sample:
        with open(args.sample, "xb") as output:
            render(12345, np.random.default_rng(7), shift=0).save(output, format="PNG")
    elif args.read:
        with Image.open(args.read) as receipt:
            print(json.dumps({"total_cents": read_cents(receipt, train())}))
    else:
        print(json.dumps(evaluate(train()), indent=2))
