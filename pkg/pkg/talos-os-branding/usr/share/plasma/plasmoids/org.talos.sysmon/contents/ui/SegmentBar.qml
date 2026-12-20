// Сегментированная шкала в стиле HUD: жёлтые сегменты, у верхнего предела — красные.
import QtQuick
import org.kde.kirigami as Kirigami

Row {
    id: bar
    property real value: 0          // 0..100
    property int segments: 24
    property real warnAt: 85
    property color accent: Kirigami.Theme.highlightColor
    property color warn: "#E5484D"
    spacing: 2
    height: Kirigami.Units.smallSpacing * 2

    Repeater {
        model: bar.segments
        Rectangle {
            readonly property real edge: (index + 1) * 100 / bar.segments
            width: Math.max(2, (bar.width - bar.spacing * (bar.segments - 1)) / bar.segments)
            height: bar.height
            color: bar.value >= edge - 100 / bar.segments / 2
                   ? (edge > bar.warnAt ? bar.warn : bar.accent)
                   : Qt.rgba(Kirigami.Theme.textColor.r, Kirigami.Theme.textColor.g, Kirigami.Theme.textColor.b, 0.13)
            Behavior on color { ColorAnimation { duration: Kirigami.Units.shortDuration } }
        }
    }
}
