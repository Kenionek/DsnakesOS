# Bezpieczeństwo i kopie zapasowe

## Czy potrzebuję antywirusa?

Nie przy zwykłym używaniu. Instaluj z App store, aktualizuj system i uważaj, co pobierasz z innych miejsc. Żaden system nie ochroni Cię przed wpisaniem hasła na fałszywej stronie.

## Pięć najważniejszych nawyków

- **Instaluj aktualizacje** co tydzień lub dwa: wpisz **Aktualizuj** w Start. Jeden przycisk aktualizuje system, DsnakesOS, DSnakes Browse i aplikacje ze sklepu. Ty wybierasz, kiedy uruchomić komputer ponownie.
- **Używaj menedżera haseł** i innego hasła do każdej strony. Bitwarden i KeePassXC są w DSnakes Hello > Pobierz aplikacje.
- **Włącz logowanie dwuetapowe** do poczty i konta DSnakes.
- **Rób kopie zapasowe.** Zobacz niżej.
- **Nigdy nie wklejaj polecenia, którego nie rozumiesz**, zwłaszcza z `sudo`. Strona, która każe otworzyć terminal, aby "udowodnić, że jesteś człowiekiem", to zawsze oszustwo.

## Pojawia się okno z hasłem

Powinno pojawiać się tylko wtedy, gdy coś robisz: instalujesz aplikację albo zmieniasz ustawienie systemu. Jeśli wyskoczy bez powodu, wybierz Anuluj.

## Kopia i migawka to nie to samo

| | Migawka | Kopia zapasowa |
|---|---|---|
| Pomaga, gdy | aktualizacja zepsuje system | dysk się zepsuje albo ktoś ukradnie komputer |
| Gdzie | na tym samym dysku | na innym dysku lub w internecie |
| Twoje pliki | nie są w niej zapisane | są w niej zapisane |

Warto mieć obie. Migawki są w Ustawienia > Zaawansowane, jeśli podczas instalacji wybrano btrfs. Aby zrobić kopię, otwórz **DSnakes Backup** w Start, podłącz dysk USB i wybierz **Zrób kopię teraz**. Starsze wersje zmienionych plików zostają na dysku i nic nigdy nie jest usuwane. **Przywróć pliki** oddaje to, czego brakuje na komputerze, i nigdy nie nadpisuje tego, co masz. Dysk nie jest zabezpieczony hasłem, więc trzymaj go w bezpiecznym miejscu.

## Dzieci przy tym komputerze

Daj dziecku własne konto typu **Standardowe**, a potem otwórz **DSnakes Family** w Start. Wybierasz, jak długo i w jakich godzinach dziecko może używać komputera oraz które rodzaje aplikacji są zamknięte. Przed końcem czasu dziecko dostaje wiadomość, a potem ekran się blokuje. **Dodatkowe pół godziny** daje dziś więcej czasu.

**Blokuj strony dla dorosłych** działa dla wszystkich na tym komputerze. Żaden filtr nie zatrzyma wszystkiego, a kto uruchomi komputer z pendrive'a, ominie to wszystko.

## Laptop zgubiony lub skradziony?

Hasło logowania nie zatrzyma kogoś, kto wyjmie dysk. Robi to tylko **szyfrowanie**, które wybierasz podczas instalacji DsnakesOS. Nie zgub tego hasła: nikt go nie odzyska, my też nie.

## Co wysyła DsnakesOS

- Sam DsnakesOS nie wysyła statystyk ani raportów.
- Menu Start i DSnakes Today pobierają z DSnakes grę dnia i nagłówki wiadomości. Jak na każdej stronie, serwer widzi Twój adres internetowy.
- Jeśli wybierzesz miejscowość do pogody, widżet pyta open-meteo.com o pogodę w tym miejscu. Dostaje położenie zaokrąglone do około kilometra. Bez miejscowości nic nie jest wysyłane.
- To, czego szukasz w DSnakes Search, trafia do DSnakes Search. To, co wpisujesz tylko w menu Start, zostaje na Twoim komputerze.
- Po zalogowaniu na konto DSnakes komputer co kilka minut pobiera Twoje powiadomienia.
