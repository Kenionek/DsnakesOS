import QtQuick

QtObject {
    property string language: Qt.locale().name.slice(0, 2)
    readonly property var t: all[language] || all.en
    readonly property var all: ({
        en: { title: "Notifications", none: "You didn't miss anything.", clear: "Clear all", all: "Show all", less: "Show less", remove: "Remove", settings: "Notification settings", isNew: "New", missed: "New: #", quiet: "Do not disturb is on" },
        nl: { title: "Meldingen", none: "Je hebt niets gemist.", clear: "Alles wissen", all: "Alles tonen", less: "Minder tonen", remove: "Verwijderen", settings: "Instellingen voor meldingen", isNew: "Nieuw", missed: "Nieuw: #", quiet: "Niet storen staat aan" },
        de: { title: "Benachrichtigungen", none: "Du hast nichts verpasst.", clear: "Alle löschen", all: "Alle anzeigen", less: "Weniger anzeigen", remove: "Entfernen", settings: "Benachrichtigungseinstellungen", isNew: "Neu", missed: "Neu: #", quiet: "Nicht stören ist an" },
        fr: { title: "Notifications", none: "Vous n'avez rien manqué.", clear: "Tout effacer", all: "Tout afficher", less: "Afficher moins", remove: "Supprimer", settings: "Paramètres des notifications", isNew: "Nouveau", missed: "Nouveau : #", quiet: "Ne pas déranger est activé" },
        es: { title: "Notificaciones", none: "No te has perdido nada.", clear: "Borrar todo", all: "Mostrar todo", less: "Mostrar menos", remove: "Quitar", settings: "Ajustes de notificaciones", isNew: "Nuevo", missed: "Nuevo: #", quiet: "No molestar está activado" },
        pl: { title: "Powiadomienia", none: "Nic Cię nie ominęło.", clear: "Wyczyść wszystko", all: "Pokaż wszystkie", less: "Pokaż mniej", remove: "Usuń", settings: "Ustawienia powiadomień", isNew: "Nowe", missed: "Nowe: #", quiet: "Tryb Nie przeszkadzać jest włączony" }
    })
}
