// Cathedral of Magic — GreatHallAmber — Candlelight Amber & Gryffindor Crimson Lockscreen
// Built for Omarchy Lockscreen Explorer (io.github.sirjul1337.lock-explorer).
// Anchors a warm Great Hall CarbonOLED (#050608) telemetry plaque along the
// bottom-left so the stained-glass cathedral window art stays unobstructed,
// featuring Golden Snitch Amber (#FBBF24 / #F59E0B) clock typography,
// subtle Gryffindor Crimson (#DC2626) accents, and a Canvas-drawn gothic crest.
import QtQuick
import QtQuick.Effects
import Quickshell
import qs.Commons
import "../plugins/io.github.sirjul1337.lock-explorer/designs"

DesignBase {
  id: lock
  inputItem: field.input
  chromeRadius: 4

  readonly property int marginX: Math.round(Math.max(48, width * 0.048))
  readonly property int marginY: Math.round(Math.max(44, height * 0.056))
  readonly property int hudWidth: Math.min(454, Math.round(width * 0.31))

  // Cathedral of Magic — Great Hall Candlelight Palette
  readonly property color oledBlack: "#000000"
  readonly property color canvasBg: "#050608"
  readonly property color leadShadow: "#0d0f14"
  readonly property color obsidianStone: "#151923"
  readonly property color snitchAmber: "#fbbf24"
  readonly property color candleAmber: "#f59e0b"
  readonly property color fawkesCrimson: "#dc2626"
  readonly property color brightCrimson: "#ef4444"
  readonly property color patronusBlue: "#38bdf8"
  readonly property color basiliskEmerald: "#10b981"
  readonly property color parchmentInk: "#e8ecf2"
  readonly property color brightInk: "#f5f7fb"
  readonly property color leadSlate: "#7a8499"

  readonly property color panelSurface: Qt.rgba(5 / 255, 6 / 255, 8 / 255, 0.90)
  readonly property color inputFill: Qt.rgba(13 / 255, 15 / 255, 20 / 255, 0.96)
  readonly property color softShadow: Qt.rgba(0, 0, 0, 0.88)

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
    blur: 0.03
    dim: 0.16
    contrast: 0.05
    vignette: true
    vignetteTop: 0.24
    vignetteMiddle: 0.05
    vignetteBottom: 0.38
  }

  MouseArea {
    anchors.fill: parent
    hoverEnabled: true
    onClicked: { lock.wakeRequested(); lock.forcePasswordFocus() }
    onPositionChanged: lock.wakeRequested()
  }

  // 2. Bottom-Left Great Hall Candlelight Amber & Crimson Rail
  Rectangle {
    id: hudCard
    anchors.left: parent.left
    anchors.bottom: parent.bottom
    anchors.leftMargin: lock.marginX
    anchors.bottomMargin: lock.marginY
    width: lock.hudWidth
    height: hudCol.implicitHeight + 48
    radius: 4
    color: lock.panelSurface
    border.width: 1
    border.color: "#2a2318"

    layer.enabled: true
    layer.effect: MultiEffect {
      shadowEnabled: true
      shadowColor: lock.softShadow
      shadowBlur: 0.84
      shadowVerticalOffset: 10
    }

    // Left 4px Great Hall Banner Spine (Golden Snitch Amber -> Gryffindor Crimson -> Amber)
    Column {
      anchors.left: parent.left
      anchors.top: parent.top
      anchors.bottom: parent.bottom
      width: 4
      spacing: 0

      Rectangle { width: 4; height: parent.height * 0.56; color: lock.snitchAmber }
      Rectangle { width: 4; height: parent.height * 0.28; color: lock.fawkesCrimson }
      Rectangle { width: 4; height: parent.height * 0.16; color: lock.candleAmber }
    }

    Column {
      id: hudCol
      anchors.left: parent.left
      anchors.right: parent.right
      anchors.verticalCenter: parent.verticalCenter
      anchors.leftMargin: 24
      anchors.rightMargin: 22
      spacing: 11

      // Header row with Canvas-drawn Golden Snitch & Gothic Candle Emblem
      Row {
        visible: !lock.hideTime
        spacing: 12

        Canvas {
          id: crestCanvas
          width: 44
          height: 44
          anchors.verticalCenter: parent.verticalCenter
          onPaint: {
            var ctx = getContext("2d")
            ctx.clearRect(0, 0, width, height)
            var cx = 22, cy = 22

            // Warm candlelight radial glow
            var g = ctx.createRadialGradient(cx, cy, 3, cx, cy, 20)
            g.addColorStop(0.0, "rgba(251, 191, 36, 0.36)")
            g.addColorStop(0.65, "rgba(220, 38, 38, 0.14)")
            g.addColorStop(1.0, "rgba(5, 6, 8, 0.0)")
            ctx.fillStyle = g
            ctx.fillRect(0, 0, width, height)

            // Gothic shield / lancet emblem frame
            ctx.beginPath()
            ctx.moveTo(cx, 3)
            ctx.quadraticCurveTo(38, 10, 38, 22)
            ctx.lineTo(38, 33)
            ctx.lineTo(cx, 41)
            ctx.lineTo(6, 33)
            ctx.lineTo(6, 22)
            ctx.quadraticCurveTo(6, 10, cx, 3)
            ctx.closePath()
            ctx.fillStyle = "#0d0f14"
            ctx.fill()
            ctx.strokeStyle = "#fbbf24"
            ctx.lineWidth = 1.6
            ctx.stroke()

            // Inner crimson chevron trim
            ctx.strokeStyle = "#dc2626"
            ctx.lineWidth = 1.4
            ctx.beginPath()
            ctx.moveTo(11, 29)
            ctx.lineTo(cx, 36)
            ctx.lineTo(33, 29)
            ctx.stroke()

            // Floating candle & golden flame
            ctx.fillStyle = "#e8ecf2"
            ctx.fillRect(cx - 2.5, 19, 5, 11)
            ctx.fillStyle = "#fbbf24"
            ctx.beginPath()
            ctx.moveTo(cx, 9)
            ctx.quadraticCurveTo(cx + 4.5, 15, cx, 19)
            ctx.quadraticCurveTo(cx - 4.5, 15, cx, 9)
            ctx.closePath()
            ctx.fill()
          }
        }

        Column {
          anchors.verticalCenter: parent.verticalCenter
          spacing: 2

          Text {
            text: lock.fingerprintConfigured
              ? lock.fingerprintHint(lock.tr("BIOMETRIC VERIFIED")).toUpperCase()
              : "THE GREAT HALL  //  CANDLELIGHT"
            textFormat: Text.PlainText
            color: lock.snitchAmber
            font.family: lock.monoFont
            font.pixelSize: Math.round(Style.font.baseSize * 0.74)
            font.weight: Font.Bold
            font.letterSpacing: 2.2
          }

          Text {
            text: "CATHEDRAL OF MAGIC  •  HOGWARTS"
            textFormat: Text.PlainText
            color: lock.brightCrimson
            font.family: lock.monoFont
            font.pixelSize: Math.round(Style.font.baseSize * 0.68)
            font.weight: Font.Medium
            font.letterSpacing: 1.8
          }
        }
      }

      // Warm Great Hall Golden Snitch Amber (#FBBF24) Clock
      Text {
        visible: !lock.hideTime
        width: parent.width
        text: lock.clock("HH:mm")
        textFormat: Text.PlainText
        color: lock.snitchAmber
        font.family: lock.displayFont
        font.pixelSize: Math.round(Style.font.baseSize * 5.2)
        font.weight: Font.Bold
        font.letterSpacing: 3
        minimumPixelSize: 28
        fontSizeMode: Text.HorizontalFit
        lineHeight: 0.92
      }

      // Subtle Amber & Crimson Gothic Divider
      Row {
        visible: !lock.hideTime
        spacing: 5
        Rectangle { width: 120; height: 2; color: lock.snitchAmber }
        Rectangle { width: 42; height: 2; color: lock.fawkesCrimson }
        Rectangle { width: 24; height: 2; color: lock.candleAmber }
      }

      // Date + Weather readout
      Column {
        visible: !lock.hideTime
        spacing: 3

        Text {
          text: (lock.date("ddd") + "  •  " + lock.date("d MMM yyyy")).toUpperCase()
          textFormat: Text.PlainText
          color: lock.parchmentInk
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.82)
          font.weight: Font.Medium
          font.letterSpacing: 2.0
        }

        Text {
          visible: lock.weatherDisplay.length > 0
          text: lock.weatherDisplay
          textFormat: Text.PlainText
          color: lock.candleAmber
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.76)
          font.weight: Font.Medium
          font.letterSpacing: 1.6
        }
      }

      // Passcode input
      PasswordField {
        id: field
        lock: lock
        width: parent.width
        height: 44
        radius: 4
        outlineThickness: 2
        showLockGlyph: true
        shakeOnFail: true
        textAlignment: TextInput.AlignLeft
        placeholder: lock.tr("SPEAK FRIEND // PASSCODE")
        color: lock.inputFill
        textColor: lock.snitchAmber
        mutedColor: lock.leadSlate
        accentColor: lock.fawkesCrimson
        errorColor: lock.brightCrimson
        outlineColor: lock.activeInput ? lock.snitchAmber : lock.obsidianStone
        outlineErrorColor: lock.fawkesCrimson
      }

      Binding {
        target: field.input
        property: "color"
        value: field.revealed ? lock.brightInk : lock.snitchAmber
      }

      // Footer
      Text {
        opacity: lock.snapshotMode ? 0 : 0.86
        text: lock.failedAttempts > 0
          ? lock.tr(lock.failedAttempts === 1 ? "GRYFFINDOR WARD: 1 FAILED ATTEMPT" : "GRYFFINDOR WARD: %1 FAILED ATTEMPTS").arg(lock.failedAttempts)
          : (lock.userName.toUpperCase() + "  •  DRACO DORMIENS NUNQUAM TITILLANDUS")
        textFormat: Text.PlainText
        color: lock.failedAttempts > 0 ? lock.brightCrimson : lock.leadSlate
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 0.68)
        font.weight: Font.Medium
        font.letterSpacing: 1.4
      }
    }
  }
}
