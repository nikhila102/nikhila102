"""Extract printed invoice amounts and check arithmetic offline."""
import argparse
import json
import re
import subprocess
from pathlib import Path

LABELS = {"subtotal": "subtotal", "tax": "tax", "total": "total",
          "amount due": "total", "sales tax": "tax", "net amount": "subtotal"}
MONEY = re.compile(r"\$?([0-9]{1,9}|[0-9]{1,3}(?:,[0-9]{3})+)\.([0-9]{2})")


def check(text):
    amounts, evidence, issues = {}, {}, []
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        match = re.fullmatch(r"([a-z ]+?)\s*:?\s+(\S+)", line.strip().lower())
        if not match or match[1] not in LABELS:
            issues.append(f"Unrecognized line {number}")
            continue
        key = LABELS[match[1]]
        if key in evidence:
            issues.append(f"Duplicate {key}")
            continue
        evidence[key] = {"line": number, "raw": line}
        price = MONEY.fullmatch(match[2])
        if price:
            amounts[key] = int(price[1].replace(",", "")) * 100 + int(price[2])
        else:
            issues.append(f"Invalid {key}")
    for key in sorted(set(LABELS.values()) - evidence.keys()):
        issues.append(f"Missing {key}")
    delta = None
    if len(amounts) == 3:
        delta = amounts["total"] - amounts["subtotal"] - amounts["tax"]
        if delta:
            issues.append("Total mismatch")
    return dict(status="review" if issues else "balanced", cents=amounts,
                difference_cents=delta, issues=issues, evidence=evidence)


def scan(path):
    result = subprocess.run(["tesseract", str(Path(path).resolve()), "stdout",
                             "-l", "eng", "--psm", "6"],
                            check=True, capture_output=True, text=True, timeout=15)
    return check(result.stdout)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image")
    args = parser.parse_args()
    try:
        print(json.dumps(scan(args.image), indent=2))
    except (OSError, subprocess.SubprocessError) as exc:
        parser.error(f"Check image, Tesseract and English language data: {exc}")
