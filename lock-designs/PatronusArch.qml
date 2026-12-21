// Cathedral of Magic — PatronusArch — Backlit Gothic Arch Lockscreen
// Built for Omarchy Lockscreen Explorer (io.github.sirjul1337.lock-explorer).
// Features a Canvas-drawn backlit gothic pointed-arch stained-glass frame over
// CarbonOLED black (#050608) with glowing Patronus Blue (#38BDF8 / #0EA5E9)
// clock typography, Golden Snitch (#FBBF24) finials, live weather, and
// Gryffindor Crimson (#DC2626) failed-attempt ward alerts.
import QtQuick
import QtQuick.Effects
import Quickshell
import qs.Commons
import "../plugins/io.github.sirjul1337.lock-explorer/designs"

DesignBase {
  id: lock
  inputItem: field.input
  chromeRadius: 4

  // Cathedral of Magic — CarbonOLED Jewel-Tone Palette
  readonly property color oledBlack: "#000000"
  readonly property color canvasBg: "#050608"
  readonly property color leadShadow: "#0d0f14"
  readonly property color obsidianStone: "#151923"
  readonly property color patronusBlue: "#38bdf8"
  readonly property color patronusDeep: "#0ea5e9"
  readonly property color patronusBright: "#7dd3fc"
  readonly property color snitchAmber: "#fbbf24"
  readonly property color fawkesCrimson: "#dc2626"
  readonly property color brightCrimson: "#ef4444"
  readonly property color basiliskEmerald: "#10b981"
  readonly property color parchmentInk: "#e8ecf2"
  readonly property color brightInk: "#f5f7fb"
  readonly property color leadSlate: "#7a8499"

  readonly property color archSurface: Qt.rgba(5 / 255, 6 / 255, 8 / 255, 0.88)
  readonly property color inputFill: Qt.rgba(13 / 255, 15 / 255, 20 / 255, 0.95)
  readonly property color softShadow: Qt.rgba(0, 0, 0, 0.90)

  readonly property string displayFont: {
    var fams = Qt.fontFamilies()
    var preferred = ["Copperplate Gothic Bold", "Garamond", "Georgia", "Noto Serif", "Liberation Serif"]
    for (var i = 0; i < preferred.length; i++) {
      if (fams.indexOf(preferred[i]) !== -1) return preferred[i]
    }
    return "serif"
  }

  readonly property string monoFont: {
    var fams = Qt.fontFamilies()
    var preferred = ["JetBrainsMono Nerd Font", "Adwaita Mono", "Liberation Mono", "DejaVu Sans Mono"]
    for (var i = 0; i < preferred.length; i++) {
      if (fams.indexOf(preferred[i]) !== -1) return preferred[i]
    }
    return "monospace"
  }

  property bool useImperial: true

  function parseWeatherUnit(jsonText) {
    try {
      var cfg = JSON.parse(jsonText)
      if (cfg && Array.isArray(cfg.plugins)) {
        for (var i = 0; i < cfg.plugins.length; i++) {
          var p = cfg.plugins[i]
          if (p && p.id === "io.github.sirjul1337.lock-explorer" && typeof p.weatherUnit === "string") {
            var pu = p.weatherUnit.toLowerCase()
            if (pu === "metric" || pu === "c") return false
            if (pu === "imperial" || pu === "f") return true
          }
        }
      }
      var layout = cfg && cfg.bar && cfg.bar.layout
      if (layout && typeof layout === "object") {
        var zones = Object.keys(layout)
        for (var z = 0; z < zones.length; z++) {
          var list = layout[zones[z]]
          if (!Array.isArray(list)) continue
          for (var j = 0; j < list.length; j++) {
            var entry = list[j]
            if (entry && entry.id === "omarchy.weather" && typeof entry.unit === "string") {
              var u = entry.unit.toLowerCase()
              if (u === "metric") return false
              if (u === "imperial") return true
            }
          }
        }
      }
    } catch (e) {}
    return true
  }

  CappedFile {
    path: Quickshell.env("HOME") + "/.config/omarchy/shell.json"
    maxBytes: 65536
    onLoaded: lock.useImperial = lock.parseWeatherUnit(text())
  }

  LiveWeather {
    id: weather
    lock: lock
  }

  readonly property string weatherTemp: weather.current
    ? (lock.useImperial ? weather.current.temp_F + "°F" : weather.current.temp_C + "°C")
    : ""
  readonly property string weatherDisplay: weatherTemp.length > 0
    ? (weather.condition.length > 0 ? weatherTemp + "  •  " + weather.condition.toUpperCase() : weatherTemp)
    : ""

  readonly property bool activeInput: lock.authenticatingPassword || lock.passwordText.length > 0

  // 1. Active Cathedral of Magic Stained-Glass Wallpaper
  Wallpaper {
    anchors.fill: parent
    lock: lock
    blur: 0.05
    dim: 0.28
    contrast: 0.06
    vignette: true
    vignetteTop: 0.40
    vignetteMiddle: 0.12
    vignetteBottom: 0.48
  }

  MouseArea {
    anchors.fill: parent
    hoverEnabled: true
    onClicked: { lock.wakeRequested(); lock.forcePasswordFocus() }
    onPositionChanged: lock.wakeRequested()
  }

  // 2. Centered Backlit Gothic Pointed-Arch Frame with Patronus Blue Clock
  Item {
    id: gothicFrame
    visible: !lock.hideTime
    anchors.horizontalCenter: parent.horizontalCenter
    anchors.bottom: authStack.top
    anchors.bottomMargin: Math.round(Math.max(26, Math.min(58, lock.height * 0.044)))
    width: Math.max(clockCol.implicitWidth + 220, 620)
    height: clockCol.implicitHeight + 188

    layer.enabled: true
    layer.effect: MultiEffect {
      shadowEnabled: true
      shadowColor: lock.softShadow
      shadowBlur: 0.88
      shadowVerticalOffset: 12
    }

    // Canvas-drawn Backlit Gothic Pointed Arch, Tracery Rose & Patronus Halo
    Canvas {
      id: archCanvas
      anchors.fill: parent
      onPaint: {
        var ctx = getContext("2d")
        ctx.clearRect(0, 0, width, height)

        var cx = width / 2
        var padX = 24
        var topY = 18
        var springY = 128
        var botY = height - 14
        var lx = padX
        var rx = width - padX

        // Soft Patronus Blue (#38BDF8) radial backlight halo inside arch
        var halo = ctx.createRadialGradient(cx, height * 0.46, 16, cx, height * 0.48, width * 0.48)
        halo.addColorStop(0.0, "rgba(56, 189, 248, 0.24)")
        halo.addColorStop(0.45, "rgba(14, 165, 233, 0.10)")
        halo.addColorStop(1.0, "rgba(5, 6, 8, 0.0)")
        ctx.fillStyle = halo
        ctx.fillRect(0, 0, width, height)

        // Pointed gothic lancet arch body fill
        function traceArch(inset) {
          var ilx = lx + inset
          var irx = rx - inset
          var itop = topY + inset * 1.15
          var ibot = botY - inset * 0.5
          var cY = itop + (springY - itop) * 0.34
          ctx.beginPath()
          ctx.moveTo(ilx, ibot)
          ctx.lineTo(ilx, springY)
          ctx.quadraticCurveTo(ilx, cY, cx, itop)
          ctx.quadraticCurveTo(irx, cY, irx, springY)
          ctx.lineTo(irx, ibot)
          ctx.closePath()
        }

        traceArch(0)
        ctx.fillStyle = "rgba(5, 6, 8, 0.90)"
        ctx.fill()

        // Outer stone bevel stroke
        ctx.strokeStyle = "#1c2434"
        ctx.lineWidth = 6.0
        ctx.stroke()

        // Glowing Patronus Blue inner leaded arch rim
        traceArch(8)
        var rimGrad = ctx.createLinearGradient(0, topY, 0, botY)
        rimGrad.addColorStop(0.0, "#7dd3fc")
        rimGrad.addColorStop(0.45, "#38bdf8")
        rimGrad.addColorStop(1.0, "#0ea5e9")
        ctx.strokeStyle = rimGrad
        ctx.lineWidth = 2.0
        ctx.stroke()

        // Delicate inner Gothic tracery hairline
        traceArch(16)
        ctx.strokeStyle = "rgba(56, 189, 248, 0.22)"
        ctx.lineWidth = 1.0
        ctx.stroke()

        // Cathedral Rose Oculus & Deathly Hallows Finial in upper arch apex
        var roseY = topY + 56
        var roseR = 24
        ctx.strokeStyle = "rgba(56, 189, 248, 0.52)"
        ctx.lineWidth = 1.6
        ctx.beginPath()
        ctx.arc(cx, roseY, roseR, 0, Math.PI * 2)
        ctx.stroke()

        // Hallows triangle inside rose
        ctx.strokeStyle = "rgba(251, 191, 36, 0.78)"
        ctx.lineWidth = 1.4
        ctx.beginPath()
        ctx.moveTo(cx, roseY - 15)
        ctx.lineTo(cx + 13.5, roseY + 10)
        ctx.lineTo(cx - 13.5, roseY + 10)
        ctx.closePath()
        ctx.stroke()

        // Resurrection stone & Elder Wand spine
        ctx.strokeStyle = "#7dd3fc"
        ctx.lineWidth = 1.2
        ctx.beginPath()
        ctx.arc(cx, roseY + 2, 6.2, 0, Math.PI * 2)
        ctx.stroke()

        ctx.strokeStyle = "#fbbf24"
        ctx.lineWidth = 1.3
        ctx.beginPath()
        ctx.moveTo(cx, roseY - 15)
        ctx.lineTo(cx, roseY + 10)
        ctx.stroke()

        // Apex Snitch-Gold keystone diamond
        ctx.fillStyle = "#fbbf24"
        ctx.beginPath()
        ctx.moveTo(cx, topY - 6)
        ctx.lineTo(cx + 5, topY + 2)
        ctx.lineTo(cx, topY + 10)
        ctx.lineTo(cx - 5, topY + 2)
        ctx.closePath()
        ctx.fill()

        // Bottom carved obsidian sill bar
        ctx.fillStyle = "#0d0f14"
        ctx.fillRect(lx - 10, botY - 4, width - (lx - 10) * 2, 8)
        ctx.strokeStyle = "rgba(56, 189, 248, 0.58)"
        ctx.lineWidth = 1.3
        ctx.beginPath()
        ctx.moveTo(lx, botY - 4)
        ctx.lineTo(rx, botY - 4)
        ctx.stroke()
      }
      onWidthChanged: requestPaint()
      onHeightChanged: requestPaint()
    }

    Column {
      id: clockCol
      anchors.horizontalCenter: parent.horizontalCenter
      anchors.bottom: parent.bottom
      anchors.bottomMargin: 36
      spacing: 10

      Text {
        anchors.horizontalCenter: parent.horizontalCenter
        text: "◆  CATHEDRAL OF MAGIC  //  EXPECTO PATRONUM  ◆"
        textFormat: Text.PlainText
        color: lock.patronusBright
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 0.72)
        font.weight: Font.Bold
        font.letterSpacing: 3.0
      }

      // Glowing Patronus Blue (#38BDF8) Cathedral Clock
      Row {
        anchors.horizontalCenter: parent.horizontalCenter
        spacing: 8

        Item {
          width: hhText.implicitWidth
          height: hhText.implicitHeight

          Text {
            x: 0; y: 3
            text: lock.clock("HH")
            textFormat: Text.PlainText
            color: lock.patronusBlue
            opacity: 0.36
            font.family: lock.displayFont
            font.pixelSize: Math.round(Style.font.baseSize * 7.2)
            font.weight: Font.Bold
            font.letterSpacing: 4
          }
          Text {
            id: hhText
            text: lock.clock("HH")
            textFormat: Text.PlainText
            color: lock.brightInk
            font.family: lock.displayFont
            font.pixelSize: Math.round(Style.font.baseSize * 7.2)
            font.weight: Font.Bold
            font.letterSpacing: 4
          }
        }

        Text {
          text: ":"
          textFormat: Text.PlainText
          color: lock.snitchAmber
          font.family: lock.displayFont
          font.pixelSize: Math.round(Style.font.baseSize * 5.8)
          font.weight: Font.Bold
          anchors.verticalCenter: parent.verticalCenter
          anchors.verticalCenterOffset: -4
        }

        Item {
          width: mmText.implicitWidth
          height: mmText.implicitHeight

          Text {
            x: 0; y: 3
            text: lock.clock("mm")
            textFormat: Text.PlainText
            color: lock.patronusDeep
            opacity: 0.42
            font.family: lock.displayFont
            font.pixelSize: Math.round(Style.font.baseSize * 7.2)
            font.weight: Font.Bold
            font.letterSpacing: 4
          }
          Text {
            id: mmText
            text: lock.clock("mm")
            textFormat: Text.PlainText
            color: lock.patronusBlue
            font.family: lock.displayFont
            font.pixelSize: Math.round(Style.font.baseSize * 7.2)
            font.weight: Font.Bold
            font.letterSpacing: 4
          }
        }
      }

      // Jewel-tone stained-glass divider bar
      Row {
        anchors.horizontalCenter: parent.horizontalCenter
        spacing: 6

        Rectangle { width: 82; height: 2; color: lock.patronusBlue }
        Rectangle { width: 52; height: 2; color: lock.snitchAmber }
        Rectangle { width: 24; height: 2; color: lock.basiliskEmerald }
        Rectangle { width: 16; height: 2; color: lock.fawkesCrimson }
      }

      Text {
        anchors.horizontalCenter: parent.horizontalCenter
        topPadding: 4
        text: (lock.date("dddd") + "  •  " + lock.date("MMM d, yyyy")).toUpperCase()
        textFormat: Text.PlainText
        color: lock.parchmentInk
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 0.84)
        font.weight: Font.Medium
        font.letterSpacing: 2.4
      }

      Text {
        visible: lock.weatherDisplay.length > 0
        anchors.horizontalCenter: parent.horizontalCenter
        text: lock.weatherDisplay
        textFormat: Text.PlainText
        color: lock.snitchAmber
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 0.78)
        font.weight: Font.Medium
        font.letterSpacing: 2.0
      }
    }
  }

  // 3. Alohomora Passcode Field & Status
  Column {
    id: authStack
    anchors.horizontalCenter: parent.horizontalCenter
    anchors.verticalCenter: parent.verticalCenter
    anchors.verticalCenterOffset: Math.round(lock.height * 0.24)
    spacing: 14

    PasswordField {
      id: field
      lock: lock
      anchors.horizontalCenter: parent.horizontalCenter
      width: 382
      height: 48
      radius: 4
      outlineThickness: 2
      showLockGlyph: false
      shakeOnFail: true
      textAlignment: TextInput.AlignHCenter
      placeholder: lock.tr("ALOHOMORA // PASSCODE")
      color: lock.inputFill
      textColor: lock.patronusBright
      mutedColor: lock.leadSlate
      accentColor: lock.snitchAmber
      errorColor: lock.brightCrimson
      outlineColor: lock.activeInput ? lock.patronusBlue : lock.obsidianStone
      outlineErrorColor: lock.fawkesCrimson
    }

    Binding {
      target: field.input
      property: "color"
      value: field.revealed ? lock.brightInk : lock.patronusBright
    }

    Text {
      anchors.horizontalCenter: parent.horizontalCenter
      opacity: lock.snapshotMode ? 0 : 0.90
      text: lock.failedAttempts > 0
        ? lock.tr(lock.failedAttempts === 1 ? "PROTECTIVE WARD: 1 FAILED ATTEMPT" : "PROTECTIVE WARD: %1 FAILED ATTEMPTS").arg(lock.failedAttempts)
        : (lock.userName.toUpperCase() + "  •  LUMOS MAXIMA")
      textFormat: Text.PlainText
      color: lock.failedAttempts > 0 ? lock.brightCrimson : lock.leadSlate
      font.family: lock.monoFont
      font.pixelSize: Math.round(Style.font.baseSize * 0.74)
      font.weight: Font.Medium
      font.letterSpacing: 2.2
    }
  }
}
