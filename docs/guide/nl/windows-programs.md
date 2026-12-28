# Windows-programma's gebruiken

Dubbelklik op een `.exe`- of `.msi`-bestand, net als in Windows. De eerste keer duurt het ongeveer een minuut, omdat de Windows-ondersteuning wordt klaargezet. DsnakesOS gebruikt daarvoor **Wine**. Dat is geen Windows, maar het begrijpt de meeste Windows-programma's.

## Wat kun je verwachten?

| Soort programma | Kans dat het werkt |
|---|---|
| Kleine hulpprogramma's en oudere programma's | Heel goed |
| Spellen op Steam | Goed, gebruik Steam in plaats van Wine |
| Grote programma's, zoals Photoshop | Wisselend, hangt af van de versie |
| Nieuwste Microsoft Office | Slecht. Gebruik Office op het web, of LibreOffice |
| Programma's met een eigen stuurprogramma, zoals VPN en RGB | Meestal niet |
| Spellen met strenge anti-cheat | Meestal niet |
| Virusscanners en opschoonprogramma's | Nee, en je hebt ze niet nodig |

## Het start niet

- Zoek het programma op in de Wine-database: Instellingen > Windows-apps > Werkt mijn programma?
- Gaat de melding over .NET, Visual C++ of DirectX? Voeg het toe via Instellingen > Windows-apps > Extra onderdelen.
- Probeer een andere Windows-versie in Instellingen > Windows-apps > Windows-versie en beeld.
- Kijk wat het programma zegt: rechtsklik in de map, open daar een terminal en typ `wine NAAM.exe`.
- Zijn tekst of vensters te klein? Verhoog de dpi op het tabblad Grafisch van hetzelfde instelvenster.

## Als niets helpt

**WinBoat** draait een echte Windows in een venster. Je vindt het in Instellingen > Windows-apps > Een echte Windows in een venster. Het heeft ongeveer 32 GB ruimte nodig, een redelijk snelle pc en je eigen Windows-licentie. Spellen met anti-cheat werken ook daar niet.

## Goed om te weten

- Je Windows-programma's staan in een verborgen map in je persoonlijke map. Instellingen > Windows-apps > Je C:-schijf opent die.
- Windows-programma's kunnen bij je eigen bestanden. Een Windows-virus kan die beschadigen, dus open alleen programma's die je vertrouwt.
- Alles kapot? Instellingen > Windows-apps > Opnieuw beginnen maakt het weer als nieuw.
