import QtQuick

// The weather for the town chosen with dsnakesos-weather. Without a town
// nothing is asked. Only the rounded place is sent, to open-meteo.com.
Item {
    id: sky
    visible: false
    property string api: "https://api.open-meteo.com/v1/forecast"
    property string town: ""
    property string place: ""
    property var now: null
    property double asked: 0
    readonly property bool fahrenheit: Qt.locale().measurementSystem === Locale.ImperialUSSystem
    // Clear, partly cloudy, cloudy, fog, rain, snow, showers, thunderstorm
    readonly property var words: ({
        en: ["Clear", "Partly cloudy", "Cloudy", "Fog", "Rain", "Snow", "Showers", "Thunderstorm"],
        nl: ["Helder", "Half bewolkt", "Bewolkt", "Mist", "Regen", "Sneeuw", "Buien", "Onweer"],
        de: ["Klar", "Teils bewölkt", "Bewölkt", "Nebel", "Regen", "Schnee", "Schauer", "Gewitter"],
        fr: ["Dégagé", "Partiellement nuageux", "Nuageux", "Brouillard", "Pluie", "Neige", "Averses", "Orage"],
        es: ["Despejado", "Parcialmente nublado", "Nublado", "Niebla", "Lluvia", "Nieve", "Chubascos", "Tormenta"],
        pl: ["Bezchmurnie", "Częściowe zachmurzenie", "Pochmurno", "Mgła", "Deszcz", "Śnieg", "Przelotne opady", "Burza"]
    })

    // The numbers are weather codes of the WMO
    function kind(code) {
        if (code <= 0) return 0
        if (code <= 2) return 1
        if (code === 3) return 2
        if (code <= 48) return 3
        if (code <= 67) return 4
        if (code <= 77 || code === 85 || code === 86) return 5
        return code <= 82 ? 6 : 7
    }
    function refresh() {
        const spot = place
        if (!/^-?\d{1,2}\.\d+,-?\d{1,3}\.\d+$/.test(spot)) { now = null; return }
        const [north, east] = spot.split(",")
        const x = new XMLHttpRequest()
        x.onreadystatechange = function () {
            if (x.readyState !== XMLHttpRequest.DONE || spot !== sky.place) return
            try {
                const a = JSON.parse(x.responseText), numbers = [a.current.temperature_2m, a.daily.temperature_2m_max[0], a.daily.temperature_2m_min[0]]
                if (x.status !== 200 || !numbers.every(n => typeof n === "number")) throw new Error()
                now = { now: Math.round(numbers[0]), high: Math.round(numbers[1]), low: Math.round(numbers[2]),
                        rain: Math.round(a.daily.precipitation_probability_max[0] || 0), kind: kind(Number(a.current.weather_code)) }
                asked = Date.now()
                clock.interval = 1800000
            } catch (e) {
                console.warn("DSnakes Today: no usable weather - status", x.status)
                if (Date.now() - asked > 7200000) now = null // old weather is worse than none
                clock.interval = 300000
            }
            clock.restart()
        }
        x.open("GET", api + "?latitude=" + north + "&longitude=" + east + "&current=temperature_2m,weather_code&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max&forecast_days=1&timezone=auto" + (fahrenheit ? "&temperature_unit=fahrenheit" : ""))
        x.setRequestHeader("User-Agent", "DsnakesOS/0.2")
        x.send()
    }
    onPlaceChanged: { now = null; asked = 0; clock.stop(); Qt.callLater(refresh) }
    Timer { id: clock; onTriggered: sky.refresh() }
}
