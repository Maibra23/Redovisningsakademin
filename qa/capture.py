"""Capture every page with REA, one browser scenario per page.

qa/rea/<page>.json holds the page's address and the steps to take on it. This script adds
the browser, the address, the window size and the waits, runs the scenario and saves the
evidence as qa/out/<page>_<viewport>_<label>.json. A step waits 3 s before its screenshot
and accessibility tree. An existing file is never overwritten: choose another label.

A step marked "only": "local" needs the learner from qa/seed_learner.py. No step answers,
books, resets or deletes anything. On the live app all pages share one sparkod (--kod),
because a visit without one creates a new learner.

Usage: python qa/capture.py --label before [--url http://localhost:8501] [--pages simulator]
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

QA = Path(__file__).parent
OUT = QA / "out"
VIEWPORTS = {"1440": (1440, 900), "390": (390, 844)}
MAIN = '[data-testid="stMainBlockContainer"]'
SEEDED_KOD = "qaLarandeForeEfter0001"
LOAD_MS, STEP_MS, SETTLE_MS = 90_000, 20_000, 3_000


def _css(selector: str) -> dict:
    return {"kind": "css", "selector": selector}


def _wait(step_id: str) -> dict:
    return {"action": "wait_for_timeout", "step_id": step_id, "duration_ms": SETTLE_MS}


def scenario(page: dict, base: str, kod: str, size: tuple[int, int], live: bool,
             browser: str) -> dict:
    actions = [{"action": "wait_for", "step_id": "oppnad", "locator": _css(MAIN),
                "state": "visible", "timeout_ms": LOAD_MS}, _wait("start")]
    for step in page["steps"]:
        if live and step.get("only") == "local":
            continue
        name = step["id"]
        if "fill" in step:
            field = _css(step["fill"])
            actions += [{"action": "fill", "step_id": f"{name}_skriv", "locator": field,
                         "value": {"source": "literal", "value": step["text"]},
                         "timeout_ms": STEP_MS},
                        {"action": "press", "step_id": f"{name}_enter", "locator": field,
                         "key": "Enter", "timeout_ms": STEP_MS}]
        else:
            actions.append({"action": "click", "step_id": f"{name}_klick",
                            "locator": _css(step["click"]), "timeout_ms": STEP_MS})
        actions.append(_wait(name))
    return {
        "browser": {"mode": "launch", "executable_path": browser, "headless": True},
        "start_url": {"url": f"{base.rstrip('/')}/{page['path']}",
                      "query": [{"name": "kod",
                                 "value": {"source": "literal", "value": kod}}]},
        "environment": {"viewport": {"width": size[0], "height": size[1],
                                     "device_scale_factor": 1},
                        "locale": "sv-SE", "timezone": "Europe/Stockholm",
                        "color_scheme": "light"},
        "actions": actions,
        "capture": {"after_each_step": ["screenshot", "accessibility"],
                    "events": ["console", "page-errors"]},
    }


def _stopped(evidence: Path) -> list[str]:
    result = json.loads(evidence.read_text(encoding="utf-8"))["records"][-1]["normalized_result"]
    return [f"{s['step_id']} {s['status']}" for s in result["steps"]
            if s["status"] != "completed"]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--label", required=True)
    parser.add_argument("--url", default="http://localhost:8501")
    parser.add_argument("--kod", default=SEEDED_KOD)
    parser.add_argument("--pages", nargs="*")
    parser.add_argument("--viewports", nargs="*", default=list(VIEWPORTS))
    parser.add_argument("--browser", default=os.environ.get("QA_BROWSER"),
                        help="path to a Chromium browser (default: QA_BROWSER)")
    args = parser.parse_args()
    rea = shutil.which("rea")
    if rea is None or not args.browser:
        parser.error("needs rea on the path and --browser or QA_BROWSER")
    live = "localhost" not in args.url
    OUT.mkdir(exist_ok=True)
    failed = 0
    for viewport in args.viewports:
        for file in sorted((QA / "rea").glob("*.json")):
            if args.pages and file.stem not in args.pages:
                continue
            target = OUT / f"{file.stem}_{viewport}_{args.label}.json"
            spec = scenario(json.loads(file.read_text(encoding="utf-8")), args.url, args.kod,
                            VIEWPORTS[viewport], live, args.browser)
            with tempfile.TemporaryDirectory() as folder:
                source = Path(folder) / "scenario.json"
                source.write_text(json.dumps(spec), encoding="utf-8")
                run = subprocess.run([rea, "capture-browser-scenario", str(source),
                                      "--evidence_output", str(target), "--detail", "summary",
                                      "--format", "json"], capture_output=True,
                                     encoding="utf-8")
            stopped = _stopped(target) if target.exists() else ["no evidence"]
            print(f"{target.name}: {', '.join(stopped) or 'ok'}", flush=True)
            if run.returncode or stopped:
                failed += 1
                print((run.stdout + run.stderr)[:600])
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
