import os, sys, tempfile, traceback
from PySide6.QtGui import QIcon, QFont
from PySide6.QtWidgets import QApplication, QMessageBox
from mst.widgets import asset
from mst.window import MainWindow
from mst.features import Splash

def report(kind, value, trace):
    """Show unexpected errors and keep a log, also in the windowed EXE."""
    text = "".join(traceback.format_exception(kind, value, trace))
    log = os.path.join(tempfile.gettempdir(), "mst_clicker_error.log")
    with open(log, "a", encoding="utf-8") as f:
        f.write(text)
    QMessageBox.critical(None, "MST Clicker", f"{value}\n\nDetails: {log}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setOrganizationName("MST Team")
    app.setApplicationName("MST Clicker")
    app.setFont(QFont("Segoe UI", 10))
    app.setWindowIcon(QIcon(asset("logo.png")))
    sys.excepthook = report
    windows = []
    def launch():
        windows.append(MainWindow())
        windows[0].show()
    splash = Splash(launch)
    splash.show()
    sys.exit(app.exec())
