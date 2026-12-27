import sys
from pathlib import Path
from PySide6.QtCore import Qt, QVariantAnimation, QRectF, QPointF, QSize
from PySide6.QtGui import QColor, QPainter, QPen, QImage, QPixmap, QPainterPath, QFont, QFontMetrics
from PySide6.QtWidgets import QPushButton, QFrame, QVBoxLayout, QHBoxLayout, QLabel

def asset(name):
    root = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return str(root / "assets" / name)

def wordmark(width):
    """Logo's black background becomes transparency, so it sits on any surface."""
    src = QImage(asset("logo.png")).copy(36, 178, 430, 162)
    out = QImage(src.size(), QImage.Format_ARGB32)
    out.fill(Qt.white)
    out.setAlphaChannel(src.convertToFormat(QImage.Format_Grayscale8))
    return QPixmap.fromImage(out).scaledToWidth(width, Qt.SmoothTransformation)

class Button(QPushButton):
    """kind: nav, choice, primary, or a window control: min, max, close."""
    def __init__(self, text="", kind="choice"):
        super().__init__(text)
        self.kind, self.hover = kind, 0.0
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.TabFocus)
        self.setMinimumHeight(52 if kind == "primary" else 36)
        if kind in ("min", "max", "close"):
            self.setFixedSize(42, 32)
            self.setFocusPolicy(Qt.NoFocus)
        self.anim = QVariantAnimation(self, duration=160)
        self.anim.valueChanged.connect(self._tick)

    def sizeHint(self):
        if self.kind in ("min", "max", "close"):
            return QSize(42, 32)
        font = QFont(self.font())
        font.setBold(True)
        return QSize(QFontMetrics(font).horizontalAdvance(self.text()) + 34, self.minimumHeight())

    def minimumSizeHint(self):
        return self.sizeHint()

    def _tick(self, v):
        self.hover = v
        self.update()

    def _fade(self, end):
        self.anim.stop()
        self.anim.setStartValue(self.hover)
        self.anim.setEndValue(end)
        self.anim.start()

    def enterEvent(self, e): self._fade(1.0)
    def leaveEvent(self, e): self._fade(0.0)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        if not self.isEnabled():
            p.setOpacity(.35)
        r = QRectF(self.rect()).adjusted(.5, .5, -.5, -.5)
        on, h = self.isChecked(), self.hover
        solid = self.kind == "primary" or (self.kind == "choice" and on)
        fill = QColor(255, 255, 255, int(255 - 30 * h) if solid else int((22 if on else 0) + 22 * h))
        border = Qt.white if self.hasFocus() else QColor(255, 255, 255, 38 if self.kind == "choice" else 0)
        path = QPainterPath()
        path.addRoundedRect(r, 7, 7)
        p.fillPath(path, fill)
        p.setPen(QPen(border, 1))
        p.drawPath(path)
        p.setPen(QPen(Qt.black if solid else Qt.white, 1.2))
        c = r.center()
        if self.kind == "min":
            p.drawLine(c + QPointF(-5, 0), c + QPointF(5, 0))
        elif self.kind == "max":
            p.drawRect(QRectF(c.x() - 4.5, c.y() - 4.5, 9, 9))
        elif self.kind == "close":
            p.drawLine(c + QPointF(-4.5, -4.5), c + QPointF(4.5, 4.5))
            p.drawLine(c + QPointF(-4.5, 4.5), c + QPointF(4.5, -4.5))
        else:
            f = self.font()
            f.setBold(self.kind == "primary" or on)
            p.setFont(f)
            p.drawText(r.adjusted(14, 0, -14, 0), (Qt.AlignLeft if self.kind == "nav" else Qt.AlignHCenter) | Qt.AlignVCenter, self.text())
        if self.kind == "primary":  # the diagonal cut from the MST logo
            p.setClipPath(path)
            p.setPen(QPen(Qt.black, 3))
            x = r.width() * (.80 + .04 * h)
            p.drawLine(QPointF(x - 24, r.bottom() + 2), QPointF(x + 24, r.top() - 2))

class Panel(QFrame):
    def __init__(self, title):
        super().__init__(objectName="panel")
        self.box = QVBoxLayout(self)
        self.box.setContentsMargins(18, 14, 18, 16)
        self.box.setSpacing(10)
        self.box.addWidget(QLabel(title, objectName="heading"))

    def row(self, *items):
        line = QHBoxLayout()
        for item in items:
            line.addWidget(item) if item else line.addStretch()
        self.box.addLayout(line)
