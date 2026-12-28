# Używanie programów Windows

Kliknij dwukrotnie plik `.exe` lub `.msi`, tak jak w Windows. Za pierwszym razem trwa to około minuty, bo przygotowywana jest obsługa Windows. DsnakesOS używa do tego **Wine**. To nie jest Windows, ale rozumie większość programów Windows.

## Czego się spodziewać?

| Rodzaj programu | Szansa, że zadziała |
|---|---|
| Małe narzędzia i starsze programy | Bardzo duża |
| Gry na Steamie | Duża, używaj Steama zamiast Wine |
| Duże programy, na przykład Photoshop | Różnie, zależy od wersji |
| Najnowszy Microsoft Office | Mała. Użyj Office w przeglądarce albo LibreOffice |
| Programy z własnym sterownikiem, na przykład VPN i RGB | Zwykle nie działają |
| Gry z ostrym anti-cheatem | Zwykle nie działają |
| Antywirusy i programy czyszczące | Nie, i nie są potrzebne |

## Program się nie uruchamia

- Sprawdź go w bazie Wine: Ustawienia > Programy Windows > Czy mój program zadziała?
- Komunikat mówi o .NET, Visual C++ lub DirectX? Dodaj to w Ustawienia > Programy Windows > Dodatkowe składniki.
- Spróbuj innej wersji Windows w Ustawienia > Programy Windows > Wersja Windows i grafika.
- Zobacz, co mówi program: kliknij folder prawym przyciskiem, otwórz tam terminal i wpisz `wine NAZWA.exe`.
- Tekst lub okna są za małe? Zwiększ dpi w karcie Grafika tego samego okna ustawień.

## Gdy nic nie pomaga

**WinBoat** uruchamia prawdziwy Windows w oknie. Znajdziesz go w Ustawienia > Programy Windows > Prawdziwy Windows w oknie. Potrzebuje około 32 GB miejsca, dość szybkiego komputera i Twojej licencji Windows. Gry z anti-cheatem tam też nie działają.

## Warto wiedzieć

- Programy Windows są w ukrytym folderze w Twoim folderze domowym. Otwiera go Ustawienia > Programy Windows > Twój dysk C:.
- Programy Windows mają dostęp do Twoich plików. Wirus dla Windows może je uszkodzić, więc otwieraj tylko programy, którym ufasz.
- Wszystko się zepsuło? Ustawienia > Programy Windows > Zacznij od nowa przywraca stan początkowy.
