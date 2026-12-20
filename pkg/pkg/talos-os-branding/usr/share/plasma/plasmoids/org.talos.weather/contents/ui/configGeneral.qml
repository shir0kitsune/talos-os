// Настройки местоположения: по IP (geoip) или вручную — поиск населённого пункта (Nominatim) либо координаты.
import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM
import org.kde.plasma.plasma5support as P5Support

KCM.SimpleKCM {
    id: page

    property string cfg_locationMode
    property string cfg_locationName
    property real cfg_latitude
    property real cfg_longitude
    property int cfg_updateMinutes
    property bool cfg_showForecast

    property var results: []
    property bool searching: false
    property string searchError: ""

    function shq(s) { return "'" + String(s).replace(/'/g, "'\\''") + "'" }

    P5Support.DataSource {
        id: exec
        engine: "executable"
        onNewData: (source, data) => {
            disconnectSource(source)
            page.searching = false
            try {
                const r = JSON.parse(data["stdout"])
                if (Array.isArray(r)) { page.results = r; page.searchError = r.length ? "" : i18n("Nothing found") }
                else page.searchError = r.error || i18n("Search failed")
            } catch (e) {
                page.searchError = i18n("Search failed")
            }
        }
    }
    function runSearch() {
        const q = query.text.trim()
        if (!q || searching) return
        searching = true; searchError = ""; results = []
        exec.connectSource("talos-weather --search " + shq(q))
    }

    Kirigami.FormLayout {
        QQC2.RadioButton {
            Kirigami.FormData.label: i18n("Location:")
            text: i18n("Detect automatically (by IP address)")
            checked: page.cfg_locationMode !== "manual"
            onToggled: if (checked) page.cfg_locationMode = "auto"
        }
        QQC2.RadioButton {
            id: manual
            text: i18n("Set manually")
            checked: page.cfg_locationMode === "manual"
            onToggled: if (checked) page.cfg_locationMode = "manual"
        }

        RowLayout {
            Kirigami.FormData.label: i18n("Search:")
            enabled: manual.checked
            QQC2.TextField {
                id: query
                Layout.fillWidth: true
                Layout.minimumWidth: Kirigami.Units.gridUnit * 14
                placeholderText: i18n("City or town, e.g. Moscow")
                onAccepted: page.runSearch()
            }
            QQC2.Button {
                icon.name: "search"
                text: i18n("Find")
                enabled: query.text.trim().length > 0 && !page.searching
                onClicked: page.runSearch()
            }
        }
        QQC2.BusyIndicator { visible: page.searching; running: visible }
        QQC2.Label {
            visible: page.searchError.length > 0
            text: page.searchError
            color: Kirigami.Theme.negativeTextColor
        }
        ColumnLayout {
            visible: manual.checked && page.results.length > 0
            Layout.fillWidth: true
            Repeater {
                model: page.results
                QQC2.ItemDelegate {
                    Layout.fillWidth: true
                    Layout.maximumWidth: Kirigami.Units.gridUnit * 26
                    text: modelData.label
                    highlighted: Math.abs(modelData.lat - page.cfg_latitude) < 1e-4 && Math.abs(modelData.lon - page.cfg_longitude) < 1e-4
                    onClicked: {
                        page.cfg_locationName = modelData.name
                        page.cfg_latitude = modelData.lat
                        page.cfg_longitude = modelData.lon
                    }
                    contentItem: QQC2.Label { text: parent.text; elide: Text.ElideRight; wrapMode: Text.NoWrap }
                }
            }
        }

        QQC2.TextField {
            Kirigami.FormData.label: i18n("Name:")
            enabled: manual.checked
            text: page.cfg_locationName
            onTextEdited: page.cfg_locationName = text
        }
        RowLayout {
            Kirigami.FormData.label: i18n("Coordinates:")
            enabled: manual.checked
            QQC2.SpinBox {   // широта ×10000
                from: -900000; to: 900000; stepSize: 100; editable: true
                value: Math.round(page.cfg_latitude * 10000)
                textFromValue: (v, l) => (v / 10000).toFixed(4)
                valueFromText: (t, l) => Math.round(parseFloat(t.replace(",", ".")) * 10000)
                onValueModified: page.cfg_latitude = value / 10000
            }
            QQC2.SpinBox {   // долгота ×10000
                from: -1800000; to: 1800000; stepSize: 100; editable: true
                value: Math.round(page.cfg_longitude * 10000)
                textFromValue: (v, l) => (v / 10000).toFixed(4)
                valueFromText: (t, l) => Math.round(parseFloat(t.replace(",", ".")) * 10000)
                onValueModified: page.cfg_longitude = value / 10000
            }
        }

        Item { Kirigami.FormData.isSection: true }

        QQC2.SpinBox {
            Kirigami.FormData.label: i18n("Update every:")
            from: 10; to: 360; stepSize: 10
            value: page.cfg_updateMinutes
            onValueModified: page.cfg_updateMinutes = value
            textFromValue: (v, l) => i18np("%1 minute", "%1 minutes", v)
            valueFromText: (t, l) => parseInt(t)
        }
        QQC2.CheckBox {
            Kirigami.FormData.label: i18n("Widget:")
            text: i18n("Show hourly and daily forecast")
            checked: page.cfg_showForecast
            onToggled: page.cfg_showForecast = checked
        }
        QQC2.Label {
            Layout.maximumWidth: Kirigami.Units.gridUnit * 26
            wrapMode: Text.WordWrap
            font: Kirigami.Theme.smallFont
            opacity: 0.7
            text: i18n("Forecast: MET Norway (api.met.no). Location by IP: ipinfo.io. Search: OpenStreetMap Nominatim.")
        }
    }
}
