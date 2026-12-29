"""The clips of a folder, or its sounds, newest first."""

from __future__ import annotations

from pathlib import Path, PurePath

from emzon.export.jobs import PARTIAL_SUFFIX

VIDEO_EXTENSIONS = (".mp4", ".mkv", ".mov", ".m4v", ".webm", ".avi")
AUDIO_EXTENSIONS = (".mp3", ".wav", ".ogg", ".opus", ".flac", ".m4a", ".aiff")
# Smaller than this, a file cannot hold a video: a recording that was never finished.
MIN_SIZE = 16_000


def is_audio(path: Path) -> bool:
    return path.suffix.lower() in AUDIO_EXTENSIONS


def display_name(path: PurePath) -> str:
    """What to call a file or folder on screen: a whole drive has no name but its path."""
    return path.name or str(path)


def clips_in(folder: Path, audio: bool = False) -> list[Path]:
    """The videos of a folder, or its sounds: the two never share a list."""
    extensions, smallest = (AUDIO_EXTENSIONS, 1) if audio else (VIDEO_EXTENSIONS, MIN_SIZE)

    def belongs(path: Path) -> bool:
        return path.suffix.lower() in extensions and not path.stem.endswith(PARTIAL_SUFFIX)

    try:
        entries = [p for p in folder.iterdir() if p.is_file() and belongs(p) and _size(p) >= smallest]
    except OSError:
        return []
    return sorted(entries, key=lambda p: (-_modified(p), p.name.lower()))


def _size(path: Path) -> int:
    try:
        return path.stat().st_size
    except OSError:
        return 0


def _modified(path: Path) -> float:
    try:
        return path.stat().st_mtime
    except OSError:
        return 0.0


class Playlist:
    def __init__(self, files: list[Path], index: int = 0) -> None:
        if not files:
            raise ValueError("a playlist needs at least one clip")
        self.files = files
        self.index = min(max(index, 0), len(files) - 1)

    @classmethod
    def around(cls, path: Path) -> Playlist:
        """The files of the clip's folder that are of its kind, positioned on the clip."""
        files = clips_in(path.parent, audio=is_audio(path))
        if path not in files:
            files.insert(0, path)
        return cls(files, files.index(path))

    @classmethod
    def of_folder(cls, folder: Path) -> Playlist | None:
        """The videos of the folder; its sounds when it has no video."""
        files = clips_in(folder) or clips_in(folder, audio=True)
        return cls(files) if files else None

    @property
    def current(self) -> Path:
        return self.files[self.index]

    def step(self, delta: int) -> Path | None:
        target = self.index + delta
        if not 0 <= target < len(self.files):
            return None
        self.index = target
        return self.current

    def drop(self, path: Path, direction: int = 1) -> Path | None:
        """Forget an unreadable clip; the one to show instead, keeping the direction of travel."""
        if path not in self.files or len(self.files) == 1:
            if path in self.files:
                self.files.clear()
            return None
        removed = self.files.index(path)
        was_current = removed == self.index
        self.files.pop(removed)
        if removed < self.index or (was_current and direction < 0):
            self.index -= 1
        self.index = min(max(self.index, 0), len(self.files) - 1)
        return self.current

    @property
    def position(self) -> str:
        return f"{self.index + 1}/{len(self.files)}"
