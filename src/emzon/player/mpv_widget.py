"""Video output: libmpv's render API drawing into a QOpenGLWidget."""

from __future__ import annotations

import locale
import logging
import time as clock
from collections.abc import Sequence
from pathlib import Path

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QOpenGLContext
from PySide6.QtOpenGLWidgets import QOpenGLWidget

import mpv
from emzon.player.audio_graph import MIX_LABEL, complex_graph, mix_filter, volume_filter
from emzon.ui import theme

log = logging.getLogger(__name__)

# A seek that never reports back (a damaged file, the end of a clip) stops blocking after this.
SEEK_GUARD_MS = 400
# mpv says where a sound is about ten times a second: too few for a playhead crossing the window.
SOUND_CLOCK_MS = 16


class MpvWidget(QOpenGLWidget):
    time_changed = Signal(float)
    pause_changed = Signal(bool)
    loaded = Signal()
    _frame_ready = Signal()
    _time = Signal(object)
    _pause = Signal(object)
    _event_loaded = Signal()
    _event_restart = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        # libmpv refuses to start under a locale with a decimal comma.
        locale.setlocale(locale.LC_NUMERIC, "C")
        self.player = mpv.MPV(
            vo="libmpv",
            # Software decoding: hardware decoders must drain their pipeline at every
            # seek, which made scrubbing ten times slower; measured on a real 1080p120
            # clip, software decoding also runs faster than real time at about 2% CPU.
            hwdec="no",
            keep_open="always",
            idle="yes",
            pause=True,
            hr_seek="yes",
            osc="no",
            input_default_bindings="no",
            input_vo_keyboard="no",
            background_color=theme.BG.name(),
            audio_buffer=0.1,
        )
        self._render: mpv.MpvRenderContext | None = None
        self._gains: list[float] = []
        self._pending: tuple[str, str] | None = None
        self._get_proc_address = mpv.MpvGlGetProcAddressFn(self._proc_address)

        self._frame_ready.connect(self.update, Qt.ConnectionType.QueuedConnection)
        self._time.connect(self._on_time)
        self._pause.connect(self._on_pause)
        self._event_loaded.connect(self.loaded)
        self._event_restart.connect(self._seek_done)
        self._seeking = False
        self._next_seek: float | None = None
        self._video = True
        self._closed = False
        # mpv pauses by itself at the end of a file: a pause nobody asked for means the end.
        self.ended = False
        self._pause_asked = True
        # Where a paused sound was last put. Until it plays, mpv reports it short by the audio
        # already handed to the device (0.19 s measured), which would pull the playhead back.
        self._placed: float | None = None
        # The last position of a playing sound, and when it was read.
        self._heard: tuple[float, float] | None = None
        self._sound_clock = QTimer(self, interval=SOUND_CLOCK_MS, timerType=Qt.TimerType.PreciseTimer)
        self._sound_clock.timeout.connect(self._follow_sound)
        self._seek_guard = QTimer(self, singleShot=True, interval=SEEK_GUARD_MS)
        self._seek_guard.timeout.connect(self._seek_done)
        self.player.observe_property("time-pos", lambda _name, value: self._time.emit(value))
        self.player.observe_property("pause", lambda _name, value: self._pause.emit(value))
        self.player.register_event_callback(self._on_event)

    @property
    def paused(self) -> bool:
        return bool(self.player.pause)

    def open(self, path: Path, track_count: int, gains: Sequence[float], start: float, video: bool = True) -> None:
        self.set_paused(True)
        self.ended = False
        self._gains = list(gains)
        self.player["lavfi-complex"] = complex_graph(track_count)
        self.player.af = mix_filter(self._gains)
        self._seeking = False
        self._next_seek = None
        self._pending = None
        self._video = video
        self._placed = self._heard = None
        self._sound_clock.stop()
        if not video:
            # A sound needs no render context, and its cover art is not a picture to play.
            self.player.loadfile(str(path), start=f"{start:.6f}", vid="no")
        elif self._render is None:
            # Video output needs the render context, which exists once the widget has been shown.
            self._pending = (str(path), f"{start:.6f}")
        else:
            self.player.loadfile(str(path), start=f"{start:.6f}")

    @property
    def time(self) -> float | None:
        if self._placed is not None:
            return self._placed
        return self.player.time_pos if self._video else self._sound_time()

    def _sound_time(self) -> float | None:
        """What is being heard right now; mpv's own time lags behind it by up to a tenth of a second."""
        heard = self.player.audio_pts
        if heard is None and self._heard is not None:
            # The file is read to its end and the device is playing what it holds: time goes on.
            before, position = self._heard
            return position + clock.monotonic() - before
        return self.player.time_pos if heard is None else max(0.0, heard)

    def frame_step(self, forward: bool) -> None:
        self.player.command("frame-step" if forward else "frame-back-step")

    def set_gain(self, position: int, gain: float) -> None:
        self._gains[position] = gain
        try:
            self.player.command("af-command", MIX_LABEL, "volume", f"{gain:.3f}", volume_filter(position))
        except SystemError:
            # The filter chain is only built once audio flows; until then the
            # gains travel with the chain's definition.
            self.player.af = mix_filter(self._gains)

    def unload(self) -> None:
        """Close the current file so other programs may move or delete it."""
        self.player.command("stop")
        try:
            self.player.wait_for_property("idle-active", lambda idle: idle, timeout=2)
        except TimeoutError:
            log.warning("the player did not release the file within 2 s")

    def seek(self, time: float) -> None:
        """One seek at a time: a newer target waits until the current frame is shown.

        A flood of seeks would cancel each other before any frame appeared, so
        scrubbing would show almost nothing; this way every seek ends on screen.
        """
        self._heard = None
        self.ended = False
        if not self._video and self.paused:
            self._placed = time
        if self._seeking:
            self._next_seek = time
            return
        self._seeking = True
        self._seek_guard.start()
        self.player.command("seek", f"{time:.6f}", "absolute+exact")

    def _seek_done(self) -> None:
        self._seek_guard.stop()
        self._seeking = False
        if self._next_seek is not None:
            time, self._next_seek = self._next_seek, None
            self.seek(time)

    def set_paused(self, paused: bool) -> None:
        self._pause_asked = paused
        if not paused:
            self._placed = None
            self.ended = False
        self.player.pause = paused

    def shutdown(self) -> None:
        # Signals mpv queued before closing still arrive, and must not reach a closed player.
        self._closed = True
        self._sound_clock.stop()
        self._seek_guard.stop()
        self.makeCurrent()
        if self._render is not None:
            self._render.free()
            self._render = None
        self.doneCurrent()
        self.player.terminate()

    def initializeGL(self) -> None:
        self._render = mpv.MpvRenderContext(
            self.player, "opengl", opengl_init_params={"get_proc_address": self._get_proc_address}
        )
        self._render.update_cb = self._frame_ready.emit
        if self._pending is not None:
            path, start = self._pending
            self._pending = None
            self.player.loadfile(path, start=start)

    def paintGL(self) -> None:
        if self._render is None:
            return
        ratio = self.devicePixelRatioF()
        self._render.render(
            flip_y=True,
            opengl_fbo={
                "w": round(self.width() * ratio),
                "h": round(self.height() * ratio),
                "fbo": self.defaultFramebufferObject(),
            },
        )

    def _on_event(self, event) -> None:
        if event.event_id.value == mpv.MpvEventID.FILE_LOADED:
            self._event_loaded.emit()
        elif event.event_id.value == mpv.MpvEventID.PLAYBACK_RESTART:
            self._event_restart.emit()

    def _on_time(self, value) -> None:
        if value is not None and not self._closed and self._placed is None and not self._sound_clock.isActive():
            self.time_changed.emit(float(value))

    def _follow_sound(self) -> None:
        if not self._seeking and (heard := self._sound_time()) is not None:
            self._heard = (clock.monotonic(), heard)
            self.time_changed.emit(heard)

    def _on_pause(self, value) -> None:
        if value is None or self._closed:
            return
        if value and not self._pause_asked:
            self.ended = True
        if self._video:
            self._sound_clock.stop()
        elif value:
            self._sound_clock.stop()
            self._heard = None
            self._on_time(self.time)
        else:
            self._sound_clock.start()
        self.pause_changed.emit(bool(value))

    @staticmethod
    def _proc_address(_ctx, name: bytes) -> int:
        context = QOpenGLContext.currentContext()
        return int(context.getProcAddress(name)) if context else 0
