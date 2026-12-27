"""Point picker, startup loader and update check."""
import json, threading
from urllib.request import urlopen
from PySide6.QtCore import Qt, QVariantAnimation, QEasingCurve, QPointF, QRectF
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QWidget, QApplication
from . import engine
from .version import VERSION, UPDATE_URL
from .widgets import wordmark

class Picker:
    """Dims every screen; left click marks a point, right click / Esc / Enter finishes."""
    def __init__(self, hint, done):
        self.points, self.done = [], done
        self.layers = [Layer(self, screen, hint) for screen in QApplication.screens()]
        self.layers[0].activateWindow()

    def finish(self):
        for layer in self.layers:
            layer.hide()
            layer.deleteLater()
        self.done(self.points)

class Layer(QWidget):
    def __init__(self, picker, screen, hint):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.picker, self.hint, self.marks = picker, hint, []
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setCursor(Qt.CrossCursor)
        self.setGeometry(screen.geometry())
        self.show()

    def mousePressEvent(self, e):
        if e.button() != Qt.LeftButton:
            return self.picker.finish()
        self.picker.points.append(engine.cursor_pos())  # physical pixels
        self.marks.append((len(self.picker.points), e.position()))
        self.update()

    def keyPressEvent(self, e):
        if e.key() in (Qt.Key_Escape, Qt.Key_Return, Qt.Key_Enter):
            self.picker.finish()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(0, 0, 0, 110))
        p.setPen(Qt.white)
        p.drawText(self.rect().adjusted(0, 40, 0, 0), Qt.AlignHCenter | Qt.AlignTop, self.hint)
        for number, at in self.marks:
            p.setBrush(Qt.black)
            p.setPen(QPen(Qt.white, 2))
            p.drawEllipse(at, 13, 13)
            p.drawText(QRectF(at.x() - 13, at.y() - 13, 26, 26), Qt.AlignCenter, str(number))

class Splash(QWidget):
    def __init__(self, done):
        super().__init__(None, Qt.FramelessWindowHint | Qt.SplashScreen)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.resize(420, 240)
        self.move(QApplication.primaryScreen().availableGeometry().center() - self.rect().center())
        self.logo, self.value, self.done = wordmark(200), 0.0, done
        self.anim = QVariantAnimation(self, duration=1200)
        self.anim.setStartValue(0.0)
        self.anim.setEndValue(1.0)
        self.anim.setEasingCurve(QEasingCurve.InOutCubic)
        self.anim.valueChanged.connect(self.step)
        self.anim.finished.connect(self.end)
        self.anim.start()

    def step(self, value):
        self.value = value
        self.update()

    def end(self):
        self.done()
        self.close()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setBrush(Qt.black)
        p.setPen(QColor(255, 255, 255, 50))
        p.drawRoundedRect(QRectF(self.rect()).adjusted(.5, .5, -.5, -.5), 14, 14)
        rise = min(1.0, self.value * 2.5)
        p.setOpacity(rise)
        p.drawPixmap(QPointF((self.width() - self.logo.width()) / 2, 60 + 10 * (1 - rise)), self.logo)
        p.setOpacity(1)
        p.fillRect(QRectF(110, 176, 200, 2), QColor(255, 255, 255, 40))
        p.fillRect(QRectF(110, 176, 200 * self.value, 2), Qt.white)

def check_update(result):
    """Puts "latest", "error" or (version, url) into result."""
    def number(text):
        return tuple(int(part) for part in text.split("."))

    def work():
        try:
            data = json.load(urlopen(UPDATE_URL, timeout=6))
            newer = number(data["version"]) > number(VERSION)
            if newer and not data["url"].startswith("https://"):
                raise ValueError("unsafe link")
            result.append((data["version"], data["url"]) if newer else "latest")
        except Exception:
            result.append("error")

    if UPDATE_URL.startswith("https://"):
        threading.Thread(target=work, daemon=True).start()
        return True
    return False
