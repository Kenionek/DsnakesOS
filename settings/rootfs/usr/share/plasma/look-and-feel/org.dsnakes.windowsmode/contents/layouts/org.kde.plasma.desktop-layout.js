// DsnakesOS taskbar: Start button, pinned apps and open windows centred,
// tray, clock and show-desktop on the right.
var panel = new Panel;
panel.location = "bottom";
panel.height = 2 * Math.round(gridUnit * 2.9 / 2);
panel.floating = true; // glass with rounded corners; fills the edge when a window is maximised

panel.addWidget("org.kde.plasma.panelspacer");

panel.addWidget("com.dsnakes.start");

var tasks = panel.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
// By name: "the default browser" would show DSnakes Browse twice without Firefox
var browsers = ["firefox.desktop", "dsnakes-browse.desktop"].filter(function (app) { return applicationExists(app); });
tasks.writeConfig("launchers", browsers.map(function (app) { return "applications:" + app; }).concat([
    "preferred://filemanager",
    "applications:dsnakes-social.desktop",
    "applications:dsnakes-games.desktop",
    "applications:dsnakes-news.desktop"
]));
tasks.writeConfig("showOnlyCurrentDesktop", false);
tasks.writeConfig("showOnlyCurrentActivity", false);

panel.addWidget("org.kde.plasma.panelspacer");

// Input-method switcher for languages that need one (same list as upstream).
var imeLanguages = ["as", "bn", "bo", "brx", "doi", "gu", "hi", "ja", "kn", "ko",
    "kok", "ks", "lep", "mai", "ml", "mni", "mr", "ne", "or", "pa",
    "sa", "sat", "sd", "si", "ta", "te", "th", "ur", "vi", "zh_CN", "zh_TW"];
if (imeLanguages.indexOf(languageId) !== -1) {
    panel.addWidget("org.kde.plasma.kimpanel");
}

var tray = panel.addWidget("org.kde.plasma.systemtray");
// Our own bell shows what you missed. KDE's goes behind the arrow, and still makes the pop-ups
var inner = desktopById(tray.readConfig("SystrayContainmentId"));
if (inner) {
    inner.currentConfigGroup = ["General"];
    inner.writeConfig("hiddenItems", ["org.kde.plasma.notifications"]);
}
// Sound, network, brightness and more in one panel, like Windows key + A
panel.addWidget("com.dsnakes.quick").globalShortcut = "Meta+A";
// What you missed, like Windows key + N
panel.addWidget("com.dsnakes.missed").globalShortcut = "Meta+N";
// 24-hour clock and day before month, in every language
var clock = panel.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("use24hFormat", 2);
clock.writeConfig("dateFormat", "custom");
clock.writeConfig("customDateFormat", "dd/MM/yyyy");
panel.addWidget("org.kde.plasma.showdesktop");

var desktopsArray = desktopsForActivity(currentActivity());
for (var j = 0; j < desktopsArray.length; j++) {
    desktopsArray[j].wallpaperPlugin = "org.kde.image";
    // DSnakes Today, top right on the main screen
    if (desktopsArray[j].screen === 0) {
        var area = screenGeometry(0);
        desktopsArray[j].addWidget("com.dsnakes.today", area.width - 400, 20, 380, 460);
    }
}
