import QtQuick
import Quickshell
import Quickshell.Io
import qs.Commons
import qs.Ui

// Omnemo bar widget: memory count and what the machine learned today,
// read from `omnemo stats --json` once a minute (and on click).
//
// Degrades honestly: if the CLI is missing or errors, the widget shows
// "𝍇 ?" rather than a stale or invented number. Until the first run
// answers it shows "𝍇 …"; a failed first run is retried once after ~3 s
// before "?" appears, because that run can race the plugin hot-load (#2).
BarWidget {
  id: root
  moduleName: "omnemo.memory"

  // -2 = the first run has not answered yet, -1 = the CLI failed.
  property int memoryCount: -2
  property int learnedToday: 0
  property bool runFailed: false
  property bool retried: false

  readonly property string displayText: memoryCount === -2
    ? "𝍇 …"
    : memoryCount < 0
    ? "𝍇 ?"
    : (learnedToday > 0
        ? "𝍇 " + memoryCount + " +" + learnedToday
        : "𝍇 " + memoryCount)

  readonly property int refreshIntervalSec: 60

  function refresh() {
    if (statsProcess.running) return
    root.runFailed = false
    statsProcess.running = true
  }

  function failed() {
    // A failed run can report twice (exit code and empty output): count it once.
    if (root.runFailed) return
    root.runFailed = true
    if (root.memoryCount === -2 && !root.retried) {
      root.retried = true
      retryTimer.start()
      return
    }
    root.memoryCount = -1
  }

  function applyStats(text) {
    try {
      var s = JSON.parse(text)
      root.memoryCount = s.memory_count
      root.learnedToday = s.learned_today
    } catch (e) {
      root.failed()
    }
  }

  implicitWidth: button.implicitWidth
  implicitHeight: button.implicitHeight

  Process {
    id: statsProcess
    // pipx puts omnemo in ~/.local/bin; the shell's PATH may not include it.
    command: ["/bin/sh", "-c", "PATH=\"$HOME/.local/bin:$PATH\" exec omnemo stats --json"]
    stdout: StdioCollector {
      onStreamFinished: root.applyStats(text)
    }
    onExited: function(exitCode) {
      if (exitCode !== 0) root.failed()
    }
  }

  Timer {
    id: retryTimer
    interval: 3000
    repeat: false
    onTriggered: root.refresh()
  }

  Timer {
    interval: root.refreshIntervalSec * 1000
    running: true
    repeat: true
    triggeredOnStart: true
    onTriggered: root.refresh()
  }

  WidgetButton {
    id: button
    anchors.fill: parent
    bar: root.bar
    text: root.vertical ? "𝍇" : root.displayText
    labelVisible: true
    hasVisualContent: text !== ""
    horizontalMargin: 8.75
    verticalPadding: 8.75

    onPressed: function(b) {
      root.refresh()
    }
  }
}
