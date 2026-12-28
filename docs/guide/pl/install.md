# Instalacja DsnakesOS

> **DsnakesOS jest wciąż testowany.** Najpierw wypróbuj go w maszynie wirtualnej lub na zapasowym komputerze i zrób kopię zapasową, zanim zainstalujesz go na komputerze z ważnymi plikami.

## Czego potrzebujesz

- Komputera z 64-bitowym procesorem Intel lub AMD, 4 GB pamięci (lepiej 8) i 40 GB wolnego miejsca
- Pendrive'a 8 GB lub większego. Wszystko na nim zostanie usunięte
- Internetu podczas instalacji

## Nagraj na pendrive

- W Windows: użyj **Rufus** lub **balenaEtcher**. Wybierz plik ISO, a potem pendrive.
- W Linuksie: użyj **Impression** lub **balenaEtcher**.

## Uruchom z pendrive'a

- Wyłącz komputer i włącz go, naciskając ciągle klawisz menu rozruchu. Często to F12, F11, F9 lub Esc.
- Wybierz pendrive, a potem DsnakesOS.
- Nie uruchamia się? Wyłącz **Secure Boot** w ustawieniach BIOS.

Teraz możesz się rozejrzeć. Na komputerze nic się jeszcze nie zmienia.

## Instalacja

- Na pulpicie z pendrive'a otwórz DSnakes Hello i wybierz **Czy zadziała na tym komputerze?** Sprawdza Wi-Fi, dźwięk, grafikę i dysk oraz ostrzega przed dyskiem Windows.
- Otwórz **Install DsnakesOS** na pulpicie.
- Wybierz język, strefę czasową i klawiaturę.
- Wybierz miejsce instalacji. **Wymaż dysk** usuwa z niego wszystko, także Windows i pliki. **Zainstaluj obok** zostawia Windows i dzieli dysk.
- Zostaw **btrfs** jako system plików, jeśli chcesz mieć migawki.
- Na laptopie zaznacz szyfrowanie.
- Na stronie z pakietami możesz zaznaczyć **Office** albo pakiet pod **Apps for what you do**. Możesz też dodać je później w DSnakes Hello, gdzie jest więcej aplikacji.
- Przeczytaj podsumowanie. Po wybraniu Zainstaluj nie ma już odwrotu.

Trwa to od 10 do 30 minut, zależnie od internetu. Uruchom ponownie i wyjmij pendrive.

## Obok Windows

- Najpierw w Windows: zrób kopię zapasową, wyłącz Szybkie uruchamianie i zapisz klucz odzyskiwania BitLocker, jeśli go używasz.
- Po instalacji przy każdym starcie wybierasz między Windows a DsnakesOS.
