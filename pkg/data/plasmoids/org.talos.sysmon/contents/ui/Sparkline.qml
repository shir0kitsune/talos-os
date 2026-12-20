// История значения (0..100) столбиками: последние N замеров, самый свежий — справа.
import QtQuick
import org.kde.kirigami as Kirigami

Item {
    id: spark
    property var history: []        // массив чисел 0..100
    property int count: 48
    property color accent: Kirigami.Theme.highlightColor

    Rectangle {                     // базовая линия
        anchors { left: parent.left; right: parent.right; bottom: parent.bottom }
        height: 1
        color: Qt.rgba(Kirigami.Theme.textColor.r, Kirigami.Theme.textColor.g, Kirigami.Theme.textColor.b, 0.25)
    }
    Row {
        anchors.fill: parent
        spacing: 1
        Repeater {
            model: spark.count
            Item {
                width: (spark.width - (spark.count - 1)) / spark.count
                height: spark.height
                readonly property int src: spark.history.length - spark.count + index
                readonly property real v: src >= 0 ? spark.history[src] : 0
                Rectangle {
                    anchors.bottom: parent.bottom
                    width: parent.width
                    height: Math.max(1, parent.height * v / 100)
                    color: spark.accent
                    opacity: 0.35 + 0.65 * (index + 1) / spark.count
                }
            }
        }
    }
}
