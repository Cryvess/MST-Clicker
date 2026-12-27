"""Windows input: clicking, cursor position, global hotkeys."""
import ctypes, threading, time
from ctypes import wintypes as w

user32, winmm = ctypes.windll.user32, ctypes.windll.winmm
FLAGS = {"Left": (0x02, 0x04), "Right": (0x08, 0x10), "Middle": (0x20, 0x40)}

class MOUSEINPUT(ctypes.Structure):
    _fields_ = [("dx", w.LONG), ("dy", w.LONG), ("data", w.DWORD),
                ("flags", w.DWORD), ("time", w.DWORD), ("extra", ctypes.c_size_t)]

class INPUT(ctypes.Structure):
    _fields_ = [("type", w.DWORD), ("mi", MOUSEINPUT)]

user32.WindowFromPoint.argtypes, user32.WindowFromPoint.restype = [w.POINT], w.HWND
user32.GetAncestor.argtypes, user32.GetAncestor.restype = [w.HWND, w.UINT], w.HWND

def over_window(hwnd):
    return user32.GetAncestor(user32.WindowFromPoint(w.POINT(*cursor_pos())), 2) == hwnd

def cursor_pos():
    p = w.POINT()
    user32.GetCursorPos(ctypes.byref(p))
    return p.x, p.y

class Clicker:
    def __init__(self):
        self.count = 0
        self.running = False
        self.error = ""
        self.paused = False
        self.own_window = 0
        self._stop = threading.Event()

    def start(self, button, interval_ms, limit, points, delay):
        if self.running:
            return
        self.count, self.error, self.running = 0, "", True
        self._stop = threading.Event()
        args = (self._stop, button, interval_ms / 1000, limit, points, delay)
        threading.Thread(target=self._run, args=args, daemon=True).start()

    def stop(self):
        self._stop.set()
        self.running = False

    def _run(self, stop, button, interval, limit, points, delay):
        down, up = FLAGS[button]
        press, release = INPUT(0, MOUSEINPUT(flags=down)), INPUT(0, MOUSEINPUT(flags=up))
        send = lambda event: user32.SendInput(1, ctypes.byref(event), ctypes.sizeof(INPUT)) == 1
        hold = min(.01, interval / 2)  # many games miss a zero-length click
        winmm.timeBeginPeriod(1)
        try:
            if stop.wait(delay):
                return
            due = time.perf_counter()
            while not stop.is_set():
                # never click our own Stop button
                self.paused = not points and over_window(self.own_window)
                if self.paused:
                    stop.wait(.05)
                    continue
                if points:
                    user32.SetCursorPos(*points[self.count % len(points)])
                    send(INPUT(0, MOUSEINPUT(flags=0x01)))  # lets the target notice the move
                    if stop.wait(min(.015, interval / 4)):
                        break
                sent = send(press)
                stop.wait(hold)
                if not (send(release) and sent):
                    self.error = "Windows blocked the click. Try running as administrator."
                    break
                self.count += 1
                if limit and self.count >= limit:
                    break
                due = max(due + interval, time.perf_counter())
                stop.wait(due - time.perf_counter())
        finally:
            winmm.timeEndPeriod(1)
            if stop is self._stop:
                self.running = False

