"""Sound drawn as bars: the same on the timeline and on a sound's tile."""

from __future__ import annotations

import numpy as np
from PySide6.QtCore import QLineF, QRectF, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPen

from emzon.media.waveform import Waveform
from emzon.ui import theme

BAR_STEP = 3
TILE_BAR_STEP = 6


def draw_bars(p: QPainter, peaks: np.ndarray, rect: QRectF, color: QColor, width: float) -> None:
    if len(peaks) == 0:
        return
    pen = QPen(color, width)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    p.setPen(pen)
    step = rect.width() / len(peaks)
    middle = rect.center().y()
    reach = rect.height() / 2 - width / 2
    xs = rect.left() + (np.arange(len(peaks)) + 0.5) * step
    halves = np.maximum(0.4, peaks * reach)
    p.drawLines([QLineF(x, middle - h, x, middle + h) for x, h in zip(xs.tolist(), halves.tolist())])


def wave_image(waveform: Waveform, width: int, height: int) -> QImage:
    """A whole sound as a small picture on a transparent ground."""
    image = QImage(width, height, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(Qt.GlobalColor.transparent)
    peaks = np.sqrt(waveform.peaks(0.0, waveform.duration, width // TILE_BAR_STEP))
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    draw_bars(painter, peaks, QRectF(0, height * 0.1, width, height * 0.8), theme.track_color(0), TILE_BAR_STEP * 0.6)
    painter.end()
    return image
