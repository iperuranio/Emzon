"""Reading what a clip contains."""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from emzon.media.tools import find_tool, run
from emzon.media.waveform import WaveformError, load_waveform

PROBE_TIMEOUT = 30
GROUP = "probe"
SHORTEST_SOUND = 0.01
# A sound has no frames: the finest step through it is a hundredth of a second.
SOUND_STEPS = 100.0
UNNAMED_CODEC = "unknown"


class ProbeError(RuntimeError):
    pass


@dataclass(frozen=True)
class AudioTrack:
    position: int
    channels: int
    title: str | None


@dataclass(frozen=True)
class Clip:
    path: Path
    duration: float
    fps: float
    width: int
    height: int
    video_codec: str
    audio: tuple[AudioTrack, ...]
    audio_codec: str = ""

    @property
    def has_video(self) -> bool:
        return bool(self.video_codec)

    @property
    def codec(self) -> str:
        """The codec of what the file is about: its picture, or its sound when it has none."""
        return self.video_codec or self.audio_codec


def probe(path: Path) -> Clip:
    result = run(
        [find_tool("ffprobe"), "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path],
        timeout=PROBE_TIMEOUT,
    )
    if result.returncode != 0:
        raise ProbeError(result.stderr.decode(errors="replace").strip() or "ffprobe failed")
    return parse_probe(json.loads(result.stdout), path, measure=lambda: _measure(path))


def _measure(path: Path) -> float:
    try:
        return load_waveform(path, 0, group=GROUP).duration
    except WaveformError as error:
        raise ProbeError(str(error)) from error


def parse_probe(data: dict, path: Path, measure: Callable[[], float] = lambda: 0.0) -> Clip:
    """The clip ffprobe describes. `measure` decodes a sound that does not say how long it is."""
    streams = data.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video" and not _is_cover(s)), None)
    sounds = [s for s in streams if s.get("codec_type") == "audio"]
    if video is None and not sounds:
        raise ProbeError("nothing to play")
    main = video or sounds[0]

    duration = _float(data.get("format", {}).get("duration")) or _float(main.get("duration"))
    if not duration and video is None:
        duration = measure()
        if duration < SHORTEST_SOUND:
            raise ProbeError("empty sound")
    if not duration or duration <= 0:
        raise ProbeError("unknown duration")

    audio = tuple(
        AudioTrack(
            position=position,
            channels=int(stream.get("channels") or 2),
            title=(stream.get("tags") or {}).get("title") or None,
        )
        for position, stream in enumerate(sounds)
    )
    audio_codec = sounds[0].get("codec_name", "") if sounds else ""
    if video is None:
        return Clip(path, duration, SOUND_STEPS, 0, 0, "", audio, audio_codec)
    return Clip(
        path=path,
        duration=duration,
        fps=_rate(video.get("avg_frame_rate")) or _rate(video.get("r_frame_rate")) or 60.0,
        width=int(video.get("width") or 0),
        height=int(video.get("height") or 0),
        video_codec=video.get("codec_name") or UNNAMED_CODEC,
        audio=audio,
        audio_codec=audio_codec,
    )


def _is_cover(stream: dict) -> bool:
    return bool((stream.get("disposition") or {}).get("attached_pic"))


def _float(value: object) -> float | None:
    try:
        return float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None


def _rate(value: object) -> float | None:
    try:
        rate = Fraction(str(value))
    except (ValueError, ZeroDivisionError):
        return None
    return float(rate) if rate > 0 else None
