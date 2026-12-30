# Een probleem oplossen

Begin met **DSnakes Reparatie**: typ `fix` in Start. Het zoekt uit waarom internet, geluid, Bluetooth, de printer of de taakbalk niet werkt, en heeft een knop om het te repareren.

Voor al het andere is er **DSnakes Hello > Pc-controle**. Die vindt de meest voorkomende oorzaken. En probeer opnieuw op te starten: dat lost echt veel op.

## Geen geluid

- Klik op de luidspreker bij de klok en kies de juiste uitgang. Een monitor aan HDMI neemt het geluid vaak over.
- Instellingen > Systeem > Geluid: controleer of het volume niet op nul staat en het profiel niet op Uit.
- Nog steeds niets? Typ `systemctl --user restart pipewire wireplumber` in Konsole. Dat herstart alleen het geluid.

## Geen wifi of internet

- Klik op het netwerkpictogram bij de klok. Staat wifi aan en de vliegtuigmodus uit?
- Helemaal geen netwerken? Sommige laptops hebben een toets of schakelaar voor wifi.
- Wel verbonden, maar pagina's openen niet? Zet Instellingen > Geavanceerd > Versleutelde DNS uit en probeer het opnieuw.
- Geen wifi-hardware gevonden: sluit een kabel aan of deel het internet van je telefoon via usb, en installeer updates. Start daarna opnieuw op.

## Het scherm blijft zwart na een update

- Wacht eerst twee minuten.
- Start opnieuw op en kies een oudere of andere kernel in het startmenu van de pc, als die er staat.
- Staan er momentopnamen in dat menu? Kies de nieuwste van vóór de update. Je eigen bestanden blijven zoals ze zijn.
- Met een NVIDIA-kaart: druk op **Ctrl+Alt+F3**, log in en typ `sudo chwd -a`. Dat installeert het juiste stuurprogramma opnieuw.

## Updates mislukken

Het venster Bijwerken zegt wat er misging en heeft daar een knop voor. Zolang er staat dat er niets veranderd is, kun je veilig opnieuw opstarten. **Is de update halverwege gestopt?** Laat de pc aan en kies **Opnieuw proberen**: dat maakt hem af.

In de terminal zijn de meldingen in het Engels:

| Er staat | Wat je doet |
|---|---|
| unable to lock database | Instellingen > Geavanceerd > Updates ontgrendelen |
| invalid or corrupted package (PGP signature) | Instellingen > Geavanceerd > Pakketsleutels herstellen |
| failed retrieving file, of heel traag | Instellingen > Geavanceerd > De snelste downloadservers zoeken |
| not enough free disk space | Instellingen > Geavanceerd > Opruimen |
| exists in filesystem | Vraag eerst hulp voordat je iets forceert: je kunt iets overschrijven dat je nodig hebt |

## Een app hangt

Druk op **Meta+Ctrl+Esc** en klik op het venster. Of rechtsklik op Start > Taakbeheer en beëindig de app daar.

## De hele pc hangt

- Druk op **Ctrl+Alt+F3**. Zie je een tekst om in te loggen, log dan in en typ `systemctl reboot`.
- Gebeurt er niets? Houd de aan-uitknop tien seconden ingedrukt. Wat je niet had opgeslagen, ben je kwijt.

## De taakbalk of het bureaublad is weg of in de war

- Instellingen > Persoonlijk > **Terug naar het DSnakes-uiterlijk** zet het terug.
- Helemaal geen taakbalk? Druk op **Alt+Space**, typ `konsole` en daarin `systemctl --user restart plasma-plasmashell`.

## Bluetooth maakt geen verbinding

Verwijder het apparaat in Instellingen > Systeem > Bluetooth, zet het weer in de koppelstand en voeg het toe. Een koptelefoon die met een telefoon in de buurt gekoppeld is, verbindt vaak eerst daarmee.

## De klok klopt niet naast Windows

Windows en Linux bewaren de tijd op een andere manier. Typ `sudo timedatectl set-local-rtc 1` in Konsole om Windows te volgen.

## Vraag om hulp

Vertel wat je deed, wat je verwachtte en wat er gebeurde, met de precieze melding. Dit toont je systeem zonder persoonlijke gegevens: `fastfetch`. Dit toont recente fouten: `journalctl -b -p err`. Lees door wat je plaatst, want er kunnen namen van bestanden en netwerken in staan.
