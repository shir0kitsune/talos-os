// Talos OS: нижняя панель (hazard-полоса обоев остаётся видна) + обои Talos-II
desktops().forEach(function (d) {
    d.wallpaperPlugin = "org.kde.image";
    d.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    d.writeConfig("Image", "file:///usr/share/wallpapers/Talos-Perlica/");
    // часы «Смена Talos» — в свободном небе слева сверху (на обоях Talos Perlica)
    d.addWidget("org.talos.shift", 60, 110, 340, 200);
});

var panel = new Panel();
panel.location = "bottom";
panel.height = 2 * Math.floor(gridUnit * 2.2 / 2);
panel.hiding = "none";
// плавают только виджеты, сама панель прилегает к краю (свойство есть с Plasma 6.7.x/6.8)
panel.floating = false;
if ("floatingApplets" in panel) panel.floatingApplets = true;

var kickoff = panel.addWidget("org.kde.plasma.kickoff");
kickoff.currentConfigGroup = ["General"];
kickoff.writeConfig("icon", "talos-os");
panel.addWidget("org.kde.plasma.pager");
var tasks = panel.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", [
    "applications:org.kde.dolphin.desktop",
    "applications:firefox.desktop",
    "applications:org.kde.konsole.desktop",
    "applications:systemsettings.desktop"
]);
panel.addWidget("org.kde.plasma.marginsseparator");
panel.addWidget("org.talos.sysmon");          // мини-шкалы CPU/RAM; по щелчку — полная сводка
panel.addWidget("org.kde.plasma.systemtray");
var clock = panel.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];             // фиксированный шрифт 11 pt вместо подгонки под высоту панели
clock.writeConfig("autoFontAndSize", false);
clock.writeConfig("fontFamily", "IBM Plex Sans");
clock.writeConfig("fontWeight", 400);
clock.writeConfig("fontSize", 11);
panel.addWidget("org.kde.plasma.showdesktop");
