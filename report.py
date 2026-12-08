"""Write the job summary and outputs of the Agent Commerce Readiness Check, and fail below the thresholds."""
import json
import os
import subprocess
import sys

GRADES = "ABCDE"


def grid():
    out = subprocess.run(["acr-scan", "grid", "--format", "scoring-json"], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def main():
    path = os.environ["ACR_REPORT"]
    data = json.load(open(path, encoding="utf-8"))
    ev, s = data["evidence"], data["score"]
    g = grid()
    domain = ev.get("domain", "?")
    unmeasured = s.get("unmeasured") or []

    lines = [
        f"## Agent Commerce Readiness: {domain}",
        "",
        f"**{s['score']}/100, grade {s['grade']}** "
        f"(methodology {s.get('methodology_version')}, acr-scanner {s.get('engine_version')})",
        "",
    ]
    if not s.get("complete", True):
        lines += [f"> Some checks could not be measured ({', '.join(unmeasured)}): the score is a floor.", ""]
    lines += ["| Pillar | Points |", "|---|---|"]
    for p in g["pillars"]:
        lines.append(f"| {p['label']} | {s['pillars'].get(p['key'], 0)}/{p['max_points']} |")
    missing = []
    for p in g["pillars"]:
        for c in p["controls"]:
            if not s["checks"].get(c["key"], False):
                flag = " (not measured)" if c["key"] in unmeasured else ""
                missing.append(f"- **{c['title']}** ({c['points']} pts){flag}: {c['measures']}")
    if missing:
        lines += ["", "### Checks not passed", ""] + missing
    lines += [
        "",
        "How each check is measured and how to pass it: "
        "[agentcommerceratings.com/methodology](https://agentcommerceratings.com/methodology/).",
        "",
        "---",
        "",
        f"Scored with the public grid of [Agent Commerce Ratings](https://agentcommerceratings.com/) "
        f"(methodology {s.get('methodology_version')}), the same for every store and every platform. "
        f"Nothing but the evidence and the grid enters the score: reproduce it with "
        f"`pip install acr-scanner && acr-scan {domain} --json`, or "
        "[dispute a check](https://github.com/aithos-ecommerce/acr-scanner/issues/new?template=score-dispute.yml).",
    ]
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    text = "\n".join(lines) + "\n"
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(text)
    else:
        print(text)

    outputs = os.environ.get("GITHUB_OUTPUT")
    if outputs:
        with open(outputs, "a", encoding="utf-8") as f:
            f.write(f"score={s['score']}\ngrade={s['grade']}\n")
            f.write(f"complete={'true' if s.get('complete', True) else 'false'}\nreport={path}\n")

    failures = []
    min_score = int(os.environ.get("ACR_MIN_SCORE") or 0)
    if s["score"] < min_score:
        failures.append(f"score {s['score']} is below min-score {min_score}")
    min_grade = (os.environ.get("ACR_MIN_GRADE") or "").strip().upper()
    if min_grade:
        if min_grade not in GRADES:
            print(f"::error::min-grade must be one of A, B, C, D, E (got {min_grade!r})")
            return 1
        if GRADES.index(s["grade"]) > GRADES.index(min_grade):
            failures.append(f"grade {s['grade']} is below min-grade {min_grade}")
    if unmeasured:
        msg = f"checks not measured: {', '.join(unmeasured)}"
        if (os.environ.get("ACR_FAIL_ON_INCOMPLETE") or "").lower() == "true":
            failures.append(msg)
        else:
            print(f"::warning::{msg}")
    for m in failures:
        print(f"::error::{domain}: {m}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
