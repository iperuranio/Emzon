"""The two READMEs say the same things: same sections, pictures, tables, keys, links and commands."""

import re
from pathlib import Path

import pytest

from emzon.media.clips import AUDIO_EXTENSIONS, VIDEO_EXTENSIONS

ROOT = Path(__file__).resolve().parents[1]
ITALIAN = (ROOT / "README.md").read_text(encoding="utf-8")
ENGLISH = (ROOT / "README.en.md").read_text(encoding="utf-8")
KEY_NAMES = {"Spazio": "Space", "Invio": "Enter", "Maiusc": "Shift", "PagSu": "PgUp", "PagGiù": "PgDn"}
FENCE = re.compile(r"^```\w*\n(.*?)^```", re.M | re.S)


def outline(text: str) -> dict[str, list]:
    prose = FENCE.sub("", text)
    lines = prose.splitlines()
    return {
        "headings": [len(line) - len(line.lstrip("#")) for line in lines if re.match(r"#+ ", line)],
        "list items": [bool(re.match(r"\d", line)) for line in lines if re.match(r"([-*] |\d+\. )", line)],
        "table rows": [line.count("|") for line in lines if line.startswith("|")],
        "pictures": re.findall(r"!\[[^\]]+\]\(([^)]+)\)", prose),
        "links": sorted(set(re.findall(r"(?<!!)\[[^\]]*\]\(([^)]+)\)", prose))),
        "header links": re.findall(r'href="(https?://[^"]+)"', prose),
        "keys and names": [KEY_NAMES.get(name, name) for name in re.findall(r"`([^`\n]+)`", prose)],
        "commands": FENCE.findall(text),
    }


@pytest.mark.parametrize("part", outline(ITALIAN))
def test_both_languages_have_the_same(part):
    assert outline(ITALIAN)[part], "nothing found: the pattern no longer matches the README"
    assert outline(ITALIAN)[part] == outline(ENGLISH)[part]


@pytest.mark.parametrize("text", [ITALIAN, ENGLISH], ids=["italian", "english"])
def test_local_files_exist(text):
    targets = re.findall(r"\]\(([^)]+)\)", text) + re.findall(r'(?:src|href)="([^"]+)"', text)
    local = [t for t in targets if "://" not in t]
    assert local
    assert [t for t in local if not (ROOT / t).is_file()] == []


@pytest.mark.parametrize("text", [ITALIAN, ENGLISH], ids=["italian", "english"])
def test_the_listed_formats_are_the_ones_it_opens(text):
    listed = next(line for line in text.splitlines() if ".mkv" in line)
    assert re.findall(r"`(\.\w+)`", listed) == list(VIDEO_EXTENSIONS + AUDIO_EXTENSIONS)
