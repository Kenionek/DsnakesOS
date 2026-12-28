# DsnakesOS installeren

> **DsnakesOS wordt nog getest.** Probeer het eerst in een virtuele machine of op een reserve-pc, en maak een back-up voordat je het installeert op een pc met bestanden die je nodig hebt.

## Wat je nodig hebt

- Een pc met een 64-bits processor van Intel of AMD, 4 GB geheugen (8 is beter) en 40 GB vrije ruimte
- Een usb-stick van 8 GB of meer. Alles wat erop staat wordt gewist
- Internet tijdens het installeren

## Zet het op een usb-stick

- In Windows: gebruik **Rufus** of **balenaEtcher**. Kies het ISO-bestand en daarna de usb-stick.
- In Linux: gebruik **Impression** of **balenaEtcher**.

## Start vanaf de stick

- Zet de pc uit en weer aan terwijl je steeds op de toets voor het opstartmenu drukt. Dat is vaak F12, F11, F9 of Esc.
- Kies de usb-stick en daarna DsnakesOS.
- Start het niet? Zet **Secure Boot** uit in de BIOS-instellingen.

Je kunt nu rondkijken. Er verandert nog niets op de pc.

## Installeren

- Open op het usb-bureaublad DSnakes Hello en kies **Werkt het op deze pc?** Dat kijkt naar wifi, geluid, beeld en de schijf, en waarschuwt je voor een Windows-schijf.
- Open **Install DsnakesOS** op het bureaublad.
- Kies je taal, tijdzone en toetsenbord.
- Kies waar je installeert. **Wis schijf** verwijdert alles op die schijf, ook Windows en je bestanden. **Installeer ernaast** houdt Windows en verdeelt de schijf.
- Laat **btrfs** staan als bestandssysteem als je momentopnamen wilt.
- Zet versleuteling aan op een laptop.
- Op de pagina met pakketten kun je **Office** aanvinken, of een pakket onder **Apps for what you do**. Je kunt ze ook later toevoegen in DSnakes Hello, waar nog meer apps staan.
- Lees de samenvatting. Nadat je Installeren hebt gekozen, is er geen weg terug.

Het duurt 10 tot 30 minuten, afhankelijk van je internet. Start opnieuw op en haal de stick eruit.

## Naast Windows

- Eerst in Windows: maak een back-up, zet Snel opstarten uit en bewaar je BitLocker-herstelsleutel als je BitLocker gebruikt.
- Na het installeren kies je bij elke start tussen Windows en DsnakesOS.
