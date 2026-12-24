pragma Singleton
import QtQuick

// Our windows follow the colours chosen for the whole desktop: light or dark,
// and the accent colour.
QtObject {
    id: look
    readonly property SystemPalette system: SystemPalette { }
    readonly property bool dark: system.window.hslLightness < 0.5
    function veil(a) { return dark ? Qt.rgba(1, 1, 1, a) : Qt.rgba(0, 0.08, 0.03, a) }
    readonly property color window: system.window
    readonly property color side: Qt.tint(system.window, veil(0.028))
    readonly property color popup: dark ? Qt.tint(system.window, veil(0.08)) : "#ffffff"
    readonly property color text: system.windowText
    readonly property color dim: Qt.alpha(system.windowText, dark ? 0.64 : 0.68)
    readonly property color card: veil(0.052)
    readonly property color hover: veil(0.115)
    readonly property color press: veil(0.17)
    readonly property color track: veil(0.22)
    readonly property color accent: system.highlight
    readonly property color accentHover: Qt.lighter(system.highlight, 1.12)
    readonly property color accentSoft: Qt.alpha(system.highlight, 0.16)
    readonly property color onAccent: system.highlight.hslLightness > 0.42 ? "#08140a" : "#ffffff"
    // Our texts in your language; the same rules as dsnakes_words.py. Here and
    // not in a QTranslator in Python: Qt asks those from other threads while a
    // window loads, and then the two can wait for each other forever.
    readonly property var words: typeof translations === "string" ? JSON.parse(translations) : ({})
    readonly property bool translated: Object.keys(words).length > 0
    function tr(text) {
        text = String(text === undefined || text === null ? "" : text)
        const word = text.trim()
        if (!translated || !word) return text
        let found = words[word]
        if (found === undefined) {
            const number = /\d+(?:[.,]\d+)?/g, numbers = word.match(number)
            if (numbers) {
                found = words[word.replace(number, "#")]
                if (found !== undefined) for (const n of numbers) found = found.replace("#", () => n)
            }
        }
        if (found) return text.replace(word, () => found)
        // Put together from lines or sentences: each on its own
        const lines = text.split("\n")
        if (lines.length > 1) return lines.map(tr).join("\n")
        const sentences = []
        let start = 0
        for (let i = 1; i < text.length; i++)
            if (text[i] === " " && ".!?…".indexOf(text[i - 1]) >= 0) { sentences.push(text.slice(start, i)); start = i + 1 }
        sentences.push(text.slice(start))
        return sentences.length > 1 ? sentences.map(tr).join(" ") : text
    }
    readonly property color good: dark ? "#6fd474" : "#2e7d32"
}
