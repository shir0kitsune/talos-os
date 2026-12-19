import QtQuick 2.0
import calamares.slideshow 1.0

Presentation {
    id: presentation
    Timer {
        interval: 7000; running: presentation.activatedInCalamares; repeat: true
        onTriggered: presentation.goToNextSlide()
    }

    function slide(title, body) { return { t: title, b: body } }

    Slide {
        Rectangle { anchors.fill: parent; color: "#EDEDE8"
            Rectangle { width: 10; height: parent.height; color: "#FFE600" }
            Column { anchors.centerIn: parent; spacing: 16
                Text { text: "WELCOME, ENDMINISTRATOR"; font.pixelSize: 30; font.bold: true; font.family: "monospace"; color: "#0F0F10" }
                Text { text: "Talos OS разворачивает ваш узел AIC.\nЭто займёт несколько минут."; font.pixelSize: 16; color: "#0F0F10" }
            }
        }
    }
    Slide {
        Rectangle { anchors.fill: parent; color: "#EDEDE8"
            Rectangle { width: 10; height: parent.height; color: "#FFE600" }
            Column { anchors.centerIn: parent; spacing: 16
                Text { text: "DAY SHIFT / NIGHT SHIFT"; font.pixelSize: 30; font.bold: true; font.family: "monospace"; color: "#0F0F10" }
                Text { text: "Светлая и тёмная смены переключаются командой\ntalos-theme light | dark"; font.pixelSize: 16; color: "#0F0F10" }
            }
        }
    }
    Slide {
        Rectangle { anchors.fill: parent; color: "#EDEDE8"
            Rectangle { width: 10; height: parent.height; color: "#FFE600" }
            Column { anchors.centerIn: parent; spacing: 16
                Text { text: "MOOD LOADOUT"; font.pixelSize: 30; font.bold: true; font.family: "monospace"; color: "#0F0F10" }
                Text { text: "Программы под настроение — игры, код, творчество —\nможно добавить позже: приложение «Mood Loadout»."; font.pixelSize: 16; color: "#0F0F10" }
            }
        }
    }
    function onActivate() {}
    function onLeave() {}
}
