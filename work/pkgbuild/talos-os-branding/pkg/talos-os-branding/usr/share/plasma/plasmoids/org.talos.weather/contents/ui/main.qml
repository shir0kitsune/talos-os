// Talos Weather — прогноз погоды в HUD-стиле Talos OS.
// Данные даёт talos-weather (MET Norway, как у GNOME Weather; местоположение по IP или из настроек), вывод — JSON.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PC3
import org.kde.plasma.plasma5support as P5Support
import org.kde.kirigami as Kirigami

PlasmoidItem {
    id: root

    readonly property color accent: Kirigami.Theme.highlightColor
    readonly property color dim: Qt.rgba(Kirigami.Theme.textColor.r, Kirigami.Theme.textColor.g, Kirigami.Theme.textColor.b, 0.55)
    readonly property bool night: (0.299 * Kirigami.Theme.backgroundColor.r + 0.587 * Kirigami.Theme.backgroundColor.g
                                   + 0.114 * Kirigami.Theme.backgroundColor.b) < 0.5
    readonly property color accentText: Qt.darker(accent, night ? 1.0 : 1.35)   // жёлтый, читаемый на светлом фоне
    readonly property string mono: "JetBrains Mono"

    readonly property var cfg: Plasmoid.configuration
    property var wx: null          // последний удачный ответ
    property string error: ""
    property bool loading: false

    readonly property var cur: wx ? wx.current : null
    readonly property string placeName: wx ? (wx.location || (wx.lat.toFixed(2) + ", " + wx.lon.toFixed(2))) : ""

    function deg(t) { return t === undefined || t === null ? "—" : Math.round(t) + "°" }
    function compass(d) {
        if (d === undefined || d === null) return ""
        return ["N", "NE", "E", "SE", "S", "SW", "W", "NW"][Math.round(d / 45) % 8]
    }
    function shq(s) { return "'" + String(s).replace(/'/g, "'\\''") + "'" }

    switchWidth: Kirigami.Units.gridUnit * 12
    switchHeight: Kirigami.Units.gridUnit * 8
    Plasmoid.backgroundHints: PlasmaCore.Types.DefaultBackground | PlasmaCore.Types.ConfigurableBackground
    Plasmoid.icon: cur ? cur.icon : "weather-none-available"
    toolTipMainText: wx ? placeName + "  " + deg(cur.temp) : i18n("Weather")
    toolTipSubText: wx ? cur.label + (wx.stale ? " · " + i18n("offline, data from %1", wx.updated) : "")
                       : (error ? error : i18n("Loading…"))

    Plasmoid.contextualActions: [
        PlasmaCore.Action {
            text: i18n("Refresh")
            icon.name: "view-refresh"
            onTriggered: root.refresh()
        }
    ]

    // ---------------------------------------------------------------- данные
    P5Support.DataSource {
        id: exec
        engine: "executable"
        onNewData: (source, data) => {
            disconnectSource(source)
            root.loading = false
            try {
                const r = JSON.parse(data["stdout"])
                if (r.error) root.error = r.error
                else { root.wx = r; root.error = "" }
            } catch (e) {
                root.error = i18n("No data from talos-weather")
            }
        }
    }
    function refresh() {
        if (loading) return
        loading = true
        const manual = cfg.locationMode === "manual" && (cfg.latitude !== 0 || cfg.longitude !== 0)
        exec.connectSource(manual
            ? "talos-weather " + cfg.latitude.toFixed(4) + " " + cfg.longitude.toFixed(4) + " " + shq(cfg.locationName)
            : "talos-weather auto")
    }
    Timer {
        interval: Math.max(10, root.cfg.updateMinutes) * 60000
        running: true; repeat: true; triggeredOnStart: true
        onTriggered: root.refresh()
    }
    Connections {
        target: Plasmoid.configuration
        function onLocationModeChanged() { root.refresh() }
        function onLatitudeChanged() { root.refresh() }
        function onLongitudeChanged() { root.refresh() }
        function onLocationNameChanged() { root.refresh() }
    }

    // ---------------------------------------------------------------- панель: значок + температура
    compactRepresentation: MouseArea {
        Layout.minimumWidth: row.implicitWidth
        Layout.preferredWidth: row.implicitWidth
        hoverEnabled: true
        onClicked: root.expanded = !root.expanded
        RowLayout {
            id: row
            anchors.centerIn: parent
            spacing: Kirigami.Units.smallSpacing
            Kirigami.Icon {
                source: Plasmoid.icon
                Layout.preferredWidth: Kirigami.Units.iconSizes.smallMedium
                Layout.preferredHeight: Kirigami.Units.iconSizes.smallMedium
            }
            PC3.Label {
                text: root.cur ? root.deg(root.cur.temp) : "…"
                font.family: root.mono
            }
        }
    }

    // ---------------------------------------------------------------- рабочий стол / всплывающее окно
    fullRepresentation: Item {
        Layout.minimumWidth: Kirigami.Units.gridUnit * 16
        Layout.minimumHeight: Kirigami.Units.gridUnit * (root.cfg.showForecast ? 17 : 8)
        Layout.preferredWidth: Kirigami.Units.gridUnit * 19
        Layout.preferredHeight: Kirigami.Units.gridUnit * (root.cfg.showForecast ? 20 : 9)

        // нет данных
        ColumnLayout {
            anchors.centerIn: parent
            visible: !root.wx
            spacing: Kirigami.Units.smallSpacing
            Kirigami.Icon { source: "weather-none-available"; Layout.alignment: Qt.AlignHCenter
                            Layout.preferredWidth: Kirigami.Units.iconSizes.large; Layout.preferredHeight: Layout.preferredWidth }
            PC3.Label {
                Layout.alignment: Qt.AlignHCenter
                Layout.maximumWidth: Kirigami.Units.gridUnit * 15
                horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap
                text: root.loading ? i18n("Loading forecast…") : (root.error ? root.error : i18n("No data"))
                color: root.dim
            }
            PC3.Button { visible: !root.loading; Layout.alignment: Qt.AlignHCenter; text: i18n("Retry"); icon.name: "view-refresh"; onClicked: root.refresh() }
        }

        ColumnLayout {
            anchors.fill: parent
            anchors.margins: Kirigami.Units.smallSpacing
            spacing: Kirigami.Units.smallSpacing
            visible: !!root.wx

            // заголовок
            RowLayout {
                Layout.fillWidth: true
                Rectangle { width: 4; Layout.fillHeight: true; color: root.accent }
                PC3.Label {
                    Layout.fillWidth: true
                    elide: Text.ElideRight
                    text: "WEATHER // " + root.placeName.toUpperCase()
                    font.family: root.mono; font.bold: true; font.letterSpacing: 1
                }
                PC3.Label {
                    text: root.wx ? (root.wx.stale ? "OFFLINE " : "") + root.wx.updated : ""
                    font.family: root.mono; font.pixelSize: Kirigami.Theme.smallFont.pixelSize
                    color: root.wx && root.wx.stale ? Kirigami.Theme.negativeTextColor : root.dim
                }
            }

            // сейчас
            RowLayout {
                Layout.fillWidth: true
                spacing: Kirigami.Units.largeSpacing
                Kirigami.Icon {
                    source: root.cur ? root.cur.icon : ""
                    Layout.preferredWidth: Kirigami.Units.gridUnit * 3.5
                    Layout.preferredHeight: Layout.preferredWidth
                }
                ColumnLayout {
                    spacing: 0
                    PC3.Label {
                        text: root.cur ? root.deg(root.cur.temp) : ""
                        font.family: root.mono; font.bold: true
                        font.pixelSize: Kirigami.Units.gridUnit * 2.8
                    }
                    PC3.Label {
                        text: root.cur ? root.cur.label.toUpperCase() : ""
                        font.family: root.mono; font.pixelSize: Kirigami.Theme.smallFont.pixelSize
                        color: root.dim
                    }
                }
                Item { Layout.fillWidth: true }
                ColumnLayout {   // показатели
                    spacing: 0
                    Repeater {
                        model: root.cur ? [
                            ["WIND", Number(root.cur.wind).toFixed(1) + " m/s " + root.compass(root.cur.wind_dir)],
                            ["HUM", Math.round(root.cur.humidity) + "%"],
                            ["PRES", Math.round(root.cur.pressure) + " mmHg"],
                            ["PREC", Number(root.cur.precip).toFixed(1) + " mm"]
                        ] : []
                        delegate: RowLayout {
                            PC3.Label { text: modelData[0]; font.family: root.mono; font.pixelSize: Kirigami.Theme.smallFont.pixelSize; color: root.accentText
                                        Layout.preferredWidth: Kirigami.Units.gridUnit * 2.2 }
                            PC3.Label { text: modelData[1]; font.family: root.mono; font.pixelSize: Kirigami.Theme.smallFont.pixelSize }
                        }
                    }
                }
            }

            // почасовой (через 3 часа)
            Rectangle { visible: root.cfg.showForecast; Layout.fillWidth: true; height: 1; color: root.dim; opacity: 0.4 }
            RowLayout {
                visible: root.cfg.showForecast
                Layout.fillWidth: true
                Repeater {
                    model: root.wx ? root.wx.hourly : []
                    delegate: ColumnLayout {
                        Layout.fillWidth: true
                        spacing: 0
                        PC3.Label { Layout.alignment: Qt.AlignHCenter; text: modelData.time; font.family: root.mono
                                    font.pixelSize: Kirigami.Theme.smallFont.pixelSize; color: root.dim }
                        Kirigami.Icon { Layout.alignment: Qt.AlignHCenter; source: modelData.icon
                                        Layout.preferredWidth: Kirigami.Units.iconSizes.smallMedium; Layout.preferredHeight: Layout.preferredWidth }
                        PC3.Label { Layout.alignment: Qt.AlignHCenter; text: root.deg(modelData.temp); font.family: root.mono }
                    }
                }
            }

            // по дням: шкала мин–макс относительно всей недели
            Rectangle { visible: root.cfg.showForecast; Layout.fillWidth: true; height: 1; color: root.dim; opacity: 0.4 }
            ColumnLayout {
                id: daily
                visible: root.cfg.showForecast
                Layout.fillWidth: true
                spacing: 2
                readonly property var days: root.wx ? root.wx.daily : []
                readonly property real lo: days.length ? Math.min.apply(null, days.map(d => d.min)) : 0
                readonly property real hi: days.length ? Math.max.apply(null, days.map(d => d.max)) : 1
                Repeater {
                    model: daily.days
                    delegate: RowLayout {
                        Layout.fillWidth: true
                        PC3.Label { text: index === 0 ? "TODAY" : modelData.day; font.family: root.mono; font.bold: index === 0
                                    font.pixelSize: Kirigami.Theme.smallFont.pixelSize; Layout.preferredWidth: Kirigami.Units.gridUnit * 3 }
                        Kirigami.Icon { source: modelData.icon; Layout.preferredWidth: Kirigami.Units.iconSizes.small; Layout.preferredHeight: Layout.preferredWidth }
                        PC3.Label { text: root.deg(modelData.min); font.family: root.mono; color: root.dim
                                    horizontalAlignment: Text.AlignRight; Layout.preferredWidth: Kirigami.Units.gridUnit * 2 }
                        Item {
                            Layout.fillWidth: true
                            Layout.preferredHeight: Kirigami.Units.smallSpacing
                            readonly property real span: Math.max(1, daily.hi - daily.lo)
                            Rectangle { anchors.fill: parent; color: root.dim; opacity: 0.2 }
                            Rectangle {
                                x: parent.width * (modelData.min - daily.lo) / parent.span
                                width: Math.max(2, parent.width * (modelData.max - modelData.min) / parent.span)
                                height: parent.height
                                color: root.accent
                            }
                        }
                        PC3.Label { text: root.deg(modelData.max); font.family: root.mono; Layout.preferredWidth: Kirigami.Units.gridUnit * 2 }
                        PC3.Label { text: modelData.precip > 0 ? modelData.precip.toFixed(1) : ""; font.family: root.mono
                                    font.pixelSize: Kirigami.Theme.smallFont.pixelSize; color: root.dim
                                    horizontalAlignment: Text.AlignRight; Layout.preferredWidth: Kirigami.Units.gridUnit * 2 }
                    }
                }
            }
            Item { Layout.fillHeight: true }
            PC3.Label {
                Layout.fillWidth: true
                horizontalAlignment: Text.AlignRight
                text: "DATA: MET NORWAY"
                font.family: root.mono; font.pixelSize: Kirigami.Theme.smallFont.pixelSize * 0.9; color: root.dim; opacity: 0.7
            }
        }
    }
}
