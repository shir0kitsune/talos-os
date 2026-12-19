// Настройки часов Talos Shift: 12/24 ч, ведущий ноль, разделители, секунды.
import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    id: page
    property int cfg_hourFormat
    property bool cfg_leadingZero
    property string cfg_timeSeparator
    property bool cfg_blinkSeparator
    property string cfg_secondsMode
    property string cfg_dateSeparator
    property string cfg_dateOrder

    Kirigami.FormLayout {
        QQC2.RadioButton {
            Kirigami.FormData.label: i18n("Time format:")
            text: i18n("24-hour (16:50)")
            checked: page.cfg_hourFormat !== 12
            onToggled: if (checked) page.cfg_hourFormat = 24
        }
        QQC2.RadioButton {
            text: i18n("12-hour (04:50 PM)")
            checked: page.cfg_hourFormat === 12
            onToggled: if (checked) page.cfg_hourFormat = 12
        }
        QQC2.CheckBox {
            text: i18n("Leading zero in hours")
            checked: page.cfg_leadingZero
            onToggled: page.cfg_leadingZero = checked
        }

        Item { Kirigami.FormData.isSection: true }

        QQC2.ComboBox {
            id: sep
            Kirigami.FormData.label: i18n("Time separator:")
            editable: true
            model: [":", ".", "·", " ", "∶", "'", "h"]
            Component.onCompleted: editText = page.cfg_timeSeparator
            onEditTextChanged: if (editText.length > 0 && editText.length <= 3) page.cfg_timeSeparator = editText
            onActivated: page.cfg_timeSeparator = currentText
        }
        QQC2.CheckBox {
            text: i18n("Blink separator every second")
            checked: page.cfg_blinkSeparator
            onToggled: page.cfg_blinkSeparator = checked
        }
        QQC2.ComboBox {
            Kirigami.FormData.label: i18n("Seconds:")
            textRole: "text"; valueRole: "value"
            model: [
                { text: i18n("Small, level with the top of the digits"), value: "top" },
                { text: i18n("Small, on the baseline"), value: "baseline" },
                { text: i18n("Same size as hours and minutes"), value: "inline" },
                { text: i18n("Hidden"), value: "hidden" }
            ]
            Component.onCompleted: currentIndex = Math.max(0, indexOfValue(page.cfg_secondsMode))
            onActivated: page.cfg_secondsMode = currentValue
        }

        Item { Kirigami.FormData.isSection: true }

        QQC2.ComboBox {
            Kirigami.FormData.label: i18n("Date order:")
            textRole: "text"; valueRole: "value"
            model: [
                { text: "2026-12-19 (" + i18n("year, month, day") + ")", value: "ymd" },
                { text: "19-12-2026 (" + i18n("day, month, year") + ")", value: "dmy" },
                { text: "12-19-2026 (" + i18n("month, day, year") + ")", value: "mdy" }
            ]
            Component.onCompleted: currentIndex = Math.max(0, indexOfValue(page.cfg_dateOrder))
            onActivated: page.cfg_dateOrder = currentValue
        }
        QQC2.ComboBox {
            Kirigami.FormData.label: i18n("Date separator:")
            editable: true
            model: ["-", ".", "/", " ", "·"]
            Component.onCompleted: editText = page.cfg_dateSeparator
            onEditTextChanged: if (editText.length > 0 && editText.length <= 3) page.cfg_dateSeparator = editText
            onActivated: page.cfg_dateSeparator = currentText
        }
    }
}
