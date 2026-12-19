"""Generate and grade a structured answer using a local Ollama server."""
import argparse
import hashlib
import json
from http.client import HTTPConnection, HTTPException

from evaluate import ROOT, evaluate, load, unique

INSTRUCTIONS = """Each question gives [version, field]. Use only sources with that
version and field. Return a JSON object keyed by every question ID.
For one agreed value return [exact_value_string, matching_source_id].
For conflicting or missing values return null. No additional keys.
"""
LIMIT = 1024 * 1024


def run(model, port=11434):
    if not model.strip() or "cloud" in model.lower():
        raise ValueError("Specify an installed local model")
    prompt = INSTRUCTIONS + json.dumps(load(ROOT / "cases.json"), sort_keys=True)
    options = {"seed": 42, "temperature": 0, "num_predict": 512}
    body = dict(model=model, prompt=prompt, options=options, stream=False, format="json")
    connection = HTTPConnection("127.0.0.1", port, timeout=120)
    try:
        connection.request("POST", "/api/generate", json.dumps(body),
                           {"Content-Type": "application/json"})
        response = connection.getresponse()
        if response.status != 200:
            raise ValueError(f"Ollama HTTP {response.status}. Check ollama list")
        raw = response.read(LIMIT + 1)
    finally:
        connection.close()
    if len(raw) > LIMIT:
        raise ValueError("Response exceeds 1 MiB")
    data = json.loads(raw, object_pairs_hook=unique)
    if (not isinstance(data, dict) or data.get("done") is not True
            or data.get("done_reason") == "length"
            or not isinstance(data.get("response"), str)):
        raise ValueError("Incomplete or invalid generation")
    predictions = json.loads(data["response"], object_pairs_hook=unique)
    report = evaluate(predictions)
    return dict(model=model, options=options,
                prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),
                predictions=predictions, report=report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model")
    parser.add_argument("--port", type=int, default=11434)
    args = parser.parse_args()
    try:
        if not 1 <= args.port <= 65535:
            raise ValueError("Invalid port")
        result = run(args.model, args.port)
    except (HTTPException, OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
    raise SystemExit(int(result["report"]["passed"] != result["report"]["total"]))
