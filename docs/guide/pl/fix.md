# Rozwiąż problem

Zacznij od **DSnakes Naprawa**: wpisz `fix` w Start. Sprawdza, dlaczego nie działa internet, dźwięk, Bluetooth, drukarka lub pasek zadań, i ma przycisk do naprawy.

Do reszty służy **DSnakes Hello > Przegląd komputera**. Znajduje najczęstsze przyczyny. Spróbuj też uruchomić komputer ponownie: to naprawdę dużo daje.

## Brak dźwięku

- Kliknij głośnik obok zegara i wybierz właściwe wyjście. Monitor podłączony przez HDMI często przejmuje dźwięk.
- Ustawienia > System > Dźwięk: sprawdź, czy głośność nie jest zerowa, a profil nie jest wyłączony.
- Nadal nic? Wpisz `systemctl --user restart pipewire wireplumber` w Konsole. To uruchamia ponownie tylko dźwięk.

## Brak Wi-Fi lub internetu

- Kliknij ikonę sieci obok zegara. Czy Wi-Fi jest włączone, a tryb samolotowy wyłączony?
- Nie widać żadnych sieci? Niektóre laptopy mają klawisz lub przełącznik Wi-Fi.
- Jest połączenie, ale strony się nie otwierają? Wyłącz Ustawienia > Zaawansowane > Szyfrowany DNS i spróbuj ponownie.
- Nie znaleziono urządzenia Wi-Fi: podłącz kabel albo udostępnij internet z telefonu przez USB i zainstaluj aktualizacje. Potem uruchom komputer ponownie.

## Po aktualizacji ekran jest czarny

- Najpierw poczekaj dwie minuty.
- Uruchom ponownie i w menu startowym komputera wybierz starsze lub inne jądro, jeśli jest na liście.
- Są w tym menu migawki? Wybierz najnowszą sprzed aktualizacji. Twoje pliki się nie zmienią.
- Z kartą NVIDIA: naciśnij **Ctrl+Alt+F3**, zaloguj się i wpisz `sudo chwd -a`. To ponownie zainstaluje właściwy sterownik.

## Aktualizacje się nie udają

Okno Aktualizuj mówi, co poszło nie tak, i ma na to przycisk. Dopóki pisze, że nic nie zostało zmienione, możesz bezpiecznie uruchomić komputer ponownie. **Aktualizacja zatrzymała się w połowie?** Nie wyłączaj komputera i wybierz **Spróbuj ponownie**: to ją dokończy.

W terminalu komunikaty są po angielsku:

| Komunikat | Co zrobić |
|---|---|
| unable to lock database | Ustawienia > Zaawansowane > Odblokuj aktualizacje |
| invalid or corrupted package (PGP signature) | Ustawienia > Zaawansowane > Napraw klucze pakietów |
| failed retrieving file, lub bardzo wolno | Ustawienia > Zaawansowane > Znajdź najszybsze serwery pobierania |
| not enough free disk space | Ustawienia > Zaawansowane > Porządki |
| exists in filesystem | Zapytaj kogoś, zanim coś wymusisz: możesz nadpisać coś potrzebnego |

## Aplikacja się zawiesiła

Naciśnij **Meta+Ctrl+Esc** i kliknij jej okno. Albo kliknij Start prawym przyciskiem > Menedżer zadań i zakończ ją tam.

## Zawiesił się cały komputer

- Naciśnij **Ctrl+Alt+F3**. Jeśli widzisz tekst logowania, zaloguj się i wpisz `systemctl reboot`.
- Nic się nie dzieje? Przytrzymaj przycisk zasilania przez dziesięć sekund. Niezapisana praca przepadnie.

## Pasek zadań lub pulpit zniknął albo jest pomieszany

- Ustawienia > Personalizacja > **Powrót do wyglądu DSnakes** przywraca wygląd.
- Nie ma w ogóle paska zadań? Naciśnij **Alt+Space**, wpisz `konsole`, a tam `systemctl --user restart plasma-plasmashell`.

## Bluetooth się nie łączy

Usuń urządzenie w Ustawienia > System > Bluetooth, włącz w nim ponownie tryb parowania i dodaj je. Słuchawki sparowane z telefonem w pobliżu często łączą się najpierw z nim.

## Zły czas obok Windows

Windows i Linux inaczej zapisują czas. Wpisz `sudo timedatectl set-local-rtc 1` w Konsole, aby dopasować się do Windows.

## Poproś o pomoc

Napisz, co było robione, czego się spodziewasz i co się stało, z dokładnym komunikatem. To pokazuje Twój system bez danych osobowych: `fastfetch`. To pokazuje ostatnie błędy: `journalctl -b -p err`. Przeczytaj, co publikujesz, bo mogą tam być nazwy plików i sieci.
