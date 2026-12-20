import QtQuick 2.15

// Экран загрузки Plasma: «AIC bootstrap»
Rectangle {
    id: root
    color: "#14141E"   // тёмная, как GRUB и Plymouth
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
        Image {
            source: "file:///usr/share/icons/Talos-Perlica-Dark/apps/scalable/talos-os.svg"
            sourceSize: Qt.size(154,154)
            width: 77; height: 77
            anchors.horizontalCenter: parent.horizontalCenter
        }
        Text { text: "TALOS OS"; font.family: "Oswald"; font.letterSpacing: 3; font.pixelSize: 54; font.bold: true; color: "#F1F0FC"
               anchors.horizontalCenter: parent.horizontalCenter }
        Text { text: "ENDFIELD INDUSTRIES  //  PERLICA"; font.family: "JetBrains Mono, DejaVu Sans Mono, monospace"; font.pixelSize: 13; color: "#C8C5D8"
               anchors.horizontalCenter: parent.horizontalCenter }
        Rectangle { width: 420; height: 6; color: "#333047"; anchors.horizontalCenter: parent.horizontalCenter
            Rectangle { id: bar; property real target: 0.05; height: parent.height; width: parent.width * target; color: "#C2A6FF"
                Behavior on width { NumberAnimation { duration: 400; easing.type: Easing.OutCubic } } }
        }
    }

    Canvas {
        anchors { left: parent.left; right: parent.right; bottom: parent.bottom }
        height: 26
        onPaint: {
            var c = getContext("2d"), w = width, h = height, s = 26
            c.reset(); c.fillStyle = "#232235"; c.fillRect(0, 0, w, h); c.fillStyle = "#FFD448"
            for (var x = -h; x < w; x += s * 2) { c.beginPath(); c.moveTo(x, h); c.lineTo(x + s, h); c.lineTo(x + s + h, 0); c.lineTo(x + h, 0); c.closePath(); c.fill() }
        }
    }
    Rectangle { width: 10; height: parent.height; color: "#C2A6FF" }
}
