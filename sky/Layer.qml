import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Wayland

ShellRoot {
    id: root
    property bool showClock: false
    property string oldPath: ""
    property string emptyPath: ""
    property string newPath: ""
    property int durationMs: 1400
    property real progress: 0
    property bool covering: false
    property bool moving: emptyPath !== ""
    SystemClock { id: clock; precision: SystemClock.Minutes }

    function clearCover() {
        guard.stop()
        fade.stop()
        covering = false
        oldPath = ""
        emptyPath = ""
        newPath = ""
        progress = 0
    }

    IpcHandler {
        target: "kasane"
        function clockVisible(enable: bool): void { root.showClock = enable }
        function prepare(previous: string, empty: string, next: string, ms: int): string {
            if (root.covering) return "busy"
            root.durationMs = ms
            root.oldPath = previous
            root.emptyPath = empty
            root.newPath = next
            root.covering = true
            guard.restart()
            return "loading"
        }
        function status(): string {
            if (!root.covering) return "idle"
            if (fade.running) return "playing"
            if (!covers.instances.length) return "waiting"
            for (const item of covers.instances)
                if (!item.ready) return "waiting"
            return "ready"
        }
        function play(): void { fade.start() }
        function cancel(): void { root.clearCover() }
    }

    // If the publisher disappears, never leave a stale cover on the desktop.
    Timer { id: guard; interval: 13000; onTriggered: root.clearCover() }
    SequentialAnimation {
        id: fade
        NumberAnimation {
            target: root; property: "progress"
            from: 0; to: 1; duration: root.durationMs
            easing.type: Easing.Linear
        }
        // Keep the completed frame opaque until the native reveal has settled.
        PauseAnimation { duration: 450 }
        ScriptAction { script: root.clearCover() }
    }

    Variants {
        id: covers
        model: Quickshell.screens
        PanelWindow {
            id: cover
            required property var modelData
            screen: modelData
            visible: root.covering
            anchors { top: true; bottom: true; left: true; right: true }
            WlrLayershell.layer: WlrLayer.Bottom
            WlrLayershell.namespace: "hoshimori-fade"
            exclusionMode: ExclusionMode.Ignore
            color: "transparent"
            mask: Region {}
            readonly property bool ready: old.status === Image.Ready && incoming.status === Image.Ready &&
                (!root.moving || empty.status === Image.Ready)
            function ease(value) {
                let t = Math.max(0, Math.min(1, value))
                return t*t*(3-2*t)
            }
            component Plate: Image {
                anchors.fill: parent
                fillMode: Image.PreserveAspectCrop
                cache: false
                asynchronous: true
            }
            Plate { id: old; source: root.oldPath }
            // The empty scene stays fully opaque throughout the second fade.
            Plate {
                id: empty
                source: root.emptyPath
                opacity: cover.ease(root.progress / 0.46)
            }
            Plate {
                id: incoming
                source: root.newPath
                opacity: cover.ease(root.moving ? (root.progress - 0.54) / 0.46 : root.progress)
            }
            TimeLabel { visible: root.showClock; anchors.rightMargin: 64; anchors.bottomMargin: 54 }
        }
    }
    component TimeLabel: Column {
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        spacing: 2
        Text {
            anchors.right: parent.right
            text: Qt.formatTime(clock.date, "HH:mm")
            font.family: "monospace"
            font.pixelSize: 42
            color: "#ccecded8"
        }
        Text {
            anchors.right: parent.right
            text: Qt.locale("en_US").toString(clock.date, "ddd   dd MMM yyyy").toUpperCase()
            font.family: "monospace"
            font.pixelSize: 14
            font.letterSpacing: 1
            color: "#c2d7ada6"
        }
    }
    Variants {
        model: Quickshell.screens
        PanelWindow {
            required property var modelData
            screen: modelData
            visible: root.showClock && !root.covering
            anchors { bottom: true; right: true }
            margins { bottom: 54; right: 64 }
            implicitWidth: 210
            implicitHeight: 82
            WlrLayershell.layer: WlrLayer.Bottom
            WlrLayershell.namespace: "hoshimori-clock"
            exclusionMode: ExclusionMode.Ignore
            color: "transparent"
            mask: Region {}
            TimeLabel {}
        }
    }
}
