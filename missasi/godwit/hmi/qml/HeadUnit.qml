import QtQuick
import Godwit
import "DemoData.js" as D

// The 10.1" 1024x600 head unit screen
Item {
    id: screen
    width: 1024
    height: 600
    clip: true
    focus: true

    // The screen being opened loads synchronously, so the first frame already
    // has it. The rest load in the background shortly after and stay alive.
    // While the safety notice covers the screen, the one behind it loads in
    // the background too: at start-up that is Nav and its map engine, and the
    // notice should not wait for them.
    property bool preload: false
    Timer { interval: 1500; running: true; onTriggered: screen.preload = true }

    Rectangle { anchors.fill: parent; color: Theme.bg }

    Repeater {
        model: D.APPS
        delegate: Loader {
            id: page
            required property var modelData
            readonly property bool current: !Hmi.launcher && Hmi.app === modelData.id
            property bool visited: false
            onCurrentChanged: if (current) visited = true
            Component.onCompleted: if (current) visited = true

            // Navigation runs under the status and bottom bars, and a full
            // screen video covers them; other apps sit between them
            readonly property bool fullBleed: modelData.id === "nav" || (modelData.id === "videos" && Hmi.vidFull)
            x: fullBleed ? 0 : 24
            y: fullBleed ? 0 : 40 + 18
            width: fullBleed ? screen.width : screen.width - 48
            height: fullBleed ? screen.height : screen.height - 40 - 76 - 36

            active: visited || screen.preload
            asynchronous: !current || Hmi.noticeUp
            visible: current && status === Loader.Ready
            source: {
                var n = modelData.id;
                return "apps/" + { nav: "Nav", trails: "Trails", media: "Media", radio: "Radio", aircraft: "Aircraft", ships: "Ships", weather: "Weather", climate: "Climate", phone: "Phone",
                                   energy: "Energy", water: "Water", level: "Level", track: "Track", lights: "Lights", ambient: "Ambient",
                                   cams: "Cams", pictures: "Pictures", videos: "Videos", settings: "Settings" }[n] + "App.qml";
            }
        }
    }

    Loader {
        x: 0; y: 40
        width: screen.width
        height: screen.height - 40 - 76
        active: Hmi.launcher
        sourceComponent: Launcher {}
    }

    Loader {
        x: 0; y: 40
        width: screen.width
        height: screen.height - 40 - 76
        active: Hmi.trailNaming
        sourceComponent: TrailNameSheet {}
    }

    StatusBar { visible: !Hmi.vidFull; anchors.left: parent.left; anchors.right: parent.right; anchors.top: parent.top }
    BottomBar { visible: !Hmi.vidFull; anchors.left: parent.left; anchors.right: parent.right; anchors.bottom: parent.bottom }

    Loader {
        x: 24; y: 40 + 10
        width: screen.width - 48
        active: Hmi.incoming
        sourceComponent: IncomingBanner {}
    }

    Loader {
        x: 24; y: 40 + 10
        width: screen.width - 48
        active: !!Hmi.msgNote && !Hmi.incoming
        sourceComponent: MessageBanner {}
    }

    Loader {
        x: 24; y: 40 + 10
        width: screen.width - 48
        active: Hmi.asking && !Hmi.incoming
        sourceComponent: AssistantBanner {}
    }

    // A knob's touch controls, above that knob's end of the bottom bar
    Loader {
        active: Hmi.knobPanel >= 0
        x: Hmi.knobPanel === 1 ? screen.width - 12 - (item ? item.width : 0) : 12
        y: screen.height - 76 - 12 - (item ? item.height : 0)
        sourceComponent: KnobPanel { side: Hmi.knobPanel }
    }

    // Miss Sassy mascot corner — non-obstructive presentation outside critical
    // content area. Costume follows the active app; never obscures camera,
    // navigation or warnings. Placeholder vector rendering; replaced with
    // rendered MISSASI assets from MISSASI/assets/master/ when available.
    Item {
        id: missSassyCorner
        anchors.bottom: parent.bottom
        anchors.right: parent.right
        width: 96
        height: 96
        visible: !Hmi.vidFull && !Hmi.noticeUp && !Hmi.bannerUp
        opacity: Hmi.app === "cams" ? 0.6 : 1

        // Body (soft pink per character bible)
        Rectangle { x: 28; y: 36; width: 40; height: 24; radius: 12; color: "#FFC8DD" }
        // Head
        Rectangle { x: 16; y: 8; width: 64; height: 44; radius: 22; color: "#FFC8DD" }
        // Ears
        Rectangle { x: 4; y: 2; width: 16; height: 20; radius: 8; color: "#EF83B8" }
        Rectangle { x: 76; y: 4; width: 16; height: 20; radius: 8; color: "#EF83B8" }
        // Eyes
        Rectangle { x: 28; y: 16; width: 6; height: 8; radius: 2; color: "#351B39" }
        Rectangle { x: 56; y: 16; width: 6; height: 8; radius: 2; color: "#351B39" }
        // Snout
        Rectangle { x: 36; y: 28; width: 24; height: 14; radius: 7; color: "#FFD7E8" }
        // Signature headphones (always present)
        Rectangle { x: 12; y: 4; width: 4; height: 16; color: "#FFB6D9" }
        Rectangle { x: 80; y: 4; width: 4; height: 16; color: "#FFB6D9" }
        Rectangle { x: 16; y: 2; width: 64; height: 6; radius: 3; color: "#FFB6D9" }
        Rectangle { x: 6; y: 8; width: 10; height: 10; radius: 5; color: "#FFB6D9" }
        Rectangle { x: 80; y: 8; width: 10; height: 10; radius: 5; color: "#FFB6D9" }
    }

    // Alert banner: a carbon monoxide or propane alarm first, then vehicle
    // interlocks, shore power, doors open and the camper's air, then transient alerts
    Rectangle {
        id: alertBanner
        readonly property string alarm: Hmi.safetyAlarm()
        readonly property string notice: Hmi.camperNotice()
        readonly property string msg: alarm !== "" ? alarm
                                    : Hmi.interlock() ? (Hmi.level.jacks === "Retracting" ? "Retracting jacks · stay stopped" : "Jacks down · retract before driving")
                                    : (Hmi.gear !== "P" && Hmi.energy.shore) ? "Shore power connected · unplug before driving"
                                    : notice !== "" ? notice
                                    : Hmi.alert ? Hmi.alert.msg : ""
        visible: msg !== ""
        anchors.horizontalCenter: parent.horizontalCenter
        y: 40 + (Hmi.bannerUp ? 104 : 12)
        width: alertRow.implicitWidth + 48
        height: 54
        radius: 24
        color: Theme.heat
        Row {
            id: alertRow
            anchors.centerIn: parent
            spacing: 10
            Icon { name: "warning"; color: Theme.onAlert; size: 24; anchors.verticalCenter: parent.verticalCenter }
            Text { text: alertBanner.msg; color: Theme.onAlert; font.pixelSize: 20; font.weight: Font.Bold; anchors.verticalCenter: parent.verticalCenter }
        }
    }

    VolumeHud {
        z: 10
        anchors.horizontalCenter: parent.horizontalCenter
        y: 40 + (Hmi.bannerUp ? 104 : 12)
    }

    Rectangle {
        visible: Hmi.toastMsg !== ""
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 76 + 14
        width: toastText.implicitWidth + 44
        height: toastText.implicitHeight + 24
        radius: 24
        color: Theme.tx
        Text { id: toastText; anchors.centerIn: parent; text: Hmi.toastMsg; color: Theme.bg; font.pixelSize: 17; font.weight: Font.DemiBold }
    }

    // Driver safety notice: covers everything until accepted, except the
    // cameras, which never wait behind it
    Loader {
        anchors.fill: parent
        active: Hmi.noticeUp
        sourceComponent: SafetyNotice {}
    }

    // Screen brightness. Replace with the panel backlight once it is wired.
    Rectangle {
        anchors.fill: parent
        color: "#000000"
        opacity: (100 - Hmi.prefs.bright) / 100 * 0.6
    }

    // Keyboard stand-ins for the knobs, as in the mockup:
    // left a/d turn, s press; right j/l turn, k press; Shift+press = hold
    Keys.onPressed: (event) => {
        var map = { "a": [0, -1], "d": [0, 1], "s": [0, 0], "j": [1, -1], "l": [1, 1], "k": [1, 0] };
        var m = map[event.text.toLowerCase()];
        if (!m) return;
        event.accepted = true;
        if (m[1] !== 0) { Knobs.turn(m[0], m[1]); return; }
        if (event.isAutoRepeat) return;
        if (event.modifiers & Qt.ShiftModifier) Knobs.hold(m[0]); else Knobs.press(m[0]);
    }
}
