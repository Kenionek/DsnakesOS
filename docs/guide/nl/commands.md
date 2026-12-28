# Opdrachten

Voor dagelijks gebruik heb je de terminal nooit nodig: met **Instellingen** en de **App store** klik je alles bij elkaar. Maar hij is snel als je een paar opdrachten kent.

Open hem met **Start > Konsole**. Typ een opdracht en druk op **Enter**. Hoofdletters tellen mee: `Documents` en `documents` zijn twee verschillende mappen. Plakken doe je met **Ctrl+Shift+V**, kopiëren met **Ctrl+Shift+C**, en iets stoppen dat draait met **Ctrl+C**.

Woorden in HOOFDLETTERS zijn voorbeelden: zet daar je eigen bestand of app neer. De voorbeelden zijn in het Engels, zoals FILE voor een bestand en FOLDER voor een map.

> **Over `sudo`:** dit voert één opdracht uit als beheerder en vraagt om je wachtwoord (je ziet niets terwijl je typt). Gebruik het alleen bij opdrachten die je begrijpt of vertrouwt.

## Je komt van Windows

| In Windows | Hier | Wat het doet |
|---|---|---|
| `dir` | `ls` | Laat zien wat er in de map staat |
| `cls` | `clear` | Maakt het scherm leeg |
| `copy` | `cp` | Kopieert |
| `move`, `ren` | `mv` | Verplaatst of hernoemt |
| `del` | `rm` | Verwijdert, zonder prullenbak |
| `type` | `cat` | Toont een tekstbestand |
| `ipconfig` | `ip address` | Toont je netwerkadressen |
| `tasklist` | `ps aux` | Toont welke programma's draaien |
| `taskkill /IM APP.exe` | `pkill APP` | Sluit een programma |
| `sfc /scannow` | Instellingen > Geavanceerd > Systeembestanden controleren | Controleert systeembestanden |
| `winget install APP` | `sudo pacman -S APP` | Installeert een app |

## De weg vinden

| Opdracht | Wat het precies doet |
|---|---|
| `pwd` | Toont in welke map je bent |
| `ls` | Toont de bestanden en mappen hier |
| `ls -la` | Hetzelfde met verborgen bestanden, grootte, datum en eigenaar, één per regel |
| `cd Downloads` | Gaat naar de map Downloads |
| `cd ..` | Gaat één map omhoog |
| `cd` | Gaat terug naar je eigen map |
| `xdg-open .` | Opent deze map in het bestandsbeheer |

## Bestanden en mappen

| Opdracht | Wat het precies doet |
|---|---|
| `mkdir NEWFOLDER` | Maakt een map |
| `cp FILE COPY` | Kopieert een bestand. Bestaat COPY al, dan wordt het zonder vragen overschreven |
| `cp -r FOLDER COPY` | Kopieert een map met alles erin |
| `mv OLD NEW` | Hernoemt OLD naar NEW, of verplaatst het als NEW een map is |
| `rm FILE` | Verwijdert een bestand meteen. **Het gaat niet naar de prullenbak en je kunt het niet terughalen** |
| `rm -r FOLDER` | Verwijdert een map met alles erin, net zo definitief |
| `kioclient move FILE trash:/` | Gooit een bestand in de prullenbak, zodat je het terug kunt halen |
| `cat FILE` | Zet een tekstbestand op het scherm |
| `less FILE` | Toont een lang tekstbestand per pagina. Spatie is de volgende pagina, `q` is stoppen |
| `nano FILE` | Bewerkt een tekstbestand. Ctrl+O slaat op, Ctrl+X sluit |
| `find . -name "*.pdf"` | Vindt alle PDF-bestanden in deze map en de mappen eronder |
| `grep -r "WORD" .` | Vindt elke regel met WORD in de bestanden hier en eronder |
| `du -sh *` | Toont hoe groot elk bestand en elke map hier is |
| `tar -xf FILE.tar.gz` | Pakt hier een archief uit |
| `unzip FILE.zip` | Pakt hier een zipbestand uit |

## Apps en updates

| Opdracht | Wat het precies doet |
|---|---|
| `sudo pacman -Syu` | Werkt alles bij: haalt de nieuwste lijst met pakketten op, laat zien wat er verandert en installeert het als je akkoord gaat |
| `sudo pacman -S APP` | Installeert APP en wat die nodig heeft |
| `sudo pacman -Rns APP` | Verwijdert APP, de systeeminstellingen ervan en onderdelen die niets anders gebruikt |
| `pacman -Ss WORD` | Zoekt apps die je kunt installeren |
| `pacman -Qs WORD` | Zoekt in de apps die je al hebt |
| `pacman -Qi APP` | Toont versie, grootte en beschrijving van een geïnstalleerde app |
| `flatpak install flathub APP` | Installeert een app van Flathub, los van het systeem |
| `flatpak update` | Werkt de apps van Flathub bij |
| `paru -S APP` | Installeert uit de AUR, een verzameling van gebruikers. Niemand controleert die voor je: installeer alleen wat je vertrouwt |

Gebruik nooit `pacman -Sy APP`. Dat zet iets nieuws op een oud systeem, en daardoor kan er iets stukgaan. Gebruik `sudo pacman -Syu APP`.

## Windows-programma's

| Opdracht | Wat het precies doet |
|---|---|
| `wine PROGRAM.exe` | Start een Windows-programma en toont de meldingen, handig als het niet wil starten |
| `wine msiexec /i SETUP.msi` | Installeert een .msi-bestand |
| `winecfg` | Opent de Windows-instellingen voor deze programma's |
| `wine uninstaller` | Opent de lijst met geïnstalleerde Windows-programma's, om er een te verwijderen |
| `winetricks` | Voegt extra onderdelen toe, zoals .NET of lettertypen |
| `wineserver -k` | Sluit alle Windows-programma's tegelijk |

## Wat doet mijn pc?

| Opdracht | Wat het precies doet |
|---|---|
| `fastfetch` | Toont je systeem in één oogopslag |
| `free -h` | Toont gebruikt en vrij geheugen. "available" is wat apps nog kunnen gebruiken |
| `df -h` | Toont hoe vol elke schijf is |
| `lsblk` | Toont schijven en partities |
| `top` | Lijst van programma's op processorgebruik, die steeds ververst. `q` sluit hem |
| `ps aux \| grep APP` | Toont of APP draait, met het nummer (PID) |
| `kill PID` | Vraagt het programma met dat nummer om te sluiten |
| `kill -9 PID` | Stopt het meteen. Wat niet is opgeslagen, ben je kwijt |
| `uname -r` | Toont de versie van de kernel |
| `sensors` | Toont temperaturen en snelheden van de ventilatoren |

## Netwerk

| Opdracht | Wat het precies doet |
|---|---|
| `ip address` | Toont je netwerkkaarten en adressen |
| `ping -c 4 dsnakes.com` | Stuurt 4 kleine berichten en toont hoelang de antwoorden duren |
| `nmcli device wifi list` | Toont wifi-netwerken in de buurt |
| `curl -O LINK` | Downloadt het bestand achter een link naar deze map |
| `ssh NAME@COMPUTER` | Opent een terminal op een andere computer |

## Diensten en problemen

| Opdracht | Wat het precies doet |
|---|---|
| `systemctl status NAME` | Toont of een dienst op de achtergrond draait, met de laatste meldingen |
| `sudo systemctl restart NAME` | Stopt de dienst en start hem opnieuw |
| `sudo systemctl enable --now NAME` | Start hem nu, en elke keer als de pc start |
| `sudo systemctl disable --now NAME` | Stopt hem nu, en start hem niet meer vanzelf |
| `systemctl --failed` | Toont wat niet is gestart |
| `journalctl -b -p warning` | Toont waarschuwingen en fouten sinds de pc is gestart. `q` sluit het |
| `systemctl reboot` | Start de pc opnieuw op |
| `systemctl poweroff` | Zet de pc uit |

## Rechten

| Opdracht | Wat het precies doet |
|---|---|
| `chmod +x FILE` | Laat een bestand als programma draaien |
| `sudo chown $USER FILE` | Maakt jou eigenaar van een bestand |
| `passwd` | Verandert je wachtwoord |

## Hulp krijgen

| Opdracht | Wat het precies doet |
|---|---|
| `man COMMAND` | Opent de volledige handleiding van een opdracht. `q` sluit hem |
| `COMMAND --help` | Een korte lijst van de opties |
| `history` | Toont de opdrachten die je eerder typte |

De **pijl omhoog** haalt je vorige opdracht terug, en **Tab** maakt een naam af die je begon te typen.

## Voer deze nooit uit

Zegt een website of een "behulpzame" vreemde dat je een van deze moet typen? Niet doen:

- `sudo rm -rf /` of `rm -rf ~` verwijdert het hele systeem, of al je bestanden
- `curl LINK | sudo bash` voert ongezien het script van een vreemde uit als beheerder
- `dd ... of=/dev/sda` overschrijft een hele schijf
- `chmod -R 777 /` haalt alle bescherming van je systeem weg
