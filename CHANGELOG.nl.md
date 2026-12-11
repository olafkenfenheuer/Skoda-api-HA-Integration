# Changelog

[🇬🇧 English](CHANGELOG.md) | [🇩🇪 Deutsch](CHANGELOG.de.md) | [🇳🇱 Nederlands](CHANGELOG.nl.md)

Alle relevante wijzigingen aan deze integratie staan hier gedocumenteerd. De indeling volgt
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [0.5.16]

### Fixed

- Documentatie en commentaar noemden het API-quotum als 48 verzoeken per uur en VIN; het is in werkelijkheid **50** (bevestigd via de `RateLimit-Limit`-responseheader en [home-assistant/core#191871](https://github.com/home-assistant/core/issues/191871)). Geen codewijziging, want het quotum komt uit de responseheaders van de API, niet uit een vaste waarde.

## [0.5.15]

### Changed

- De poll-intervallen (opties-flow en de number-entiteiten van het poll-interval per voertuig) zijn nu in stappen van 0,5 minuut instelbaar, met een minimum van 0,5 minuut (30 seconden). Gehele waarden worden nog steeds als geheel getal opgeslagen en weergegeven. De API staat 50 verzoeken per uur per VIN toe: 0,5 minuut (120 verzoeken/uur) en 1 minuut (60 verzoeken/uur) overschrijden dit quotum en laten het pollen pauzeren na HTTP 429-antwoorden, dus alleen kortstondig gebruiken.

## [0.5.14]

### Added

- Laadstroom van het voertuig (nieuwe operatie `setChargingCurrent` van API 1.3.0, `PUT charging/current`). Welk aanvraagveld het voertuig accepteert, wordt gelezen uit `vehicleDependentParameters` van de operatie: voertuigen die `chargingCurrent` accepteren krijgen de keuzelijst **Laadstroom** (`MAXIMUM` / `REDUCED`), voertuigen die `maxChargingCurrentAmpere` accepteren krijgen het nummer **Laadstroom** in ampère (6-32 A, het voertuig weigert waarden die het niet accepteert). De entiteit wordt aangemaakt zodra het voertuig zijn veld meldt, wat later kan zijn dan de eerste poll. Zoals de andere bedieningselementen toont hij de verwachte waarde totdat het voertuig hem meldt, en is hij geblokkeerd in de alleen-lezen modus. Een wijziging kost één verzoek van het API-quotum.

## [0.5.13]

### Changed

- Het minimale poll-interval wordt verlaagd van 3 naar 1 minuut (opties-flow en number-entiteiten van het poll-interval per voertuig). De API staat nu 50 verzoeken per uur per VIN toe: een interval van 1 minuut (60 verzoeken/uur) overschrijdt dit quotum en laat het pollen pauzeren na HTTP 429-antwoorden, dus alleen kortstondig gebruiken.
- Documentatie en commentaar noemen nu het nieuwe API-quotum van 50 verzoeken per uur per VIN (voorheen 20).

## [0.5.11]

### Fixed

- Sommige optionele sensoren, binaire sensoren en bedieningselementen - **doeltemperatuur bereikt om** (klimaat en standkachel), **batterijbesparingsdoel**, **spaarzaam laden** en **laadmodus** - werden maar één keer gecontroleerd, bij het instellen of herladen van de integratie. Als het voertuig het onderliggende veld op dat exacte moment niet meldde (bijv. de klimaatregeling stond uit, of het voertuig stopte even met het melden van een laadinstelling), werd de entiteit nooit aangemaakt en bleef permanent niet beschikbaar, ook al meldde het voertuig het later weer. Deze entiteiten worden nu toegevoegd zodra het voertuig het veld begint te melden, zonder dat een herlaad nodig is.

## [0.5.10]

### Added

- Een nieuwe sensor **"Standkachel: looptijd"** toont `durationInSeconds`, de tijd die de standkachel na het starten blijft draaien, zoals gemeld door het voertuig. Bij het starten wordt die duur nu ook direct als verwachte waarde naar deze sensor gestuurd (vanuit de "Standkachel looptijd"-number), op dezelfde manier als de modus al deed, in plaats van te wachten tot het voertuig het meldt.

## [0.5.9]

### Fixed

- De **parkeermelding** stuurt niet langer een kritieke push die "niet storen" omzeilt wanneer het voertuig de slotstatus als `UNKNOWN` meldt terwijl het geparkeerd staat en verder niet is aangeraakt - sommige voertuigen sturen zo'n melding terwijl ze diep in slaap zijn (issue #41). Een vers rapport met alleen onbekende slotvelden start nu dezelfde eenmalige wekactie als een te oud rapport; de melding die daarna wordt verstuurd is een gewone push die zegt dat de slotstatus onbekend is, in plaats van daadwerkelijk onbeveiligd.

## [0.5.8]

### Changed

- Elke release bevat de integratie nu als `skoda_api_connect.zip`, die HACS installeert. HACS kan dan het aantal downloads tonen (het telt pas vanaf deze release). Aan de integratie zelf verandert niets.

## [0.5.7]

### Fixed

- De **standkachel** biedt de modus "alleen ventileren" alleen aan als het voertuig een startmodus meldt (of aan het ventileren is). Een voertuig zonder startmodus kan niet kiezen tussen verwarmen en ventileren: de benzine-Octavia uit issue #32 weigerde `VENTILATION`, en de MyŠkoda-app biedt daar alleen aan en uit. Verwarmen werkt daar sinds 0.5.6.

### Known risk

- Een voertuig dat kan ventileren maar geen startmodus meldt, verliest de modus "alleen ventileren". De API documenteert de startmodus als manier om dat te herkennen, en er is nog geen voertuig gemeld waarop ventileren werkt. Is het jouwe er een, open dan een issue.

## [0.5.6]

### Fixed

- De **standkachel** stuurt de startmodus `HEATING` alleen mee als het voertuig een startmodus meldt; ventileren stuurt nog steeds altijd `VENTILATION`. De benzine-Octavia uit issue #32 meldt er geen en nam de start zonder fout aan, maar verwarmde niet. De API vereist alleen de S-PIN.
- De **S-PIN** wordt gecontroleerd bij het opslaan van de opties: hij moet uit vier cijfers bestaan en spaties eromheen worden verwijderd. Het wachtwoordveld verbergt typfouten, en een verkeerde S-PIN wordt pas later door het voertuig geweigerd, zonder fout in Home Assistant. Een S-PIN die met spaties is opgeslagen, wordt ook zonder spaties verstuurd.

## [0.5.5]

### Fixed

- De standkachel stuurt bij het starten geen verzonnen doeltemperatuur (21 °C) meer mee: die wordt alleen gestuurd als het voertuig er een meldt of je er een instelt. Een benzine-Octavia die er geen meldt, beantwoordde de start met HTTP 500 (issue #32; of dit de oorzaak is, is nog niet bevestigd).
- Het VIN wordt ook ingekort in de antwoordtekst van een fout die naar het log wordt geschreven.

## [0.5.4]

### Changed

- Elke foutmelding van de API wordt nu als waarschuwing gelogd: HTTP-status, probleemtype, de tekst van het antwoord (afgekapt op 500 tekens) en de trace-id; het verzoek zelf (met de S-PIN) wordt nooit gelogd en het VIN wordt ingekort. Bij serverfouten (5xx) toont de foutmelding ook de trace-id, waarmee Škoda het mislukte verzoek kan terugvinden (voorgesteld door de melding in issue #32).

## [0.5.3]

### Fixed

- Het pictogram van de sensor "API-sleutel verloopt" (`mdi:key-clock`) bestaat niet, waardoor er geen pictogram werd getoond; het gebruikt nu `mdi:key-alert`.
- Een onverwachte fout bij het wakker maken van het voertuig voor de parkeerwaarschuwing wordt gelogd in plaats van als onafgehandelde taakfout te blijven liggen; de waarschuwing volgt daarna bij de volgende poll of via de wachttimer.

### Changed

- De pytest-suite draait nu in de CI-workflow (enkele tests die nooit liepen zijn gerepareerd).

## [0.5.2]

### Added

- Sensor "API-sleutel verloopt" (diagnostisch, datum en tijd): de vervaldatum van de API-sleutel, uit de header `x-api-key-expires-at` van de API-antwoorden. Te gebruiken in een automatisering om te waarschuwen voordat de sleutel afloopt (voorgesteld in issue #26).

### Changed

- README: een opmerking dat de programmering van de integratie is gedaan met ondersteuning van Claude (een AI-assistent van Anthropic).

### Gewijzigd

- De API-sleutel wordt in de MyŠkoda-app aangemaakt (Profiel > Smart home > Keys > Create key): de README en de teksten van de dialogen voor instellen, opnieuw aanmelden en opnieuw configureren noemen dat pad naast de link `go.skoda.eu/api-keys`, die alleen op een telefoon met de app werkt (de opmerking over een QR-code is vervallen).

## [0.5.1]

### Toegevoegd

- Alle waarden die de API meldt en die nog ontbraken, elk alleen als het voertuig ze meldt:
  - sensoren: laadtype, volledig geladen om (alleen tijdens het laden), doel van de accuzorg, maximale laadstroom van het voertuig (tekst en ampère), doeltemperatuur bereikt om (airco en standkachel), voertuigtype en het kenteken (standaard uit, geanonimiseerd in de diagnostiek);
  - binaire sensoren: zorgvol laden, stekker ontgrendelen na het laden (de instelling van het voertuig), voor- en achterruitverwarming, ruitverwarming ingeschakeld, airco bij ontgrendelen, airco zonder externe stroom, schuifdak;
  - de afbeelding van het voertuig is de afbeelding van de tracker voor de parkeerpositie.
  Ze zijn niet te wijzigen via de publieke API.

## [0.5.0]

### Toegevoegd

- Laadprofielen: voor voertuigen die `updateChargingProfile` vermelden en profielen melden (de opgeslagen laadlocaties van de MyŠkoda-app) krijgt elk profiel een selectie **laadstroom** (`MAXIMUM`/`REDUCED`), een getal **laaddoel** en een schakelaar **stekker na het laden ontgrendelen**. Het profiel wordt vlak voor het verzenden opnieuw opgehaald, met alleen die ene instelling gewijzigd, omdat het voertuig een profiel als geheel overneemt. Getest op een Enyaq (niet de eenmalige timers).
- Standkachel: voertuigen die `startAuxiliaryHeating` vermelden en de functie melden krijgen een `climate`-entiteit **Standkachel** (uit, verwarmen, alleen ventileren) en een getal **Standkachel: looptijd**. Starten vereist de S-PIN van het MyŠkoda-account, ingevoerd in de opties (het veld verschijnt alleen als een voertuig een standkachel heeft); in de diagnostiek wordt hij geanonimiseerd. Het voertuig wordt sneller gepolld zolang de verwarming draait, en een stop ervan wordt gebruikt om voertuigen zonder laadmodus te wekken. Niet getest.
- Blueprint `blueprints/automation/skoda_api_connect/update_charging_profile.yaml`: wijzigt een laadprofiel als je trigger afgaat, met beveiligingen (genoeg API-verzoeken over, geen wijziging die nog bij het voertuig wacht, API-status, een pauze na elke wijziging).
- Laadprofielen: de **minimale laadgrens** ("minimale laadgrens" van de app) als getal en, voor voertuigen die het melden, een schakelaar om haar te activeren. De sensor voor de laadlocatie toont de voorkeurslaadtijden en timers van het huidige profiel als attributen, en de nieuwe actie `skoda_api_connect.update_charging_profile` wijzigt elke instelling, voorkeurslaadtijd en timer van een profiel (aangeduid met hun `number` in het profiel of met het `id` van de API, dat over alle profielen heen telt) in één verzoek (twee verzoeken van het quotum). Niet getest.
- De sensor voor de laadlocatie toont het id, het laaddoel en de volgende laadtijd van het huidige laadprofiel, en de lijst van alle profielen, als attributen.
- De integratie herlaadt zichzelf als de laadprofielen van een voertuig veranderen (een profiel is toegevoegd, verwijderd of hernoemd), omdat de entiteiten van een profiel en hun namen bij het instellen worden aangemaakt. Een wijziging moet in twee polls achter elkaar voorkomen (een verwijdering in drie). De entiteiten van een verwijderd profiel worden ook verwijderd, zolang het voertuig `updateChargingProfile` nog vermeldt; dit is de optie **Entiteiten van verwijderde laadprofielen verwijderen** (standaard aan, zichtbaar voor voertuigen met laadprofielen). Niet getest.

### Gewijzigd

- README: waar je de API-sleutel in de MyŠkoda-app aanmaakt (Profiel > Smart home > Keys > Create key, met schermafbeeldingen) en een sectie voor het oplossen van problemen.
- De diagnostiek anonimiseert de namen van laadprofielen, die meestal adressen zijn.

### Opgelost

- Een deel van de voertuiggegevens dat de API meldt als `<DEEL>_UNAVAILABLE` (nu niet op te halen) wordt nu aangevuld met zijn laatst bekende gegevens, van de vorige poll of, bij het opstarten, uit de opgeslagen kopie. Eerder werden de entiteiten van dat deel (bijvoorbeeld de airco en de doeltemperatuur) niet aangemaakt als Home Assistant opstartte terwijl de API dat deel wegliet, en bleven ze niet beschikbaar tot de integratie werd herladen. De oude tijdstempel blijft zichtbaar. Niet-ondersteunde of uitgeschakelde delen worden niet aangevuld.

## [0.4.5]

### Toegevoegd

- Een voertuig zonder laadmodus (zoals een verbrandingsmotor) kan nu ook worden gewekt: het wekken stuurt een stopcommando voor de eerste functie van airco, standkachel en actieve ventilatie die het voertuig als operatie vermeldt en die niet draait. Een draaiende functie wordt nooit gestopt, en een voertuig dat zijn operaties niet vermeldt wordt niet geraden. Voertuigen met een laadmodus worden zoals voorheen gewekt. Dit is niet getest: alleen het opnieuw sturen van de laadmodus laat een voertuig aantoonbaar melden. De knop "Voertuig wakker maken" verschijnt nu ook voor deze voertuigen, en het parkeeralarm kan hem gebruiken.

## [0.4.4]

### Toegevoegd

- Het parkeeralarm schrijft in het logboek van de sensor **Geparkeerd, niet beveiligd**: elke wekpoging om een incident te bevestigen (of waarom die werd overgeslagen of mislukte) en elke verstuurde melding, zodat je achteraf ziet waarom een melding kwam wanneer ze kwam. De logberichten over het wekken noemen nu het voertuig.

### Opgelost

- Parkeeralarm werd nooit verstuurd als het incident op een oudere melding begon en het voertuig niet bevestigd kon worden. Het wekken dat een verse melding moet opleveren heeft een bekende laadmodus nodig, en mislukte dus altijd bij voertuigen zonder (zoals de meeste verbrandingsmotoren); in alleen-lezen-modus, tijdens een rate-limit-pauze en bij weinig quotum werd het overgeslagen. De melding wachtte dan tot het voertuig zich uit zichzelf meldde, wat een geparkeerd voertuig urenlang niet kan doen, en toonde die melding het voertuig beveiligd, dan werd er nooit een alarm verstuurd. Nu wordt het alarm toch verstuurd, eindigend met "Not confirmed: last report at …", als het wekken wordt overgeslagen of mislukt of als het voertuig zich niet binnen 5 minuten daarna meldt. Een wekpoging telt pas als gedaan zodra het voertuig die heeft geaccepteerd.

## [0.4.3]

### Toegevoegd

- Zolang de airco of de ventilatie draait, wordt het voertuig met zijn laadinterval gepolld (zoals tijdens het laden). Uitschakelen elders, bijvoorbeeld in de app, wordt zo eerder zichtbaar. Zodra een poll de klimaatregeling uit toont, geldt weer het normale interval.
- `brand/icon@2x.png` (512 x 512) naast `brand/icon.png`, de versie met hoge resolutie die Home Assistant op high-DPI-schermen gebruikt.

### Gewijzigd

- De laadmodus-selectie gebruikt het pictogram `mdi:ev-plug-ccs2` (CCS) in plaats van `mdi:ev-plug-type2`.

### Opgelost

- De airco bood de ventilatiemodus (`fan_only`) voor elk voertuig aan, zodat kiezen op een voertuig zonder actieve ventilatie (zoals een Enyaq) met een fout van de API eindigde. De modus wordt nu alleen aangeboden als het voertuig `startActiveVentilation` bij zijn operaties vermeldt.

## [0.4.2]

### Opgelost

- Parkeeralarm werd nooit verstuurd voor een net geparkeerd voertuig: het meldt zich één keer en slaapt dan, en die melding was ouder dan de poll die het incident opende, dus de melding bleef wachten op een nieuwere (en het wekken wordt vaak overgeslagen, bijv. als het pollen het grootste deel van het quotum gebruikt). Meldde het voertuig het probleem binnen één pollinginterval vóór die poll, dan begint het incident nu bij die melding, wordt het alarm daarop verstuurd en telt de wachttijd vanaf die melding. Oudere meldingen wekken het voertuig nog steeds eerst.

## [0.4.1]

### Gewijzigd

- Pictogrammen voor entiteiten die er geen hadden: de laadlimiet (sensor en number), het brandstofniveau, de laadmodus en de laadschakelaar. De API-statussensor gebruikt nu `mdi:api`, zodat hij zijn pictogram niet meer deelt met "Laatste voertuiggegevens".

## [0.4.0]

### Toegevoegd

- Parkeeralarm: een kritieke melding als een voertuig geparkeerd staat maar niet beveiligd is (betrouwbare vergrendelingsstatus niet `LOCKED`, deuren niet `CLOSED`, deuren vergrendeld niet `YES`, vergrendeld niet `YES` of ramen niet `CLOSED`; onbekende waarden tellen als niet beveiligd, ramen `UNSUPPORTED` wordt overgeslagen, en de betrouwbare vergrendelingsstatus wordt overgeslagen als het voertuig hem niet meldt). De notify-services die hem krijgen kies je in de opties (meerdere mogelijk); Companion-app-ontvangers krijgen hem als kritieke melding. Eén melding per incident, ook over herstarts en herladen heen. Hij wordt alleen verstuurd op gegevens die het voertuig na het begin van het incident meldde, zodat een oude momentopname geen vals alarm geeft; is er aan het eind van de wachttijd geen zulke melding, dan wordt het voertuig één keer per incident gewekt (twee verzoeken, overgeslagen in alleen-lezen-modus, tijdens een rate-limit-pauze of met minder dan 6 resterende verzoeken). Verder geen API-verzoeken.
- Number "Wachttijd parkeeralarm" per voertuig (schuifregelaar, 0-30 minuten, standaard 5): hoe lang een voertuig onbeveiligd mag blijven voordat de melding wordt verstuurd.
- Binaire sensor "Geparkeerd, niet beveiligd" met de mislukte controles in het attribuut `reasons`.
- Sensors "Deuren vergrendeld", "Betrouwbare vergrendelingsstatus" en "Parkeerstatus", met de waarden zoals de API ze meldt.

### Gewijzigd

- Diagnostics verbergen de ontvangers van het parkeeralarm.

## [0.3.1]

### Toegevoegd

- Sensor "Huidig pollinginterval" (diagnostisch): het interval in minuten waarmee het voertuig nu wordt gepolld (normaal of laadinterval, attribuut `mode`). Volgt een gewijzigde instelling direct.
- Na een geaccepteerd commando tonen de airco, de laadschakelaar, de laadlimiet en de laadmodus direct de verwachte toestand (attribuut `pending: true`) in plaats van op het voertuig te wachten. Die wordt vervangen zodra het voertuig nieuwere gegevens van dat onderdeel meldt en na 3 minuten (airco) of 5 minuten (overige) verworpen zonder melding. Een geweigerd commando verandert niets. Geen extra verzoeken.

### Gewijzigd

- De sensoren "Laatste poll" en "Rate limit tot" heten nu "Laatste API-poll" en "API-rate limit tot" (weergavenamen en vertalingen; entiteits-ID's van bestaande installaties blijven gelijk).

## [0.3.0]

### Toegevoegd

- Sensor "Laatste voertuiggegevens": wanneer het voertuig zelf voor het laatst gegevens naar de Škoda-servers stuurde (nieuwste `carCapturedTimestamp`), met de tijdstempel per onderdeel als attributen. In tegenstelling tot "Laatste poll" laat dit zien wanneer de verbinding tussen auto en servers onderbroken was.
- Knop "Voertuig wakker maken": de API heeft geen wake-up-aanroep, dus de knop stuurt de huidige laadmodus opnieuw (een commando dat niets verandert maar het voertuig moet bereiken), waardoor een slapend voertuig zich meldt. Kost twee verzoeken van het API-quotum.
- Number "Ladend voertuig wekken na (0 = uit)" (configuratiecategorie, standaard uit): als een voertuig laadt en zoveel minuten (stappen van 5, minimaal 10) geen gegevens heeft gemeld, wordt het op dezelfde manier gewekt. Overgeslagen tijdens een rate-limitpauze en als er minder dan 6 verzoeken van het uurquotum over zijn; nooit vaker dan de ingestelde tijd.
- Spaanse en Luxemburgse vertalingen (met dank aan janreimen), inclusief de entiteiten voor het wekken.

### Opgelost

- De Luxemburgse vertaling heet nu `lb.json`; Home Assistant gebruikt de taalcode `lb`, dus `lu.json` werd nooit geladen.

## [0.2.1]

### Opgelost

- Diagnostics bevatten geen VIN's (per-voertuig pollinginstellingen staan nu als `vehicle_1`, `vehicle_2`, ...) en geen voertuignaam meer.

## [0.2.0]

### Toegevoegd

- Binaire sensor "Vergrendeling laadkabel" voor het nieuwe veld `plugLockState` van API 1.1.0 (aan = ontgrendeld).

## [0.1.0]

### Toegevoegd

- Eerste release.
