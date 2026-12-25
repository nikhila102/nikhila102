"""Generate a fixed-size suite locally or replay a saved response."""
import argparse
import json
from http.client import HTTPConnection, HTTPException
from pathlib import Path

from grader import PROMPT, grade


def request_for(model, seed):
    fields = {"subtotal": {"type": "integer", "minimum": 0, "maximum": 10000},
              "member": {"type": "boolean"}, "express": {"type": "boolean"},
              "expected": {"type": "integer"}}
    item = {"type": "object", "properties": fields, "required": list(fields),
            "additionalProperties": False}
    return {"model": model, "stream": False,
            "prompt": PROMPT.replace("up to 30", "exactly 3"),
            "format": {"type": "array", "minItems": 3, "maxItems": 3, "items": item},
            "options": {"temperature": 0, "seed": seed}}


def generate(payload, port=11434):
    conn = HTTPConnection("127.0.0.1", port, timeout=120)
    try:
        conn.request("POST", "/api/generate", json.dumps(payload),
                     {"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise ValueError(f"Ollama returned HTTP {response.status}")
        data = json.loads(response.read())
        if (not isinstance(data, dict) or data.get("done") is not True
                or data.get("done_reason") == "length"
                or not isinstance(data.get("response"), str)):
            raise ValueError("Missing or incomplete model response")
        return data["response"]
    finally:
        conn.close()


def evaluate(raw):
    rows = json.loads(raw)
    report = grade(rows)
    if len(rows) != 3 or len({(r["subtotal"], r["member"], r["express"])
                              for r in rows}) != 3:
        raise ValueError("Expected exactly three distinct inputs")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--model")
    source.add_argument("--replay", type=Path)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--save", type=Path)
    args = parser.parse_args()
    try:
        if args.replay:
            if args.save:
                parser.error("--save requires --model")
            raw = args.replay.read_text(encoding="utf8")
        else:
            if not args.model.strip() or "cloud" in args.model.lower() or not args.save:
                parser.error("Specify a local model and a new --save path")
            payload = request_for(args.model, args.seed)
            raw = generate(payload)
            with args.save.open("x", encoding="utf8") as out:
                out.write(raw)
            print(json.dumps({"request": payload}))
        report = evaluate(raw)
    except (ValueError, OSError, HTTPException) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))
    return int(bool(report["wrong_answers"] or report["missed"]))


if __name__ == "__main__":
    raise SystemExit(main())
