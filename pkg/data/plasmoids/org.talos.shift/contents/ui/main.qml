// Talos Shift — часы рабочего стола в HUD-стиле Talos OS и переключатель смены:
// DAY SHIFT / NIGHT SHIFT меняет всю тему (схему, Plasma-тему, окна, иконки) через talos-theme.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PC3
import org.kde.plasma.plasma5support as P5Support
import org.kde.kirigami as Kirigami

PlasmoidItem {
    id: root

    readonly property color accent: Kirigami.Theme.highlightColor
    readonly property color dim: Qt.rgba(Kirigami.Theme.textColor.r, Kirigami.Theme.textColor.g, Kirigami.Theme.textColor.b, 0.55)
    readonly property string mono: "JetBrains Mono"
    // ночная смена = тёмная схема: определяем по яркости фона темы
    readonly property bool night: (0.299 * Kirigami.Theme.backgroundColor.r + 0.587 * Kirigami.Theme.backgroundColor.g
                                   + 0.114 * Kirigami.Theme.backgroundColor.b) < 0.5
    property date now: new Date()
    property bool switching: false

    // настройки (contents/config/main.xml)
    readonly property var cfg: Plasmoid.configuration
    readonly property bool h12: cfg.hourFormat === 12
    readonly property string sep: cfg.timeSeparator || ":"
    readonly property string secMode: cfg.secondsMode || "top"
    readonly property bool sepVisible: !cfg.blinkSeparator || root.now.getSeconds() % 2 === 0
    function two(n) { return String(n).padStart(2, "0") }
    readonly property string hoursText: {
        let h = root.now.getHours()
        if (h12) h = h % 12 || 12
        return cfg.leadingZero ? two(h) : String(h)
    }
    readonly property string ampm: root.now.getHours() < 12 ? "AM" : "PM"
    function dateText(d) {
        const y = String(d.getFullYear()), m = two(d.getMonth() + 1), dd = two(d.getDate()), s = cfg.dateSeparator || "-"
        switch (cfg.dateOrder) {
        case "dmy": return dd + s + m + s + y
        case "mdy": return m + s + dd + s + y
        default: return y + s + m + s + dd
        }
    }

    preferredRepresentation: fullRepresentation
    Plasmoid.backgroundHints: PlasmaCore.Types.DefaultBackground | PlasmaCore.Types.ConfigurableBackground

    Timer { interval: 1000; running: true; repeat: true; triggeredOnStart: true; onTriggered: root.now = new Date() }

    // запуск talos-theme (сеанс пользователя, без root)
    P5Support.DataSource {
        id: exec
        engine: "executable"
        onNewData: (source, data) => {
            disconnectSource(source)
            if (source.startsWith("talos-theme ")) root.switching = false
        }
    }
    function setShift(dark) {
        if (root.switching) return
        root.switching = true
        exec.connectSource("talos-theme " + (dark ? "dark" : "light"))
    }

    // номер недели ISO 8601
    function isoWeek(d) {
        const t = new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()))
        const day = t.getUTCDay() || 7
        t.setUTCDate(t.getUTCDate() + 4 - day)
        const y0 = new Date(Date.UTC(t.getUTCFullYear(), 0, 1))
        return Math.ceil(((t - y0) / 86400000 + 1) / 7)
    }

    fullRepresentation: Item {
        Layout.minimumWidth: Kirigami.Units.gridUnit * 14
        Layout.minimumHeight: Kirigami.Units.gridUnit * 8
        Layout.preferredWidth: Kirigami.Units.gridUnit * 17
        Layout.preferredHeight: Kirigami.Units.gridUnit * 9.5

        ColumnLayout {
            anchors.fill: parent
            anchors.margins: Kirigami.Units.smallSpacing
            spacing: Kirigami.Units.smallSpacing

            RowLayout {
                Layout.fillWidth: true
                Rectangle { width: 4; Layout.fillHeight: true; color: root.accent }
                PC3.Label {
                    text: (root.night ? "NIGHT" : "DAY") + " SHIFT // " + root.dateText(root.now)
                    font.family: "Oswald"; font.pixelSize: 17; font.weight: Font.Medium; font.letterSpacing: 1
                }
                Item { Layout.fillWidth: true }
                PC3.Label {
                    text: "W" + String(root.isoWeek(root.now)).padStart(2, "0")
                    font.family: root.mono; font.pixelSize: Kirigami.Theme.smallFont.pixelSize; color: root.dim
                }
            }

            // время: часы и минуты крупно, секунды — жёлтым (положение — в настройках)
            FontMetrics { id: fmBig; font.family: root.mono; font.bold: true; font.pixelSize: Kirigami.Units.gridUnit * 3.2 }
            FontMetrics { id: fmSmall; font.family: root.mono; font.bold: true; font.pixelSize: Kirigami.Units.gridUnit * 1.3 }
            // высота цифры над базовой линией (tightBoundingRect.y < 0) — чтобы выровнять верх цифр
            TextMetrics { id: tmBig; font: fmBig.font; text: "0" }
            TextMetrics { id: tmSmall; font: fmSmall.font; text: "0" }
            RowLayout {
                Layout.fillWidth: true
                spacing: 0
                readonly property color secColor: Qt.darker(root.accent, root.night ? 1.0 : 1.35)
                PC3.Label {
                    text: root.hoursText
                    font: fmBig.font
                    Layout.alignment: Qt.AlignBottom
                }
                PC3.Label {
                    text: root.sep
                    font: fmBig.font
                    opacity: root.sepVisible ? 1 : 0.15
                    Layout.alignment: Qt.AlignBottom
                }
                PC3.Label {
                    text: root.two(root.now.getMinutes())
                    font: fmBig.font
                    Layout.alignment: Qt.AlignBottom
                }
                // секунды тем же размером
                PC3.Label {
                    visible: root.secMode === "inline"
                    text: root.sep + root.two(root.now.getSeconds())
                    font: fmBig.font
                    color: parent.secColor
                    Layout.alignment: Qt.AlignBottom
                }
                // маленькие секунды и AM/PM: столбик, выровненный по верху цифр или по базовой линии
                ColumnLayout {
                    visible: root.secMode === "top" || root.secMode === "baseline" || root.h12
                    spacing: 0
                    Layout.alignment: root.secMode === "baseline" ? Qt.AlignBottom : Qt.AlignTop
                    // верх заглавных/цифр крупного и мелкого шрифта совпадает
                    Layout.topMargin: root.secMode === "baseline" ? 0
                        : (fmBig.ascent + tmBig.tightBoundingRect.y) - (fmSmall.ascent + tmSmall.tightBoundingRect.y)
                    // базовые линии совпадают
                    Layout.bottomMargin: root.secMode === "baseline" ? fmBig.descent - fmSmall.descent : 0
                    Layout.leftMargin: Kirigami.Units.smallSpacing / 2
                    PC3.Label {
                        visible: root.secMode === "top" || root.secMode === "baseline"
                        text: root.sep + root.two(root.now.getSeconds())
                        font: fmSmall.font
                        color: parent.parent.secColor
                    }
                    PC3.Label {
                        visible: root.h12
                        text: root.ampm
                        font.family: root.mono; font.bold: true
                        font.pixelSize: Kirigami.Theme.smallFont.pixelSize
                        color: root.dim
                    }
                }
                Item { Layout.fillWidth: true }
            }
            PC3.Label {
                text: Qt.formatDate(root.now, "dddd, d MMMM").toUpperCase()
                font.family: root.mono; font.pixelSize: Kirigami.Theme.smallFont.pixelSize; color: root.dim
            }

            // шкала суток: где мы сейчас между 00:00 и 24:00
            Item {
                Layout.fillWidth: true
                Layout.preferredHeight: Kirigami.Units.smallSpacing * 2
                readonly property real frac: (root.now.getHours() * 60 + root.now.getMinutes()) / 1440
                Rectangle { anchors.fill: parent; color: root.dim; opacity: 0.2 }
                Rectangle { width: parent.width * parent.frac; height: parent.height; color: root.accent }
                Repeater {   // засечки каждые 6 часов
                    model: 3
                    Rectangle { x: parent.width * (index + 1) / 4; width: 1; height: parent.height; color: Kirigami.Theme.backgroundColor }
                }
            }

            Item { Layout.fillHeight: true }

            // переключатель смены
            RowLayout {
                Layout.fillWidth: true
                PC3.Button {
                    text: "DAY"
                    icon.name: "weather-clear"
                    checked: !root.night            // только отображение текущей смены
                    enabled: !root.switching
                    onClicked: root.setShift(false)
                    Layout.fillWidth: true
                }
                PC3.Button {
                    text: "NIGHT"
                    icon.name: "weather-clear-night"
                    checked: root.night
                    enabled: !root.switching
                    onClicked: root.setShift(true)
                    Layout.fillWidth: true
                }
                PC3.Button {
                    icon.name: "talos-onboarding"
                    Accessible.name: "Оформление Talos OS"
                    QQC2.ToolTip.text: "Endministrator Onboarding"
                    QQC2.ToolTip.visible: hovered
                    enabled: !root.switching
                    onClicked: exec.connectSource("talos-onboarding")
                }
            }
        }
    }
}
