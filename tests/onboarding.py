"""Headless Qt smoke test. Never runs the system helpers or writes first-run state."""
import os
from pathlib import Path
import runpy

os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ["QT_QUICK_BACKEND"] = "software"

from PySide6.QtCore import QUrl, Qt, QObject
from PySide6.QtGui import QGuiApplication, QFontDatabase
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuick import QQuickItem
from PySide6.QtTest import QTest

data = Path(__file__).resolve().parents[1] / "pkg/data"
app = QGuiApplication([])
bridge = runpy.run_path(str(data / "bin/talos-onboarding"))["Controller"](True, False)
assert QFontDatabase.addApplicationFont(str(data / "fonts/Oswald-VF.ttf")) >= 0
engine = QQmlApplicationEngine()
engine.setInitialProperties(dict(bridge=bridge, initialLaunch=True, preview=False, live=False,
                                 space="100 ГиБ", dataRoot=QUrl.fromLocalFile(str(data)).toString() + "/"))
engine.load(QUrl.fromLocalFile(str(data / "share/talos/onboarding/Main.qml")))
window = engine.rootObjects()[0]

def click(key):
    button = window.findChild(QQuickItem, key)
    assert button and button.isVisible() and button.isEnabled(), key
    pos = button.mapToScene(button.boundingRect().center()).toPoint()
    QTest.mouseClick(window, Qt.LeftButton, Qt.NoModifier, pos)
    QTest.qWait(120)

window.resize(1080, 690)
QTest.qWait(150)
click("night")
click("keep")
assert window.property("night") and window.property("keep")
click("next")
assert window.property("systemPage")
bridge.done.emit("status", True, "unsupported")
assert not window.findChild(QQuickItem, "snapshot").isVisible()
bridge.done.emit("status", True, "available")
QTest.qWait(100)
click("snapshot")
assert window.findChild(QObject, "confirmSnap").property("visible")
QTest.keyClick(window, Qt.Key_Escape)
QTest.qWait(120)
click("back")
click("endfield")
click("day")
assert not window.property("perlica") and not window.property("night")
for _ in range(3):
    click("signal")
assert window.findChild(QObject, "archive").property("visible")
QTest.keyClick(window, Qt.Key_Escape)
window.resize(700, 500)
QTest.qWait(120)
click("perlica")
click("next")
bridge.done.emit("theme", False, "Test error")
assert window.property("error")
bridge.done.emit("theme", True, "OK")
assert window.property("complete") and not window.property("error")
assert not bridge.jobs
print("QML OK")
