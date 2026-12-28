# Polecenia

Na co dzień terminal nie jest potrzebny: w **Ustawieniach** i **App store** wszystko zrobisz kliknięciami. Ale jest szybki, gdy znasz kilka poleceń.

Otwórz go przez **Start > Konsole**. Wpisz polecenie i naciśnij **Enter**. Wielkość liter ma znaczenie: `Documents` i `documents` to dwa różne foldery. Wklejasz przez **Ctrl+Shift+V**, kopiujesz przez **Ctrl+Shift+C**, a działające polecenie zatrzymujesz przez **Ctrl+C**.

Słowa WIELKIMI LITERAMI to przykłady: wpisz tam nazwę swojego pliku lub aplikacji. Przykłady są po angielsku, na przykład FILE to plik, a FOLDER to folder.

> **O `sudo`:** wykonuje jedno polecenie jako administrator i pyta o hasło (podczas pisania nic nie widać). Używaj go tylko z poleceniami, które rozumiesz lub którym ufasz.

## Przechodzisz z Windows

| W Windows | Tutaj | Co robi |
|---|---|---|
| `dir` | `ls` | Pokazuje, co jest w folderze |
| `cls` | `clear` | Czyści ekran |
| `copy` | `cp` | Kopiuje |
| `move`, `ren` | `mv` | Przenosi lub zmienia nazwę |
| `del` | `rm` | Usuwa, bez kosza |
| `type` | `cat` | Pokazuje plik tekstowy |
| `ipconfig` | `ip address` | Pokazuje adresy sieciowe |
| `tasklist` | `ps aux` | Pokazuje działające programy |
| `taskkill /IM APP.exe` | `pkill APP` | Zamyka program |
| `sfc /scannow` | Ustawienia > Zaawansowane > Sprawdź pliki systemowe | Sprawdza pliki systemowe |
| `winget install APP` | `sudo pacman -S APP` | Instaluje aplikację |

## Poruszanie się

| Polecenie | Co dokładnie robi |
|---|---|
| `pwd` | Pokazuje, w którym folderze jesteś |
| `ls` | Pokazuje pliki i foldery w tym miejscu |
| `ls -la` | To samo z ukrytymi plikami, rozmiarem, datą i właścicielem, po jednym w wierszu |
| `cd Downloads` | Przechodzi do folderu Downloads |
| `cd ..` | Przechodzi o jeden folder wyżej |
| `cd` | Wraca do Twojego folderu domowego |
| `xdg-open .` | Otwiera ten folder w menedżerze plików |

## Pliki i foldery

| Polecenie | Co dokładnie robi |
|---|---|
| `mkdir NEWFOLDER` | Tworzy folder |
| `cp FILE COPY` | Kopiuje plik. Jeśli COPY już istnieje, zostanie nadpisany bez pytania |
| `cp -r FOLDER COPY` | Kopiuje folder z całą zawartością |
| `mv OLD NEW` | Zmienia nazwę OLD na NEW albo przenosi, gdy NEW jest folderem |
| `rm FILE` | Usuwa plik od razu. **Nie trafia do kosza i nie da się tego cofnąć** |
| `rm -r FOLDER` | Usuwa folder z całą zawartością, tak samo nieodwracalnie |
| `kioclient move FILE trash:/` | Przenosi plik do kosza, więc można go odzyskać |
| `cat FILE` | Wyświetla plik tekstowy na ekranie |
| `less FILE` | Pokazuje długi plik tekstowy strona po stronie. Spacja to następna strona, `q` to wyjście |
| `nano FILE` | Edytuje plik tekstowy. Ctrl+O zapisuje, Ctrl+X zamyka |
| `find . -name "*.pdf"` | Znajduje wszystkie pliki PDF w tym folderze i jego podfolderach |
| `grep -r "WORD" .` | Znajduje każdy wiersz ze słowem WORD w plikach tutaj i w podfolderach |
| `du -sh *` | Pokazuje, ile miejsca zajmuje każdy plik i folder |
| `tar -xf FILE.tar.gz` | Rozpakowuje tutaj archiwum |
| `unzip FILE.zip` | Rozpakowuje tutaj plik zip |

## Aplikacje i aktualizacje

| Polecenie | Co dokładnie robi |
|---|---|
| `sudo pacman -Syu` | Aktualizuje wszystko: pobiera najnowszą listę pakietów, pokazuje, co się zmieni, i instaluje po Twojej zgodzie |
| `sudo pacman -S APP` | Instaluje APP i to, czego potrzebuje |
| `sudo pacman -Rns APP` | Usuwa APP, jej ustawienia systemowe i części, których nic innego nie używa |
| `pacman -Ss WORD` | Szuka aplikacji do zainstalowania |
| `pacman -Qs WORD` | Szuka wśród zainstalowanych aplikacji |
| `pacman -Qi APP` | Pokazuje wersję, rozmiar i opis zainstalowanej aplikacji |
| `flatpak install flathub APP` | Instaluje aplikację z Flathub, oddzieloną od systemu |
| `flatpak update` | Aktualizuje aplikacje z Flathub |
| `paru -S APP` | Instaluje z AUR, zbioru tworzonego przez użytkowników. Nikt tego za Ciebie nie sprawdza: instaluj tylko to, czemu ufasz |

Nigdy nie używaj `pacman -Sy APP`. Instaluje coś nowego w starym systemie, co może go popsuć. Użyj `sudo pacman -Syu APP`.

## Programy Windows

| Polecenie | Co dokładnie robi |
|---|---|
| `wine PROGRAM.exe` | Uruchamia program Windows i pokazuje komunikaty, przydatne, gdy nie chce się włączyć |
| `wine msiexec /i SETUP.msi` | Instaluje plik .msi |
| `winecfg` | Otwiera ustawienia Windows dla tych programów |
| `wine uninstaller` | Otwiera listę zainstalowanych programów Windows, aby któryś usunąć |
| `winetricks` | Dodaje składniki, na przykład .NET lub czcionki |
| `wineserver -k` | Zamyka naraz wszystkie programy Windows |

## Co robi mój komputer?

| Polecenie | Co dokładnie robi |
|---|---|
| `fastfetch` | Pokazuje system w skrócie |
| `free -h` | Pokazuje zajętą i wolną pamięć. "available" to tyle, ile aplikacje mogą jeszcze użyć |
| `df -h` | Pokazuje, jak pełny jest każdy dysk |
| `lsblk` | Pokazuje dyski i partycje |
| `top` | Lista programów według użycia procesora, na bieżąco. `q` ją zamyka |
| `ps aux \| grep APP` | Pokazuje, czy APP działa, razem z numerem (PID) |
| `kill PID` | Prosi program o tym numerze o zamknięcie |
| `kill -9 PID` | Zatrzymuje go od razu. Niezapisana praca przepada |
| `uname -r` | Pokazuje wersję jądra |
| `sensors` | Pokazuje temperatury i prędkości wentylatorów |

## Sieć

| Polecenie | Co dokładnie robi |
|---|---|
| `ip address` | Pokazuje karty sieciowe i adresy |
| `ping -c 4 dsnakes.com` | Wysyła 4 małe wiadomości i pokazuje, jak długo trwają odpowiedzi |
| `nmcli device wifi list` | Pokazuje sieci Wi-Fi w pobliżu |
| `curl -O LINK` | Pobiera plik z linku do tego folderu |
| `ssh NAME@COMPUTER` | Otwiera terminal na innym komputerze |

## Usługi i problemy

| Polecenie | Co dokładnie robi |
|---|---|
| `systemctl status NAME` | Pokazuje, czy usługa w tle działa, i jej ostatnie komunikaty |
| `sudo systemctl restart NAME` | Zatrzymuje usługę i uruchamia ją ponownie |
| `sudo systemctl enable --now NAME` | Uruchamia ją teraz i przy każdym starcie komputera |
| `sudo systemctl disable --now NAME` | Zatrzymuje ją teraz i nie uruchamia już sama |
| `systemctl --failed` | Pokazuje, co się nie uruchomiło |
| `journalctl -b -p warning` | Pokazuje ostrzeżenia i błędy od startu komputera. `q` zamyka |
| `systemctl reboot` | Uruchamia komputer ponownie |
| `systemctl poweroff` | Wyłącza komputer |

## Uprawnienia

| Polecenie | Co dokładnie robi |
|---|---|
| `chmod +x FILE` | Pozwala uruchamiać plik jako program |
| `sudo chown $USER FILE` | Ustawia Cię jako właściciela pliku |
| `passwd` | Zmienia Twoje hasło |

## Pomoc

| Polecenie | Co dokładnie robi |
|---|---|
| `man COMMAND` | Otwiera pełną instrukcję polecenia. `q` ją zamyka |
| `COMMAND --help` | Krótka lista opcji |
| `history` | Pokazuje wcześniej wpisane polecenia |

**Strzałka w górę** przywraca ostatnie polecenie, a **Tab** kończy zaczętą nazwę.

## Nigdy tego nie uruchamiaj

Jeśli strona lub "pomocny" nieznajomy każe Ci wpisać coś z tej listy, nie rób tego:

- `sudo rm -rf /` lub `rm -rf ~` usuwa cały system albo wszystkie Twoje pliki
- `curl LINK | sudo bash` uruchamia bez sprawdzenia cudzy skrypt jako administrator
- `dd ... of=/dev/sda` nadpisuje cały dysk
- `chmod -R 777 /` usuwa wszystkie zabezpieczenia systemu
