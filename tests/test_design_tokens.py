"""The palette: text contrast on the surfaces it is used on, and the two copies of it."""

import json
import re
import tomllib
from pathlib import Path

import pytest

from ra.ui.theme import TOKENS

ROOT = Path(__file__).resolve().parents[1]
PALETTE = {name: value for name, value in TOKENS.items() if value.startswith("#")}

# ink-3, rattelse and bokford are too light for the tray (inkorg), so they are not used there.
TEXT_ON = {
    "papper": ("ink", "ink-2", "ink-3", "stampel", "rattelse", "bokford", "varning"),
    "skrivbord": ("ink", "ink-2", "ink-3", "stampel", "rattelse", "bokford", "varning"),
    "toppfalt-ink": ("ink", "ink-2", "ink-3", "stampel"),
    "inkorg": ("ink", "ink-2", "ink-inkorg", "stampel"),
    "lapp": ("ink", "ink-2", "ink-3", "stampel", "rattelse"),
    "stampel-ljus": ("ink", "ink-3", "stampel"),
    "bokford-ljus": ("ink", "bokford"),
    "varning-ljus": ("ink", "varning"),
    "toppfalt": ("papper", "toppfalt-ink", "toppfalt-muted"),
    "flik": ("papper", "toppfalt-ink"),
    "stampel": ("papper",),
}


def _luminance(colour: str) -> float:
    channels = (int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5))
    red, green, blue = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
                        for c in channels)
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def _contrast(one: str, other: str) -> float:
    light, dark = sorted((_luminance(PALETTE[one]), _luminance(PALETTE[other])), reverse=True)
    return (light + 0.05) / (dark + 0.05)


@pytest.mark.parametrize(("surface", "text"),
                         [(s, t) for s, texts in TEXT_ON.items() for t in texts])
def test_text_has_4_5_to_1_on_its_surface(surface: str, text: str) -> None:
    assert _contrast(text, surface) >= 4.5


@pytest.mark.parametrize("surface", ["papper", "skrivbord", "inkorg"])
def test_control_edges_have_3_to_1(surface: str) -> None:
    assert _contrast("control-line", surface) >= 3


def test_streamlit_config_uses_the_palette() -> None:
    config = (ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8")
    theme = tomllib.loads(config)["theme"]
    assert set(re.findall(r"#[0-9A-Fa-f]{6}", config)) <= set(PALETTE.values())
    assert theme["primaryColor"] == PALETTE["stampel"]
    assert theme["backgroundColor"] == PALETTE["papper"]
    assert theme["textColor"] == PALETTE["ink"]
    assert theme["borderColor"] == PALETTE["inkorg"]
    assert theme["sidebar"]["backgroundColor"] == PALETTE["toppfalt"]


def test_fonts_are_registered_once_in_the_config() -> None:
    config = tomllib.loads((ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8"))
    faces = config["theme"]["fontFaces"]
    assert all((ROOT / face["url"].removeprefix("app/")).is_file() for face in faces)
    families = {re.match(r'"([^"]+)"', TOKENS[name])[1] for name in ("font-sans", "font-mono")}
    assert {face["family"] for face in faces} == families
    assert "@font-face" not in (ROOT / "src/ra/ui/theme.py").read_text(encoding="utf-8")


def test_design_reference_has_the_same_palette() -> None:
    reference = json.loads((ROOT / "docs/design/tokens.json").read_text(encoding="utf-8"))
    assert {name.replace("_", "-"): value for name, value in reference["colors"].items()} \
        == PALETTE
