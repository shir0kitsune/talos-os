import QtQuick 2.15

// Экран загрузки Plasma: «AIC bootstrap»
Rectangle {
    id: root
    color: "#0A0A0B"   // тёмная, как GRUB и Plymouth
    property int stage

    onStageChanged: {
        if (stage >= 1) bar.target = 0.2
        if (stage >= 2) bar.target = 0.4
        if (stage >= 3) bar.target = 0.6
        if (stage >= 4) bar.target = 0.8
        if (stage >= 5) bar.target = 1.0
    }

    Column {
        anchors.centerIn: parent
        spacing: 18
        Text { text: "TALOS OS"; font.family: "JetBrains Mono, DejaVu Sans Mono, monospace"; font.pixelSize: 54; font.bold: true; color: "#E8E8E3"
               anchors.horizontalCenter: parent.horizontalCenter }
        Text { text: "ENDFIELD INDUSTRIES  //  AIC BOOTSTRAP"; font.family: "JetBrains Mono, DejaVu Sans Mono, monospace"; font.pixelSize: 13; color: "#6E6E6B"
               anchors.horizontalCenter: parent.horizontalCenter }
        Rectangle { width: 420; height: 6; color: "#26272A"; anchors.horizontalCenter: parent.horizontalCenter
            Rectangle { id: bar; property real target: 0.05; height: parent.height; width: parent.width * target; color: "#FFE600"
                Behavior on width { NumberAnimation { duration: 400; easing.type: Easing.OutCubic } } }
        }
    }

    Canvas {
        anchors { left: parent.left; right: parent.right; bottom: parent.bottom }
        height: 26
        onPaint: {
            var c = getContext("2d"), w = width, h = height, s = 26
            c.reset(); c.fillStyle = "#151517"; c.fillRect(0, 0, w, h); c.fillStyle = "#FFE600"
            for (var x = -h; x < w; x += s * 2) { c.beginPath(); c.moveTo(x, h); c.lineTo(x + s, h); c.lineTo(x + s + h, 0); c.lineTo(x + h, 0); c.closePath(); c.fill() }
        }
    }
    Rectangle { width: 10; height: parent.height; color: "#FFE600" }
}
