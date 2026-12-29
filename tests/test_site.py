"""The download page: every file it asks for is there, and what it says about the formats is true."""

import re
from pathlib import Path

from emzon.export.jobs import HARDWARE, AudioFormat
from emzon.media.clips import AUDIO_EXTENSIONS, VIDEO_EXTENSIONS

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
PAGE = (SITE / "index.html").read_text(encoding="utf-8")
STYLE = (SITE / "style.css").read_text(encoding="utf-8")
SCRIPT = (SITE / "site.js").read_text(encoding="utf-8")


def row(name: str) -> str:
    return re.sub(r"\s+", " ", re.search(rf"<dt>{name}</dt>\s*<dd>(.*?)</dd>", PAGE, re.S).group(1))


def test_every_local_file_exists():
    asked = re.findall(r'(?:src|href|poster)="([^"#:]+)"', PAGE) + re.findall(r"url\(([^)]+)\)", STYLE)
    asked += re.findall(r"'(media/[^'$]+)'", SCRIPT)
    asked += [link.removeprefix("https://emzon.metessi.dev/") for link in re.findall(r'content="(https://emzon\.metessi\.dev/[^"]+)"', PAGE)]
    assert len(asked) > 12
    assert [name for name in asked if not (SITE / name.strip("'\"")).is_file()] == []


def test_the_formats_are_the_ones_the_app_opens_and_saves():
    names = [extension[1:].upper() for extension in VIDEO_EXTENSIONS + AUDIO_EXTENSIONS]
    assert [name.upper() for name in re.findall(r"\b(?!Video|Audio|e\b)\w+", row("File supportati"))] == names
    assert all(kind.value.upper() in row("Solo l’audio") for kind in AudioFormat)
    assert {name.replace(".", "").lower() for name in re.findall(r"H\.264|HEVC|AV1", row("Codec"))} == set(HARDWARE)


def test_the_downloads_are_the_files_a_release_publishes():
    build = (ROOT / ".github" / "workflows" / "build.yml").read_text(encoding="utf-8")
    published = set(re.findall(r"dist/(Emzon-\S+)", build.split("gh release create")[1]))
    assert set(re.findall(r"releases/latest/download/([\w.-]+)", PAGE)) == published


def test_nothing_needs_an_inline_script_or_style():
    assert "<style" not in PAGE and ' style="' not in PAGE + SCRIPT
    assert not re.search(r"<script(?![^>]* src=)", PAGE)
