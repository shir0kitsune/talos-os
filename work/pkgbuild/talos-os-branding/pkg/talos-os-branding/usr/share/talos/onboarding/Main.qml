pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Window
import QtQuick.Controls.Basic
import QtQuick.Layouts

ApplicationWindow {
    id: win
    required property var bridge
    required property bool preview
    required property bool live
    required property string dataRoot
    required property string space
    visible: true
    width: Math.min(1080, Screen.desktopAvailableWidth - 48)
    height: Math.min(690, Screen.desktopAvailableHeight - 80)
    minimumWidth: Math.min(650, Screen.desktopAvailableWidth)
    minimumHeight: Math.min(480, Screen.desktopAvailableHeight - 48)
    title: "Endministrator Onboarding"
    font.family: Qt.platform.os === "windows" ? "Segoe UI" : "IBM Plex Sans"
    property bool perlica: true
    property bool night: false
    property bool keep: false
    property bool systemPage: false
    property bool busy: false
    property bool touched: false
    property bool complete: false
    property bool error: false
    property string message: ""
    property string gpu: "Определяем видеокарту…"
    property string snap: "loading"
    property int taps: 0
    readonly property color ink: night ? "#f3f1fc" : "#20202f"
    readonly property color muted: night ? "#b9b8cb" : "#595a70"
    readonly property color paper: night ? "#181822" : "#f7f7fb"
    readonly property color surface: night ? "#242435" : "#ffffff"
    readonly property color line: night ? "#424159" : "#d9d9e8"
    readonly property color accent: perlica ? (night ? "#c6abff" : "#5541bc") : (night ? "#ffe600" : "#806300")
    readonly property color tint: perlica ? (night ? "#352c50" : "#eeeaff") : (night ? "#38362a" : "#fff8d8")
    readonly property color action: perlica ? accent : "#ffe600"
    readonly property color actionText: night || !perlica ? "#1c1928" : "white"
    readonly property string wallpaper: dataRoot + "wallpapers/Talos-" + (perlica ? "Perlica" : "Ridge")
        + "/contents/" + (night ? "images_dark/" : "images/") + (perlica ? "1672x941.png" : "1920x1080.png")
    readonly property string icons: dataRoot + "icons/Talos-" + (perlica ? "Perlica" : "Endfield") + (night ? "-Dark/" : "/")
    readonly property bool compact: width < 820
    readonly property bool shortWindow: height < 635
    color: paper
    onClosing: close => { if (busy) close.accepted = false }
    Component.onCompleted: bridge.probe()
    function finish() {
        let msg = win.bridge.finish()
        if (!msg) Qt.quit()
        else { error = true; message = msg }
    }
    function page(second) {
        touched = true
        systemPage = second
        message = ""
        scroll.contentY = 0
    }
    function save() {
        if (preview || complete) { finish(); return }
        busy = true
        error = false
        message = "Применяем оформление…"
        bridge.apply(perlica ? "perlica" : "endfield", night ? "dark" : "light", keep)
    }
    Connections {
        target: win.bridge
        function onDone(task, ok, output) {
            if (task === "current") {
                if (!win.touched && ok) {
                    win.night = output.endsWith("dark")
                    if (!win.initialLaunch) win.perlica = output.startsWith("perlica")
                }
                return
            }
            if (task === "gpu") { win.gpu = ok ? output : "Не удалось определить видеокарту"; return }
            if (task === "status") { win.snap = ok ? output : "unknown"; return }
            win.busy = false
            win.error = !ok
            if (task === "theme" && ok) {
                win.complete = true
                scroll.contentY = 0
                win.message = win.bridge.finish()
                win.error = !!win.message
            } else if (task === "snapshots" && ok) {
                win.snap = "timers"
                win.message = "Таймеры Snapper включены."
            } else {
                win.message = output.trim().split("\n").slice(-2).join(" ") || "Не удалось выполнить команду."
            }
        }
    }
    required property bool initialLaunch

    component LabelText: Text {
        color: win.ink
        font.family: win.font.family
        font.pixelSize: 15
        textFormat: Text.PlainText
        verticalAlignment: Text.AlignVCenter
    }
    component Readout: LabelText {
        font.family: Qt.platform.os === "windows" ? "Consolas" : "JetBrains Mono"
        font.pixelSize: 12
        font.letterSpacing: 1.1
        color: win.muted
    }
    component Heading: LabelText {
        font.family: "Oswald"
        font.weight: Font.Medium
        font.pixelSize: 36
    }
    component ActionButton: Button {
        id: act
        property bool primary: false
        property bool quiet: false
        implicitHeight: 46
        horizontalPadding: 20
        enabled: !win.busy
        hoverEnabled: true
        opacity: enabled ? 1 : .6
        contentItem: LabelText {
            text: act.text
            color: act.primary ? win.actionText : (act.quiet ? win.muted : win.accent)
            font.weight: Font.DemiBold
            horizontalAlignment: Text.AlignHCenter
        }
        background: Rectangle {
            radius: 5
            color: act.primary ? (act.hovered ? Qt.darker(win.action, 1.08) : win.action)
                               : (act.hovered ? win.tint : "transparent")
            border.width: act.visualFocus ? 2 : (act.quiet || act.primary ? 0 : 1)
            border.color: act.visualFocus ? win.ink : win.line
            opacity: act.down ? .8 : 1
        }
    }
    component Choice: Button {
        id: opt
        required property bool chosen
        property string emblem: ""
        property string symbol: ""
        property bool tall: false
        Layout.fillWidth: true
        Layout.preferredWidth: 1
        implicitHeight: tall ? (win.shortWindow ? 61 : 74) : 50
        enabled: !win.busy
        hoverEnabled: true
        contentItem: Row {
            spacing: 10
            leftPadding: opt.tall ? 10 : 0
            Item {
                visible: !opt.tall
                width: Math.max(0, (opt.availableWidth - label.implicitWidth - 42) / 2)
                height: 1
            }
            Image {
                visible: !!opt.emblem
                width: 39; height: 39; sourceSize.width: 78; sourceSize.height: 78
                anchors.verticalCenter: parent.verticalCenter
                source: opt.emblem
            }
            Item {
                id: symbolBox
                visible: !!opt.symbol
                width: 20; height: 20
                anchors.verticalCenter: parent.verticalCenter
                property color stroke: opt.chosen ? win.accent : win.muted
                Rectangle {
                    visible: opt.symbol === "sun"
                    anchors.centerIn: parent
                    width: 11; height: 11; radius: 6
                    color: "transparent"; border.width: 2; border.color: parent.stroke
                }
                Repeater {
                    model: opt.symbol === "sun" ? 8 : 0
                    Item {
                        required property int index
                        anchors.fill: parent; rotation: index * 45
                        Rectangle { x: 9; width: 2; height: 3; radius: 1; color: symbolBox.stroke }
                    }
                }
                Rectangle {
                    visible: opt.symbol === "moon"
                    width: 18; height: 18; radius: 10; x: 1; y: 1
                    color: parent.stroke
                    Rectangle { x: 5; y: -3; width: 15; height: 15; radius: 8; color: choiceBg.color }
                }
            }
            LabelText {
                id: label
                anchors.verticalCenter: parent.verticalCenter
                text: opt.text
                font.pixelSize: opt.tall ? 17 : 15
                font.weight: Font.DemiBold
                color: opt.chosen ? win.accent : win.ink
            }
        }
        background: Rectangle {
            id: choiceBg
            radius: 6
            color: opt.chosen ? win.tint : win.surface
            border.width: opt.chosen || opt.visualFocus ? 2 : 1
            border.color: opt.visualFocus ? win.ink : (opt.chosen || opt.hovered ? win.accent : win.line)
            Rectangle {
                visible: opt.tall
                anchors.right: parent.right; anchors.rightMargin: 15; anchors.verticalCenter: parent.verticalCenter
                width: 16; height: 16; radius: 8; color: "transparent"
                border.color: opt.chosen ? win.accent : win.muted
                Rectangle { anchors.centerIn: parent; width: 8; height: 8; radius: 4; color: win.accent; visible: opt.chosen }
            }
        }
        Accessible.checkable: true
        Accessible.checked: chosen
    }

    Rectangle {
        id: hero
        anchors.left: parent.left; anchors.top: parent.top; anchors.bottom: parent.bottom
        width: win.compact ? Math.max(0, win.width - 499) : Math.min(Math.round(win.width * .445), win.width - 499)
        clip: true
        color: "#10243c"
        Image {
            height: parent.height * (win.perlica ? 1 : 1.12)
            y: win.perlica ? 0 : -height * .08
            width: height * 16/9
            x: Math.max(parent.width - width, Math.min(0, parent.width * .5 - width * (win.perlica ? .736 : .255)))
            source: win.wallpaper
            fillMode: Image.PreserveAspectCrop
            cache: true
        }
        Rectangle {
            anchors.fill: parent
            gradient: Gradient {
                GradientStop { position: 0; color: "#a5111020" }
                GradientStop { position: .22; color: "transparent" }
                GradientStop { position: .50; color: "transparent" }
                GradientStop { position: 1; color: "#fd12111d" }
            }
        }
        Row {
            x: win.compact ? 14 : 32; y: 32; spacing: 12
            Button {
                id: secret
                objectName: "signal"
                width: 34; height: 34
                Accessible.name: "Сигнал Talos"
                background: Rectangle { color: "transparent"; border.color: "white"; border.width: secret.visualFocus ? 1 : 0 }
                contentItem: Item {
                    Rectangle { x: 13; y: 13; width: 8; height: 8; rotation: 45; color: win.perlica ? "#ffda57" : "#ffe600" }
                    Rectangle { x: 4; y: 4; width: 26; height: 26; rotation: 45; color: "transparent"; border.color: "white"; border.width: 2 }
                }
                padding: 0
                onClicked: if (++win.taps >= 3) { win.taps = 0; archive.open() }
            }
            Heading { text: "TALOS OS"; color: "white"; font.pixelSize: win.compact ? 17 : 22; font.letterSpacing: 2; anchors.verticalCenter: parent.verticalCenter }
        }
        Column {
            anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: win.compact ? 18 : 36 }
            spacing: 7
            Row {
                spacing: 10
                Rectangle { width: win.compact ? 15 : 30; height: 2; color: win.perlica ? "#ffda57" : "#ffe600"; anchors.verticalCenter: parent.verticalCenter }
                Readout { text: win.night ? "NIGHT SHIFT" : "DAY SHIFT"; color: "white" }
            }
            Heading {
                text: win.perlica ? "PERLICA" : "ENDFIELD"
                color: "white"; font.pixelSize: win.compact ? 32 : 57; font.letterSpacing: 1.5
            }
            LabelText {
                width: parent.width; wrapMode: Text.WordWrap
                font.pixelSize: 16; color: "#f6f5ff"
                visible: !win.compact
                text: win.perlica ? (win.night ? "«Эндминистратор, я останусь на связи.»" : "«С возвращением, Эндминистратор.»")
                                : (win.night ? "Ночная смена на Талосе-II" : "Дневная смена на Талосе-II")
            }
            Item { width: 1; height: 10 }
            Rectangle { width: parent.width; height: 1; color: "#60ffffff" }
            Item {
                width: parent.width; height: 24
                Readout {
                    text: win.perlica ? (win.compact ? "ENDFIELD" : "ENDFIELD INDUSTRIES") : "TALOS-II"
                    color: "#deddf8"; anchors.verticalCenter: parent.verticalCenter
                }
                Row {
                    visible: !win.compact
                    anchors.right: parent.right; anchors.verticalCenter: parent.verticalCenter
                    spacing: 5
                    Repeater {
                        model: 10
                        Rectangle {
                            required property int index
                            width: 3; height: 11; rotation: 22
                            color: index < 3 ? (win.perlica ? "#ffda57" : "#ffe600") : "#80ffffff"
                        }
                    }
                }
            }
        }
    }

    ColumnLayout {
        anchors { left: hero.right; top: parent.top; bottom: parent.bottom; right: parent.right
                  leftMargin: win.width < 950 ? 27 : 46; rightMargin: anchors.leftMargin
                  topMargin: win.shortWindow ? 22 : 36; bottomMargin: win.shortWindow ? 20 : 32 }
        spacing: 0
        RowLayout {
            Layout.fillWidth: true
            Readout { text: "ENDMINISTRATOR ONBOARDING"; color: win.accent; font.bold: true }
            Item { Layout.fillWidth: true }
            Readout { text: win.preview ? "ПРОСМОТР" : win.live ? "LIVE" : win.complete ? "ГОТОВО" : (win.systemPage ? "02 / 02" : "01 / 02") }
        }
        Heading {
            Layout.topMargin: win.shortWindow ? 7 : 12
            text: win.complete ? "Всё готово" : win.systemPage ? "Настройка системы" : (win.perlica ? "С возвращением" : "Добро пожаловать")
            font.pixelSize: win.shortWindow ? 32 : 39
        }
        LabelText {
            Layout.fillWidth: true
            Layout.topMargin: 6; color: win.muted
            wrapMode: Text.WordWrap
            text: win.complete ? "Оформление применено. Окно можно открыть снова из меню приложений."
                  : win.systemPage ? "Драйверы и снимки можно настроить отдельно." : "Выберите оформление и смену для рабочего стола."
        }
        RowLayout {
            Layout.fillWidth: true; Layout.topMargin: win.shortWindow ? 15 : 25
            spacing: 6
            Repeater {
                model: 2
                Rectangle {
                    required property int index
                    Layout.fillWidth: true; height: 3
                    color: index === 0 || win.systemPage ? win.accent : win.line
                }
            }
        }
        Flickable {
            id: scroll
            Layout.fillHeight: true; Layout.fillWidth: true; Layout.topMargin: win.shortWindow ? 13 : 23
            contentWidth: width
            contentHeight: body.implicitHeight
            boundsBehavior: Flickable.StopAtBounds
            clip: true
            ScrollBar.vertical: ScrollBar { policy: scroll.contentHeight > scroll.height ? ScrollBar.AlwaysOn : ScrollBar.AlwaysOff }
            ColumnLayout {
                id: body
                width: scroll.width - (scroll.contentHeight > scroll.height ? 13 : 0)
                spacing: win.shortWindow ? 9 : 12
                ColumnLayout {
                    visible: !win.systemPage
                    Layout.fillWidth: true
                    spacing: win.shortWindow ? 9 : 12
                    LabelText { text: "Настроение"; font.weight: Font.DemiBold; font.pixelSize: 17 }
                    RowLayout {
                        Layout.fillWidth: true; spacing: 12
                        Choice {
                            objectName: "perlica"; text: "Перлика"; tall: true; chosen: win.perlica
                            emblem: win.dataRoot + "icons/Talos-Perlica" + (win.night ? "-Dark" : "") + "/apps/scalable/talos-os.svg"
                            onClicked: { win.touched = true; win.perlica = true }
                        }
                        Choice {
                            objectName: "endfield"; text: "Endfield"; tall: true; chosen: !win.perlica
                            emblem: win.dataRoot + "icons/Talos-Endfield" + (win.night ? "-Dark" : "") + "/apps/scalable/talos-os.svg"
                            onClicked: { win.touched = true; win.perlica = false }
                        }
                    }
                    LabelText { text: "Смена"; font.weight: Font.DemiBold; font.pixelSize: 17; Layout.topMargin: win.shortWindow ? 6 : 12 }
                    RowLayout {
                        Layout.fillWidth: true; spacing: 12
                        Choice { objectName: "day"; chosen: !win.night; symbol: "sun"; text: "День"; onClicked: { win.touched = true; win.night = false } }
                        Choice { objectName: "night"; chosen: win.night; symbol: "moon"; text: "Ночь"; onClicked: { win.touched = true; win.night = true } }
                    }
                    CheckBox {
                        id: keepBox
                        objectName: "keep"
                        text: "Сохранить свои обои"
                        Layout.topMargin: 3
                        checked: win.keep
                        onClicked: { win.touched = true; win.keep = checked }
                        leftPadding: 0
                        indicator: Rectangle {
                            x: 0; anchors.verticalCenter: parent.verticalCenter; width: 19; height: 19; radius: 4
                            color: keepBox.checked ? win.accent : win.surface
                            border.color: keepBox.visualFocus ? win.ink : (keepBox.checked ? win.accent : win.muted)
                            border.width: keepBox.visualFocus ? 2 : 1
                            LabelText { anchors.centerIn: parent; text: "✓"; color: win.night ? "#10243c" : "white"; visible: keepBox.checked; font.bold: true }
                        }
                        contentItem: LabelText { text: keepBox.text; leftPadding: 29 }
                    }
                    RowLayout {
                        visible: win.height >= 575
                        Layout.fillWidth: true; Layout.topMargin: win.shortWindow ? 3 : 12
                        spacing: 13
                        Repeater {
                            model: ["places/scalable/folder.svg", "places/scalable/folder-download.svg", "apps/scalable/org.kde.konsole.svg"]
                            Image { required property string modelData; source: win.icons + modelData; sourceSize.width: 80; sourceSize.height: 80; Layout.preferredWidth: 35; Layout.preferredHeight: 35 }
                        }
                        Image {
                            visible: win.perlica
                            source: "Pointer.svg"; sourceSize.width: 64; sourceSize.height: 64
                            Layout.preferredWidth: 29; Layout.preferredHeight: 29
                        }
                        Rectangle { width: 1; height: 26; color: win.line; Layout.leftMargin: 4 }
                        LabelText { text: "Oswald"; font.family: "Oswald"; font.pixelSize: 23; font.weight: Font.Medium }
                        LabelText { text: "Аа  0123"; color: win.muted; font.family: "Oswald"; font.pixelSize: 20 }
                    }
                }
                ColumnLayout {
                    visible: win.systemPage && !win.complete
                    Layout.fillWidth: true
                    spacing: 9
                    LabelText { text: "Видеокарта"; font.weight: Font.DemiBold; font.pixelSize: 18 }
                    LabelText { text: win.gpu; Layout.fillWidth: true; wrapMode: Text.Wrap; color: win.muted; maximumLineCount: 3; elide: Text.ElideRight }
                    RowLayout {
                        spacing: 15; Layout.fillWidth: true
                        ActionButton {
                            text: "Драйверы…"; objectName: "drivers"
                            enabled: !win.busy && !win.preview && !win.live
                            onClicked: win.bridge.drivers()
                        }
                        LabelText {
                            Layout.fillWidth: true; wrapMode: Text.WordWrap; font.pixelSize: 13; color: win.muted
                            text: win.live ? "Доступно после установки Talos OS." : "В Konsole можно проверить список пакетов и подтвердить обновление системы."
                        }
                    }
                    Rectangle { Layout.fillWidth: true; height: 1; color: win.line; Layout.topMargin: 10; Layout.bottomMargin: 9 }
                    LabelText { text: "Снимки системы"; font.weight: Font.DemiBold; font.pixelSize: 18 }
                    LabelText { text: win.space; color: win.muted }
                    LabelText {
                        Layout.fillWidth: true; wrapMode: Text.WordWrap; font.pixelSize: 14; color: win.muted
                        text: ({"preview": "В режиме просмотра изменения отключены.", "live": "Доступно после установки Talos OS.",
                            "available": "Snapper будет делать снимки корневого подтома Btrfs каждый час и удалять старые.",
                            "timers": "Таймеры Snapper активны. Профиль root найден.",
                            "unsupported": "Корневая файловая система не Btrfs. Автоматические снимки недоступны.",
                            "missing": "Установите пакет snapper для работы со снимками.",
                            "loading": "Проверяем файловую систему…"})[win.snap] || "Не удалось проверить состояние Snapper."
                    }
                    ActionButton {
                        objectName: "snapshot"; visible: win.snap === "available" && !win.live && !win.preview
                        text: "Включить снимки…"; onClicked: confirmSnap.open()
                    }
                }
                ColumnLayout {
                    visible: win.complete
                    Layout.fillWidth: true; spacing: 15
                    Heading { text: (win.perlica ? "Перлика" : "Endfield") + "  /  " + (win.night ? "Ночь" : "День"); font.pixelSize: 28 }
                    LabelText {
                        text: win.keep ? "Текущие обои сохранены." : "Обои рабочего стола и экрана блокировки обновлены."
                        Layout.fillWidth: true; wrapMode: Text.WordWrap
                    }
                    LabelText {
                        text: "Смену можно переключать в виджете часов Talos. В некоторых приложениях новый курсор появится после перезапуска."
                        Layout.fillWidth: true; wrapMode: Text.WordWrap; color: win.muted
                    }
                    Readout { text: "ENDFIELD  //  EF-04"; color: win.accent }
                }
            }
        }
        LabelText {
            Layout.fillWidth: true; Layout.bottomMargin: visible ? 8 : 0; Layout.topMargin: visible ? 7 : 0
            visible: win.message !== ""; text: win.message; font.pixelSize: 14
            color: win.error ? (win.night ? "#ff9696" : "#a52b34") : win.accent
            wrapMode: Text.Wrap; maximumLineCount: 3; elide: Text.ElideRight
        }
        Rectangle { Layout.fillWidth: true; height: 1; color: win.line }
        RowLayout {
            Layout.fillWidth: true; Layout.topMargin: win.shortWindow ? 12 : 21; spacing: 10
            ActionButton {
                objectName: "back"; quiet: true; horizontalPadding: 5
                visible: !win.complete
                text: win.systemPage ? "←  Назад" : (win.preview ? "Закрыть" : "Пропустить")
                onClicked: win.systemPage ? win.page(false) : win.finish()
            }
            Item { Layout.fillWidth: true }
            ActionButton {
                objectName: "next"; primary: true
                Layout.preferredWidth: win.systemPage && !win.complete ? 220 : 160
                text: win.complete ? "Готово" : !win.systemPage ? "Далее   →" : (win.preview ? "Закрыть" : "Применить тему")
                onClicked: win.systemPage ? win.save() : win.page(true)
            }
        }
    }
    component Panel: Popup {
        anchors.centerIn: Overlay.overlay
        width: Math.min(455, win.width - 32); padding: 28; modal: true; focus: true
        background: Rectangle { color: win.paper; radius: 8; border.color: win.line }
        Overlay.modal: Rectangle { color: "#ad100e1e" }
    }
    Panel {
        id: confirmSnap
        objectName: "confirmSnap"
        contentItem: ColumnLayout {
            spacing: 15
            Heading { text: "Включить Snapper?"; font.pixelSize: 27 }
            LabelText {
                Layout.fillWidth: true; wrapMode: Text.WordWrap
                text: "Для нового профиля root будет создан первый снимок и включены два таймера. Храним 6 часовых, 3 дневных и 1 недельный снимок. У существующего профиля сохранятся его лимиты."
            }
            LabelText {
                Layout.fillWidth: true; wrapMode: Text.WordWrap; color: win.muted
                text: "Снимки занимают место на этом диске. Отдельные подтома, например /home, в них не входят. Потребуется подтверждение администратора."
            }
            RowLayout {
                ActionButton { text: "Отмена"; quiet: true; onClicked: confirmSnap.close() }
                Item { Layout.fillWidth: true }
                ActionButton {
                    objectName: "confirm"; text: "Включить"; primary: true
                    onClicked: {
                        confirmSnap.close()
                        win.busy = true; win.error = false; win.message = "Ожидаем подтверждения…"
                        win.bridge.snapshots()
                    }
                }
            }
        }
    }
    Panel {
        id: archive
        objectName: "archive"
        contentItem: ColumnLayout {
            spacing: 14
            Readout { text: "PRTS   /   ARCHIVE   0x03"; color: win.accent }
            Heading { text: "Жрица"; font.pixelSize: 29 }
            LabelText {
                Layout.fillWidth: true; wrapMode: Text.WordWrap
                text: win.night ? "«Доктор, я слышу голос Перлики. Как далеко ты забрался на этот раз?»"
                                : "«Перлика нашла старую запись. Слышишь знакомые шаги за шумом эфира?»"
            }
            Readout { text: "talos-priestess perlica" }
            ActionButton { text: "Закрыть канал"; onClicked: archive.close() }
        }
    }
}
