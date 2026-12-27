import json, webbrowser, ctypes, os, subprocess, sys
from ctypes import wintypes
from PySide6.QtCore import Qt, QTimer, QSettings, QEvent, QPointF, QRectF, QLocale
from PySide6.QtGui import QColor, QPainter, QRadialGradient, QPainterPath, QPen, QCursor
from PySide6.QtWidgets import (QApplication, QWidget, QLabel, QVBoxLayout, QHBoxLayout, QGridLayout, QScrollArea,
                              QStackedWidget, QSpinBox, QComboBox, QCheckBox, QButtonGroup, QAbstractButton, QLineEdit)
from . import engine, keys
from .i18n import CODES, NAMES, WORDS, translate
from .features import Picker, check_update
from .widgets import Button, Panel, wordmark

STYLE = """
QLabel, QCheckBox { color: white; background: transparent; }
#muted { color: #9a9a9a; }
#heading { font-size: 14px; font-weight: 600; }
#title { font-size: 24px; font-weight: 300; }
#brand { font-size: 11px; letter-spacing: 6px; }
QCheckBox::indicator { width: 14px; height: 14px; border: 1px solid #777; border-radius: 3px; }
QCheckBox::indicator:checked { background: white; border-color: white; }
QScrollBar:vertical { background: transparent; width: 6px; }
QScrollBar::handle:vertical { background: #444; border-radius: 3px; min-height: 30px; }
QScrollBar::add-line, QScrollBar::sub-line, QScrollBar::add-page, QScrollBar::sub-page { height: 0; background: none; }
QScrollArea, #page { background: transparent; border: 0; }
#counter { font-size: 56px; font-weight: 200; }
#panel { background: rgba(255,255,255,6); border: 1px solid rgba(255,255,255,26); border-radius: 10px; }
QSpinBox, QComboBox { color: white; background: black; border: 1px solid #333; border-radius: 6px; padding: 6px 10px; min-width: 90px; }
QSpinBox:focus, QComboBox:focus { border-color: white; }
QSpinBox:disabled { color: #555; }
QComboBox QAbstractItemView { color: white; background: black; selection-background-color: #333; }
"""

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.cfg = QSettings()
        self.clicker = engine.Clicker()
        self.was_running = False
        self.runs = self.total = self.last = 0
        self.active = 0.0
        self.light = QPointF(400, 200)
        system = QLocale.system().name()[:2]
        self.language = self.cfg.value("language", system if system in CODES else "en")
        if self.language not in CODES:
            self.language = "en"
        self.message = ("Ready", {})
        self.points, self.picker, self.holding = [], None, False
        old = [int(self.cfg.value(k, d)) for k, d in (("key_toggle", 5), ("key_pick", 6))]
        self.binds = [json.loads(self.cfg.value(f"bind{i}", json.dumps([0x70 + old[i]]))) for i in (0, 1)]
        self.was_down, self.binding = [False, False], None
        self.found, self.update_state = [], None
        self.profiles = json.loads(self.cfg.value("profiles", "{}"))
        self.setWindowTitle("MST Clicker")
        self.setWindowFlags(Qt.Window | Qt.FramelessWindowHint | Qt.WindowMinMaxButtonsHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setStyleSheet(STYLE)
        self.setMinimumSize(880, 600)
        self.resize(960, 720)
        self._build()
        self._load()
        self.texts = [(w, w.text()) for kind in (QLabel, QAbstractButton) for w in self.findChildren(kind)
                      if w.text() in WORDS and w not in (self.status, self.start)]
        QApplication.instance().installEventFilter(self)
        self.retranslate()
        self.timer = QTimer(self, interval=33)
        self.timer.timeout.connect(self._tick)
        self.timer.start()
        self.key_timer = QTimer(self, interval=15)
        self.key_timer.timeout.connect(self.poll_keys)
        self.key_timer.start()
        check_update(self.found)

    # Layout
    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(6, 6, 6, 6)
        bar = QHBoxLayout()
        bar.addStretch()
        for kind, action in (("min", self.showMinimized), ("max", self.toggle_max), ("close", self.close)):
            b = Button(kind=kind)
            b.clicked.connect(action)
            bar.addWidget(b)
        root.addLayout(bar)
        body = QHBoxLayout()
        body.setContentsMargins(14, 8, 14, 14)
        body.setSpacing(24)
        side = QVBoxLayout()
        logo = QLabel()
        logo.setPixmap(wordmark(120))
        side.addWidget(logo)
        name = QLabel("CLICKER", objectName="brand")
        name.setAlignment(Qt.AlignCenter)
        name.setFixedWidth(120)
        side.addWidget(name)
        side.addSpacing(32)
        self.pages = QStackedWidget()
        self.nav = QButtonGroup(self)
        for i, (name, page) in enumerate((("Clicker", self._clicker_page()), ("Statistics", self._stats_page()), ("Settings", self._settings_page()))):
            b = Button(name, "nav")
            b.setCheckable(True)
            b.setChecked(i == 0)
            b.setFixedWidth(136)
            self.nav.addButton(b, i)
            side.addWidget(b)
            page.setObjectName("page")
            area = QScrollArea(widgetResizable=True)
            area.setWidget(page)
            area.viewport().setAutoFillBackground(False)
            page.setAutoFillBackground(False)
            self.pages.addWidget(area)
        self.nav.idClicked.connect(self.pages.setCurrentIndex)
        side.addStretch()
        side.addWidget(QLabel("Developed by MST Team", objectName="muted"))
        body.addLayout(side)
        main = QVBoxLayout()
        main.addWidget(self.pages, 1)
        main.addWidget(self.start)  # outside the scroll area, so always visible
        body.addLayout(main, 1)
        root.addLayout(body)

    def _page(self, title):
        page = QWidget()
        box = QVBoxLayout(page)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(12)
        box.addWidget(QLabel(title, objectName="title"))
        return page, box

    def _choices(self, names):
        group, buttons = QButtonGroup(self), []
        for i, name in enumerate(names):
            b = Button(name)
            b.setCheckable(True)
            b.setChecked(i == 0)
            group.addButton(b, i)
            buttons.append(b)
        return group, buttons

    def _spin(self, low, high, value, suffix=""):
        s = QSpinBox(minimum=low, maximum=high, value=value, suffix=suffix)
        s.setButtonSymbols(QSpinBox.NoButtons)
        return s

    def _clicker_page(self):
        page, box = self._page("Clicker")
        self.counter = QLabel("0", objectName="counter")
        self.status = QLabel("Ready", objectName="muted")
        hero = Panel("Clicks")
        hero.box.addWidget(self.counter)
        hero.box.addWidget(self.status)
        box.addWidget(hero)
        self.controls = QWidget()
        grid = QGridLayout(self.controls)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(12)

        mouse = Panel("Mouse button")
        self.button, buttons = self._choices(engine.FLAGS)
        mouse.row(*buttons)
        timing = Panel("Click interval")
        self.interval = self._spin(1, 3600000, 100, " ms")
        timing.row(self.interval)
        self.cps = QLabel(objectName="muted")
        timing.box.addWidget(self.cps)
        self.interval.valueChanged.connect(self.show_cps)
        amount = Panel("Click count")
        self.mode, modes = self._choices(("Unlimited", "Fixed"))
        self.limit = self._spin(1, 10000000, 100, " clicks")
        self.limit.setEnabled(False)
        modes[1].toggled.connect(self.limit.setEnabled)
        amount.row(*modes)
        amount.row(self.limit)
        where = Panel("Position")
        self.place, places = self._choices(("At cursor", "Marked points"))
        where.row(*places)
        self.points_note = QLabel(objectName="muted")
        self.points_note.setWordWrap(True)
        where.box.addWidget(self.points_note)
        mark, clear = Button("Mark on screen"), Button("Clear points")
        mark.clicked.connect(self.mark)
        clear.clicked.connect(lambda: self.set_points([]))
        where.row(mark)
        where.row(clear)
        profile = Panel("Profile")
        self.profile = QComboBox(editable=True, insertPolicy=QComboBox.NoInsert)
        self.profile.addItems(sorted(self.profiles))
        self.profile.setCurrentIndex(-1)
        self.profile.setMinimumWidth(220)
        self.profile.textActivated.connect(self.load_profile)
        save, delete = Button("Save"), Button("Delete")
        save.clicked.connect(self.save_profile)
        delete.clicked.connect(self.delete_profile)
        profile.row(self.profile, save, delete)
        how = Panel("Shortcut mode")
        self.trigger, modes2 = self._choices(("Press to toggle", "Hold to click"))
        how.row(*modes2)
        grid.addWidget(profile, 0, 0, 1, 2)
        for panel, pos in ((mouse, (1, 0)), (timing, (1, 1)), (amount, (2, 0)), (where, (2, 1))):
            grid.addWidget(panel, *pos)
        grid.addWidget(how, 3, 0, 1, 2)
        box.addWidget(self.controls)
        box.addStretch()
        self.start = Button("Start clicking", "primary")
        self.start.clicked.connect(lambda: self.toggle(self.delay.value()))
        return page

    def _stats_page(self):
        page, box = self._page("Statistics")
        panel = Panel("This session")
        self.stats = []
        for name in ("Total clicks", "Runs started", "Active time", "Average clicks per second", "Last run"):
            value = QLabel("0")
            self.stats.append(value)
            panel.row(QLabel(name, objectName="muted"), None, value)
        box.addWidget(panel)
        box.addStretch()
        return page

    def _settings_page(self):
        page, box = self._page("Settings")
        panel_keys = Panel("Global shortcuts")
        self.key_buttons = []
        for i, title in enumerate(("Start or stop", "Capture position")):
            b = Button()
            b.clicked.connect(lambda _=False, i=i: self.start_binding(i))
            self.key_buttons.append(b)
            keys_row = (QLabel(title), None, b)
            panel_keys.row(*keys_row)
        self.key_note = QLabel(objectName="muted")
        panel_keys.box.addWidget(self.key_note)
        app = Panel("Application")
        lang = QComboBox()
        lang.addItems(NAMES)
        lang.setCurrentIndex(CODES.index(self.language))
        lang.currentIndexChanged.connect(self.set_language)
        app.row(QLabel("Language"), None, lang)
        self.delay = self._spin(1, 30, 3, " s")
        app.row(QLabel("Delay after pressing Start"), None, self.delay)
        self.on_top, self.ambient = QCheckBox("Keep window on top"), QCheckBox("Ambient light follows the mouse")
        self.ambient.setChecked(True)
        app.row(self.on_top)
        app.row(self.ambient)
        if not ctypes.windll.shell32.IsUserAnAdmin():
            admin = Button("Restart as administrator")
            admin.clicked.connect(self.elevate)
            app.row(admin)
        self.update_note = QLabel(objectName="muted")
        check, self.download = Button("Check for updates"), Button("Download update")
        check.clicked.connect(self.check_now)
        self.download.clicked.connect(lambda: webbrowser.open(self.update_state[1]))
        self.download.hide()
        app.row(check, self.download)
        app.box.addWidget(self.update_note)
        box.addWidget(panel_keys)
        box.addWidget(app)
        box.addStretch()
        self.on_top.toggled.connect(self._apply_top)
        return page

    # Language
    def t(self, text, **args):
        return translate(self.language, text, **args)

    def say(self, text, **args):
        self.message = (text, args)
        self.status.setText(self.t(text, **args))

    def set_language(self, index):
        self.language = CODES[index]
        self.cfg.setValue("language", self.language)
        self.retranslate()

    def retranslate(self):
        for widget, source in self.texts:
            widget.setText(self.t(source))
            widget.updateGeometry()
        for spin, suffix in ((self.interval, " ms"), (self.delay, " s"), (self.limit, " clicks")):
            spin.setSuffix(self.t(suffix))
        self.say(self.message[0], **self.message[1])
        self.profile.lineEdit().setPlaceholderText(self.t("Profile name"))
        self.set_points(self.points)
        self.show_update()
        self.show_cps()
        self.refresh_keys()

    # Actions
    def elevate(self):
        args = sys.argv[1:] if getattr(sys, "frozen", False) else sys.argv
        line = subprocess.list2cmdline(args)
        if ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, line, os.getcwd(), 1) > 32:
            self.close()

    # Shortcuts
    def show_cps(self):
        self.cps.setText(f"({round(1000 / self.interval.value(), 2):g} CPS)")

    def key_name(self, i):
        return keys.label(self.binds[i])

    def refresh_keys(self):
        for i, b in enumerate(self.key_buttons):
            b.setText(self.t("Press a key or mouse button (Esc cancels)") if self.binding == i else self.key_name(i))
            b.updateGeometry()
        same = sorted(self.binds[0]) == sorted(self.binds[1])
        self.key_note.setText(self.t("The two shortcuts must be different." if same else "Shortcuts are active."))
        self.set_points(self.points)

    def start_binding(self, i):
        self.binding = i
        self.refresh_keys()

    def poll_keys(self):
        if self.binding is not None:
            found = keys.capture()
            if found:
                if found[-1] != 0x1B:  # Esc cancels
                    self.binds[self.binding] = found
                    self.cfg.setValue(f"bind{self.binding}", json.dumps(found))
                self.binding, self.was_down = None, [True, True]
                self.refresh_keys()
            return
        if self.holding and not keys.held(self.binds[0]):
            self.holding = False
            self.clicker.stop()
        typing = self.isActiveWindow() and isinstance(QApplication.focusWidget(), (QLineEdit, QSpinBox))
        for i, action in enumerate((self.hotkey, self.capture)):
            now = keys.pressed(self.binds[i])
            fkey = 0x70 <= self.binds[i][-1] <= 0x87
            if now and not self.was_down[i] and (fkey or not typing):
                action()
            self.was_down[i] = now

    def toggle(self, delay):
        if self.clicker.running:
            self.clicker.stop()
            return
        if 0x04 in self.binds[0] and self.button.checkedId() == 2:
            self.say("Middle click cannot be both the shortcut and the clicked button.")
            return
        if self.place.checkedId() and not self.points:
            self.say("Mark at least one point first.")
            return
        for spin in (self.interval, self.limit):
            spin.interpretText()
        self.clicker.own_window = int(self.winId())
        self.clicker.start(list(engine.FLAGS)[self.button.checkedId()], self.interval.value(),
                           self.limit.value() if self.mode.checkedId() else 0,
                           list(self.points) if self.place.checkedId() else None, delay)
        self.was_running, self.runs = True, self.runs + 1
        self.began = engine.time.perf_counter() + delay

    def capture(self):
        if not self.clicker.running and not self.picker:
            self.set_points(self.points + [engine.cursor_pos()])
            self.place.button(1).setChecked(True)

    def set_points(self, points):
        self.points = [tuple(p) for p in points]
        self.points_note.setText(self.t("{n} points. {key} adds one at the cursor.", n=len(self.points), key=self.key_name(1)))

    def mark(self):
        self.setWindowOpacity(0)
        self.picker = Picker(self.t("Left click to add points. Right click or Esc to finish."), self.marked)

    def marked(self, points):
        self.picker = None
        self.setWindowOpacity(1)
        if points:
            self.set_points(points)
            self.place.button(1).setChecked(True)

    def hotkey(self):
        if self.picker:
            return
        if not self.trigger.checkedId():
            self.toggle(0)
        elif not self.clicker.running:
            self.toggle(0)
            self.holding = self.clicker.running

    def _profile_fields(self):
        return {k: v for k, v in self._fields().items() if k in ("button", "interval", "mode", "limit", "place", "trigger")}

    def save_profile(self):
        name = self.profile.currentText().strip()
        if not name:
            return
        self.interval.interpretText()
        self.limit.interpretText()
        data = {k: self._get(f) for k, f in self._profile_fields().items()}
        self.profiles[name] = dict(data, points=self.points)
        if self.profile.findText(name) < 0:
            self.profile.addItem(name)
        self.profile.setCurrentText(name)
        self.cfg.setValue("profiles", json.dumps(self.profiles))

    def load_profile(self, name):
        data = self.profiles.get(name)
        if data:
            for k, f in self._profile_fields().items():
                self._set(f, data[k])
            self.set_points(data["points"])

    def delete_profile(self):
        name = self.profile.currentText()
        if self.profiles.pop(name, None) is not None:
            self.profile.removeItem(self.profile.findText(name))
            self.profile.setCurrentIndex(-1)
            self.cfg.setValue("profiles", json.dumps(self.profiles))

    def check_now(self):
        self.found.clear()
        self.update_state = "Checking..." if check_update(self.found) else "Updates are not set up in this build."
        self.show_update()

    def show_update(self):
        state = self.update_state
        newer = isinstance(state, tuple)
        self.download.setVisible(newer)
        self.update_note.setText(self.t("Version {v} is available.", v=state[0]) if newer else self.t(state or ""))

    def _tick(self):
        if self.found:
            result = self.found.pop()
            self.update_state = {"latest": "You have the latest version.", "error": "Could not check for updates."}.get(result, result) if isinstance(result, str) else result
            self.show_update()
        c, now = self.clicker, engine.time.perf_counter()
        running = c.running
        live = max(0, now - self.began) if self.was_running else 0
        if self.was_running:
            self.counter.setText(f"{c.count:,}")
            wait = self.began - now
            if wait > 0:
                self.say("Starting in {n} s. Move the mouse to the target.", n=int(wait) + 1)
            elif c.paused:
                self.say("Move the mouse off this window to begin.")
            else:
                self.say("Clicking. Press {key} to stop.", key=self.key_name(0))
            if not running:
                self.was_running = False
                self.total += c.count
                self.active += live
                self.last, live = c.count, 0
                self.say(c.error or "Stopped")
        self.controls.setEnabled(not running)
        self.start.setText(self.t("Stop clicking" if running else "Start clicking") + f"  ({self.key_name(0)})")
        total = self.total + (c.count if self.was_running else 0)
        secs = self.active + live
        values = (f"{total:,}", str(self.runs), self.t("{m} min {s} s", m=int(secs // 60), s=int(secs % 60)),
                  f"{total / secs:.1f}" if secs else "0", f"{self.last:,}" + self.t(" clicks"))
        for label, value in zip(self.stats, values):
            label.setText(value)
        if self.trigger.checkedId() and not running:
            self.start.setText(self.t("Hold {key} to click", key=self.key_name(0)))
        self.start.setEnabled(running or not self.trigger.checkedId())
        target = QPointF(self.mapFromGlobal(QCursor.pos()))
        if self.ambient.isChecked() and (target - self.light).manhattanLength() > 1:
            self.light += (target - self.light) * .15
        self.update()

    # Settings persistence
    def _fields(self):
        return dict(interval=self.interval, limit=self.limit, delay=self.delay, trigger=self.trigger,
                    button=self.button,
                    mode=self.mode, place=self.place, on_top=self.on_top, ambient=self.ambient)

    def _get(self, f):
        if isinstance(f, QSpinBox): return f.value()
        if isinstance(f, QComboBox): return f.currentIndex()
        if isinstance(f, QButtonGroup): return f.checkedId()
        return int(f.isChecked())

    def _set(self, f, v):
        if isinstance(f, QSpinBox): f.setValue(v)
        elif isinstance(f, QComboBox): f.setCurrentIndex(v)
        elif isinstance(f, QButtonGroup): f.button(v).setChecked(True)
        else: f.setChecked(bool(v))

    def _load(self):
        for name, f in self._fields().items():
            if self.cfg.contains(name):
                self._set(f, int(self.cfg.value(name)))
        self.points = [tuple(p) for p in json.loads(self.cfg.value("points", "[]"))]

    def closeEvent(self, e):
        self.clicker.stop()
        for name, f in self._fields().items():
            self.cfg.setValue(name, self._get(f))
        self.cfg.setValue("points", json.dumps(self.points))
        e.accept()

    # Window behaviour
    def _apply_top(self, on):
        # SetWindowPos keeps the native handle; changing Qt flags would recreate it
        engine.user32.SetWindowPos(wintypes.HWND(int(self.winId())), wintypes.HWND(-1 if on else -2), 0, 0, 0, 0, 0x13)

    def showEvent(self, e):
        self._apply_top(self.on_top.isChecked())

    def toggle_max(self):
        self.showNormal() if self.isMaximized() else self.showMaximized()

    def eventFilter(self, obj, e):
        if (e.type() == QEvent.MouseButtonPress and e.button() == Qt.LeftButton
                and isinstance(obj, QWidget) and obj.window() is self and not self.isMaximized()):
            p, edges = self.mapFromGlobal(e.globalPosition().toPoint()), Qt.Edge(0)
            if p.x() < 7: edges |= Qt.LeftEdge
            if p.x() > self.width() - 7: edges |= Qt.RightEdge
            if p.y() < 7: edges |= Qt.TopEdge
            if p.y() > self.height() - 7: edges |= Qt.BottomEdge
            if edges:
                self.windowHandle().startSystemResize(edges)
                return True
        return False

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton and e.position().y() < 44:
            self.windowHandle().startSystemMove()

    def mouseDoubleClickEvent(self, e):
        if e.position().y() < 44:
            self.toggle_max()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(.5, .5, -.5, -.5)
        radius = 0 if self.isMaximized() else 12
        path = QPainterPath()
        path.addRoundedRect(r, radius, radius)
        p.fillPath(path, QColor("#000000"))
        if self.ambient.isChecked():
            glow = QRadialGradient(self.light, 260)
            glow.setColorAt(0, QColor(255, 255, 255, 18))
            glow.setColorAt(1, QColor(255, 255, 255, 0))
            p.fillPath(path, glow)
        p.setPen(QPen(QColor(255, 255, 255, 45), 1))
        p.drawPath(path)
