# Veiligheid en back-ups

## Heb ik een virusscanner nodig?

Niet bij normaal gebruik. Installeer uit de App store, houd het systeem bijgewerkt en let op wat je ergens anders downloadt. Geen enkel systeem houdt je tegen als je je wachtwoord op een nepwebsite typt.

## De vijf belangrijkste gewoontes

- **Installeer updates** elke week of twee: typ **Bijwerken** in Start. Eén knop werkt het systeem, DsnakesOS, DSnakes Browse en je apps uit de store bij. Jij kiest wanneer je opnieuw opstart.
- **Gebruik een wachtwoordbeheerder** en voor elke site een ander wachtwoord. Bitwarden en KeePassXC staan in DSnakes Hello > Apps installeren.
- **Zet inloggen in twee stappen aan** voor je mail en je DSnakes-account.
- **Maak back-ups.** Zie hieronder.
- **Plak nooit een opdracht die je niet begrijpt**, vooral niet met `sudo`. Een website die je vraagt een terminal te openen om te "bewijzen dat je een mens bent" is altijd oplichting.

## Er verschijnt een wachtwoordvenster

Dat hoort alleen te gebeuren nadat je iets deed: een app installeren of een systeeminstelling veranderen. Komt het uit het niets, kies dan Annuleren.

## Back-ups en momentopnamen zijn niet hetzelfde

| | Momentopname | Back-up |
|---|---|---|
| Helpt als | een update het systeem stukmaakt | je schijf kapotgaat of de pc gestolen wordt |
| Waar | op dezelfde schijf | op een andere schijf of online |
| Je eigen bestanden | zitten er niet in | zitten erin |

Je wilt ze allebei. Momentopnamen vind je in Instellingen > Geavanceerd, als je bij het installeren btrfs koos. Open voor back-ups **DSnakes Backup** in Start, sluit een usb-schijf aan en kies **Nu back-up maken**. Oudere versies van veranderde bestanden blijven op de schijf staan en er wordt nooit iets verwijderd. **Bestanden terugzetten** brengt terug wat op je pc ontbreekt en overschrijft nooit wat je hebt. De schijf is niet met een wachtwoord beveiligd, dus bewaar hem op een veilige plek.

## Kinderen op deze pc

Geef je kind een eigen account van het type **Standaard** en open daarna **DSnakes Family** in Start. Je kiest hoelang en tussen welke tijden je kind de pc mag gebruiken, en welke soorten apps dicht blijven. Je kind krijgt een bericht voordat de tijd om is, en dan gaat het scherm op slot. **Half uur extra** geeft vandaag meer tijd.

**Websites voor volwassenen blokkeren** geldt voor iedereen op de pc. Geen filter houdt alles tegen, en wie de pc vanaf een usb-stick start, komt om dit alles heen.

## Laptop kwijt of gestolen?

Een inlogwachtwoord houdt niemand tegen die de schijf eruit haalt. Alleen **versleuteling** doet dat, en die kies je tijdens het installeren van DsnakesOS. Raak dat wachtwoord niet kwijt: niemand kan het terughalen, wij ook niet.

## Wat DsnakesOS verstuurt

- DsnakesOS zelf verstuurt geen statistieken of rapporten.
- Het menu Start en DSnakes Today halen het spel van de dag en nieuwskoppen op bij DSnakes. Zoals bij elke website ziet de server je internetadres.
- Kies je een plaats voor het weer, dan vraagt de widget open-meteo.com naar het weer daar. Die krijgt de plek, afgerond op ongeveer een kilometer. Zonder plaats wordt er niets verstuurd.
- Wat je met DSnakes Search zoekt, gaat naar DSnakes Search. Wat je alleen in het menu Start typt, blijft op je pc.
- Log je in op een DSnakes-account, dan haalt de pc om de paar minuten je meldingen op.
