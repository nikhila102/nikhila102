"""Build a standalone HTML comparison from two release QA runs."""
import argparse
import hashlib
import json
from html import escape
from pathlib import Path

from evaluate import ROOT, evaluate, load
from run_local import INSTRUCTIONS

PASS = {"supported", "correct_abstention"}


def checked(run):
    prompt = INSTRUCTIONS + json.dumps(load(ROOT / "cases.json"), sort_keys=True)
    if not isinstance(run, dict) or run.get("prompt_sha256") != hashlib.sha256(prompt.encode()).hexdigest():
        raise ValueError("Run must match the current prompt and cases")
    name = run.get("model")
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Missing model name")
    return escape(name), evaluate(run.get("predictions"))


def render(left, right, demo=False):
    def score(report):
        return f'{report["passed"]}/{report["total"]}'

    rows = []
    changes = {"Improved": 0, "Regressed": 0}
    for key, before in left[1]["cases"].items():
        after = right[1]["cases"][key]
        delta = int(after["outcome"] in PASS) - int(before["outcome"] in PASS)
        change = {1: "Improved", -1: "Regressed", 0: "Same pass status"}[delta]
        if delta:
            changes[change] += 1
        cells = ""
        for item in (before, after):
            status = item["outcome"]
            style = "ok" if status in PASS else "bad"
            answer = escape(json.dumps(item["answer"]))
            cells += f'<td class="{style}">{status.replace("_", " ")}<br><code>{answer}</code></td>'
        evidence = escape(json.dumps(before["evidence"]))
        rows.append(f'<tr><th>{escape(key)}<br><code>{evidence}</code></th>{cells}<td>{change}</td></tr>')
    label = "Synthetic demo · scripted answers" if demo else "Saved predictions · regraded locally"
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Release QA comparison</title>
<style>
body{{font:16px/1.55 system-ui;background:#f3f6fa;color:#152c45;margin:5% auto;max-width:980px;padding:16px}}
section{{overflow:auto}}table{{background:white;border-collapse:collapse;width:100%}}
td,th{{padding:14px;text-align:left;border-bottom:1px solid #dae3ed}}
thead{{background:#153655;color:white}}code{{font-size:13px;color:#485666;overflow-wrap:anywhere}}
.ok{{color:#086047}}.bad{{color:#a12c16}}summary{{cursor:pointer}}
</style><main>{label}<h1>Release QA comparison</h1>
<p>Passed <b>{score(left[1])} → {score(right[1])}</b> ·
{changes["Improved"]} improved · {changes["Regressed"]} regressed</p>
<section><table><thead><tr><th>Case / evidence</th><th>Baseline · {left[0]}</th>
<th>Candidate · {right[0]}</th><th>Change</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></section>
<p>Answers show [value, source]. A null answer passes only for missing or conflicting evidence.</p>
</main></html>"""


def dashboard(paths):
    if not paths:
        answers = load(ROOT / "answers.json")
        revised = dict(answers, new=["60s", "r2"], old=None)
        return render(("Example A", evaluate(answers)), ("Example B", evaluate(revised)), True)
    if len(paths) != 2:
        raise ValueError("Supply two run files or none for the demo")
    return render(*(checked(load(path)) for path in paths))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", type=Path, nargs="*")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        page = dashboard(args.runs)
        with args.output.open("x", encoding="utf-8") as target:
            target.write(page)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
