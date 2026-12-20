// Talos System Monitor — мониторинг системы в HUD-стиле Talos OS.
// Данные — датчики KSystemStats (org.kde.ksysguard.sensors), время работы — /proc/uptime.
// На панели: две мини-шкалы CPU/RAM; на рабочем столе и во всплывающем окне — полная сводка.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PC3
import org.kde.plasma.plasma5support as P5Support
import org.kde.kirigami as Kirigami
import org.kde.ksysguard.sensors as Sensors

PlasmoidItem {
    id: root

    readonly property color accent: Kirigami.Theme.highlightColor
    readonly property color warn: "#E5484D"
    readonly property color dim: Qt.rgba(Kirigami.Theme.textColor.r, Kirigami.Theme.textColor.g, Kirigami.Theme.textColor.b, 0.55)
    readonly property string mono: "JetBrains Mono"
    readonly property bool onPanel: Plasmoid.formFactor === PlasmaCore.Types.Horizontal
                                    || Plasmoid.formFactor === PlasmaCore.Types.Vertical

    preferredRepresentation: onPanel ? compactRepresentation : fullRepresentation
    toolTipMainText: i18n("Мониторинг Talos")
    toolTipSubText: i18n("CPU %1 · RAM %2", root.pct(cpu.value), root.pct(ramPct.value))

    // ---------------- датчики
    Sensors.Sensor { id: cpu;     sensorId: "cpu/all/usage";                 updateRateLimit: 1000 }
    Sensors.Sensor { id: cpuFreq; sensorId: "cpu/all/averageFrequency";      updateRateLimit: 2000 }
    Sensors.Sensor { id: cpuTemp; sensorId: "cpu/all/averageTemperature";    updateRateLimit: 2000 }
    Sensors.Sensor { id: ramPct;  sensorId: "memory/physical/usedPercent";   updateRateLimit: 2000 }
    Sensors.Sensor { id: ramUsed; sensorId: "memory/physical/used";          updateRateLimit: 2000 }
    Sensors.Sensor { id: ramTot;  sensorId: "memory/physical/total";         updateRateLimit: 10000 }
    Sensors.Sensor { id: swapPct; sensorId: "memory/swap/usedPercent";       updateRateLimit: 5000 }
    Sensors.Sensor { id: netDown; sensorId: "network/all/download";          updateRateLimit: 1000 }
    Sensors.Sensor { id: netUp;   sensorId: "network/all/upload";            updateRateLimit: 1000 }
    Sensors.Sensor { id: diskPct; sensorId: "disk/all/usedPercent";          updateRateLimit: 10000 }
    Sensors.Sensor { id: gpu;     sensorId: "gpu/all/usage";                 updateRateLimit: 2000 }

    function num(v) { return (v === undefined || v === null || isNaN(v)) ? NaN : Number(v) }
    function pct(v) { const n = root.num(v); return isNaN(n) ? "—" : Math.round(n) + "%" }
    function txt(s) { return (s === undefined || s === null || s === "") ? "—" : s }

    // ---------------- история загрузки CPU (для графика)
    property var cpuHistory: []
    Timer {
        interval: 1000; running: true; repeat: true
        onTriggered: {
            const v = root.num(cpu.value)
            const h = root.cpuHistory.slice(-63)
            h.push(isNaN(v) ? 0 : v)
            root.cpuHistory = h
        }
    }

    // ---------------- время работы
    property string uptime: "—"
    P5Support.DataSource {
        engine: "executable"
        connectedSources: ["cat /proc/uptime"]
        interval: 30000
        onNewData: (source, data) => {
            const s = Math.floor(parseFloat(String(data["stdout"]).split(" ")[0]))
            if (isNaN(s)) return
            const d = Math.floor(s / 86400), h = Math.floor(s % 86400 / 3600), m = Math.floor(s % 3600 / 60)
            root.uptime = (d > 0 ? d + "д " : "") + String(h).padStart(2, "0") + ":" + String(m).padStart(2, "0")
        }
    }

    // ================= на панели: две вертикальные мини-шкалы
    compactRepresentation: MouseArea {
        Layout.minimumWidth: root.onPanel && Plasmoid.formFactor === PlasmaCore.Types.Horizontal ? Kirigami.Units.gridUnit * 2.2 : -1
        Layout.minimumHeight: Plasmoid.formFactor === PlasmaCore.Types.Vertical ? Kirigami.Units.gridUnit * 2.2 : -1
        hoverEnabled: true
        onClicked: root.expanded = !root.expanded

        Row {
            anchors.centerIn: parent
            height: parent.height * 0.62
            spacing: Kirigami.Units.smallSpacing
            Repeater {
                model: [ { v: root.num(cpu.value), t: "C" }, { v: root.num(ramPct.value), t: "M" } ]
                Column {
                    height: parent.height
                    spacing: 2
                    Item {
                        width: Kirigami.Units.smallSpacing * 2.5
                        height: parent.height - lbl.height - 2
                        Rectangle { anchors.fill: parent; color: root.dim; opacity: 0.25 }
                        Rectangle {
                            anchors { left: parent.left; right: parent.right; bottom: parent.bottom }
                            height: parent.height * Math.min(100, isNaN(modelData.v) ? 0 : modelData.v) / 100
                            color: modelData.v > 85 ? root.warn : root.accent
                        }
                    }
                    PC3.Label {
                        id: lbl
                        text: modelData.t
                        font.family: root.mono
                        font.pixelSize: Kirigami.Units.gridUnit * 0.5
                        color: root.dim
                        anchors.horizontalCenter: parent.horizontalCenter
                    }
                }
            }
        }
    }

    // ================= полная сводка
    fullRepresentation: Item {
        Layout.minimumWidth: Kirigami.Units.gridUnit * 16
        Layout.minimumHeight: Kirigami.Units.gridUnit * 15
        Layout.preferredWidth: Kirigami.Units.gridUnit * 19
        Layout.preferredHeight: Kirigami.Units.gridUnit * 18

        ColumnLayout {
            anchors.fill: parent
            anchors.margins: Kirigami.Units.smallSpacing
            spacing: Kirigami.Units.smallSpacing * 1.5

            // заголовок: метка, название, статус
            RowLayout {
                Layout.fillWidth: true
                Rectangle { width: 4; Layout.fillHeight: true; color: root.accent }
                ColumnLayout {
                    spacing: 0
                    PC3.Label { text: "SYSTEM // MONITOR"; font.family: root.mono; font.bold: true; font.letterSpacing: 1 }
                    PC3.Label { text: i18n("время работы %1", root.uptime); font.family: root.mono; font.pixelSize: Kirigami.Theme.smallFont.pixelSize; color: root.dim }
                }
                Item { Layout.fillWidth: true }
                PC3.Label {
                    readonly property bool hot: root.num(cpu.value) > 85 || root.num(ramPct.value) > 90
                    text: hot ? "LOAD // HIGH" : "STATUS // NOMINAL"
                    font.family: root.mono; font.pixelSize: Kirigami.Theme.smallFont.pixelSize; font.bold: true
                    color: hot ? root.warn : Kirigami.Theme.textColor
                }
            }

            // CPU: крупное число + частота/температура + шкала + график
            RowLayout {
                Layout.fillWidth: true
                PC3.Label {
                    text: isNaN(root.num(cpu.value)) ? "—" : Math.round(root.num(cpu.value))
                    font.family: root.mono; font.bold: true
                    font.pixelSize: Kirigami.Units.gridUnit * 2.4
                    Layout.alignment: Qt.AlignBottom
                }
                ColumnLayout {
                    spacing: 0
                    Layout.alignment: Qt.AlignBottom
                    PC3.Label { text: "% CPU"; font.family: root.mono; font.bold: true }
                    PC3.Label {
                        text: root.txt(cpuFreq.formattedValue) + "  ·  " + root.txt(cpuTemp.formattedValue)
                        font.family: root.mono; font.pixelSize: Kirigami.Theme.smallFont.pixelSize; color: root.dim
                    }
                }
                Item { Layout.fillWidth: true }
                PC3.Label {
                    visible: !isNaN(root.num(gpu.value))
                    text: "GPU " + root.pct(gpu.value)
                    font.family: root.mono; font.pixelSize: Kirigami.Theme.smallFont.pixelSize
                    Layout.alignment: Qt.AlignBottom
                }
            }
            SegmentBar { Layout.fillWidth: true; value: root.num(cpu.value) || 0 }
            Sparkline {
                Layout.fillWidth: true
                Layout.preferredHeight: Kirigami.Units.gridUnit * 2.2
                history: root.cpuHistory
            }

            // строки: память, подкачка, диск
            Repeater {
                model: [
                    { name: "RAM",  v: root.num(ramPct.value),  extra: root.txt(ramUsed.formattedValue) + " / " + root.txt(ramTot.formattedValue) },
                    { name: "SWAP", v: root.num(swapPct.value), extra: root.pct(swapPct.value) },
                    { name: "DISK", v: root.num(diskPct.value), extra: root.pct(diskPct.value) }
                ]
                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 2
                    RowLayout {
                        Layout.fillWidth: true
                        PC3.Label { text: modelData.name; font.family: root.mono; font.bold: true; Layout.preferredWidth: Kirigami.Units.gridUnit * 3 }
                        Item { Layout.fillWidth: true }
                        PC3.Label { text: modelData.extra; font.family: root.mono; font.pixelSize: Kirigami.Theme.smallFont.pixelSize; color: root.dim }
                    }
                    SegmentBar { Layout.fillWidth: true; value: isNaN(modelData.v) ? 0 : modelData.v; segments: 32 }
                }
            }

            // сеть
            RowLayout {
                Layout.fillWidth: true
                PC3.Label { text: "NET"; font.family: root.mono; font.bold: true; Layout.preferredWidth: Kirigami.Units.gridUnit * 3 }
                PC3.Label { text: "▼ " + root.txt(netDown.formattedValue); font.family: root.mono; color: Kirigami.Theme.textColor }
                Item { Layout.fillWidth: true }
                PC3.Label { text: "▲ " + root.txt(netUp.formattedValue); font.family: root.mono; color: root.dim }
            }
            Item { Layout.fillHeight: true }
        }
    }
}
