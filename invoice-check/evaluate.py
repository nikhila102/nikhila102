"""Render synthetic invoice summary crops, then evaluate actual OCR."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont

from invoice import scan


def render(path, labels, values, size):
    image = Image.new("L", (640, 230), 255)
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=size)
    for i, (label, cents) in enumerate(zip(labels, values)):
        y = 15 + 65 * i
        draw.text((25, y), label, font=font, fill=0)
        draw.text((390, y), f"{cents // 100}.{cents % 100:02}", font=font, fill=0)
    with path.open("xb") as out:
        image.save(out, format="PNG")


def run(folder):
    results = []
    for labels in (("Subtotal", "Tax", "Total"), ("Net amount", "Sales tax", "Amount due")):
        for size in (24, 36):
            for error in (0, 1, -100):
                path = folder / f"case-{len(results):02}.png"
                values = (12550, 875, 13425 + error)
                render(path, labels, values, size)
                result = scan(path)
                expected = dict(zip(("subtotal", "tax", "total"), values))
                results.append(dict(image=path.name, exact=result["cents"] == expected,
                                    expected="review" if error else "balanced",
                                    actual=result["status"], issues=result["issues"]))
    return dict(cases=len(results), exact=sum(r["exact"] for r in results),
                missed_errors=sum(r["expected"] == "review" and r["actual"] == "balanced"
                                  for r in results),
                false_reviews=sum(r["expected"] == "balanced" and r["actual"] == "review"
                                  for r in results), details=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--keep", type=Path)
    args = parser.parse_args()
    if args.keep:
        args.keep.mkdir()
        report = run(args.keep)
    else:
        with TemporaryDirectory() as tmp:
            report = run(Path(tmp))
    print(json.dumps(report, indent=2))
