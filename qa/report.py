"""Read the captures of one label: failed steps, errors and controls without a name.

Prints one block per page and window size, and saves each step's screenshot as
qa/out/<page>_<viewport>_<label>/<number>_<step>.png. Exits with status 1 when a step did
not complete or the app raised a page error.

Usage: python qa/report.py --label before
"""

import argparse
import base64
import json
import re
import sys
from collections import Counter
from pathlib import Path

OUT = Path(__file__).parent / "out"
CONTROLS = "button|textbox|link|combobox|radio|checkbox|tab|spinbutton|slider|searchbox|switch"
# A control in the accessibility tree with no quoted name after its role.
UNNAMED = re.compile(rf"^\s*- ({CONTROLS})(?! \")(?: \[[^\]]*\])*:?(?: [^\"]*)?$")


def _save_screenshots(steps: list[dict], folder: Path) -> None:
    folder.mkdir(exist_ok=True)
    for number, step in enumerate(steps):
        shot = step["artifacts"]["screenshot"]
        if step["action"] == "wait_for_timeout" and shot["state"] == "captured":
            data = base64.b64decode(shot["value"]["data_base64"])
            (folder / f"{number:02d}_{step['step_id']}.png").write_bytes(data)


def _unnamed(steps: list[dict]) -> dict[str, Counter]:
    found = {}
    for step in steps:
        tree = step["artifacts"]["accessibility"]
        if step["action"] != "wait_for_timeout" or tree["state"] != "captured":
            continue
        roles = Counter(m[1] for line in tree["value"]["text"].splitlines()
                        if (m := UNNAMED.match(line)))
        if roles:
            found[step["step_id"]] = roles
    return found


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--label", required=True)
    label = parser.parse_args().label
    failed = 0
    for file in sorted(OUT.glob(f"*_{label}.json")):
        result = json.loads(file.read_text(encoding="utf-8"))["records"][-1]["normalized_result"]
        steps, events = result["steps"], result["events"]["items"]
        _save_screenshots(steps, file.with_suffix(""))
        broken = [f"{s['step_id']} {s['status']}" for s in steps if s["status"] != "completed"]
        console = Counter(re.sub(r"https?://[^/]+", "", f"{e['text']} {e['url']['url']}")
                          for e in events
                          if e["kind"] == "console" and e.get("level") == "error")
        page_errors = [e["text"] for e in events if e["kind"] != "console"]
        failed += bool(broken or page_errors)
        print(f"{file.stem}: {len(steps)} steps, {len(console)} console errors, "
              f"{len(page_errors)} page errors")
        for text in broken:
            print(f"  NOT COMPLETED {text}")
        for text, times in console.items():
            print(f"  console {times} x {text[:220]}")
        for text in page_errors:
            print(f"  page error {text[:220]}")
        for step, roles in _unnamed(steps).items():
            print(f"  no name in {step}: " + ", ".join(f"{n} {r}" for r, n in roles.items()))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
