# Uw handbrace in 3D

### Een eenvoudige handleiding bij het 3D-model, en hoe u er kopieën van print

---

## 1. Wat is dit?

Van uw zilveren handbrace is een **3D-model** gemaakt: een precieze digitale
kopie die een 3D-printer kan maken. Daarmee kunt u plastic kopieën van de
brace printen en **veranderingen uitproberen** (iets breder, iets dikker, een
lus wat meer open of dicht) zonder dat u uw echte zilveren brace hoeft aan te
raken of te verbuigen.

In deze handleiding leest u in gewone woorden:

- hoe het 3D-model is gemaakt en hoe nauwkeurig het is
- de belangrijkste maten
- hoe u het print, op een gewone filamentprinter of op een resinprinter
- hoe u een geprinte kopie veilig past
- wat u doet als er iets misgaat

Achteraan staat een korte lijst met de technische woorden
([hoofdstuk 12](#12-woordenlijst)).

| Uw echte brace (wit geverfd om te filmen) | Het 3D-model |
|---|---|
| ![echte brace](img/real_brace_painted.jpg) | ![3D-model](img/model_views.png) |

---

## 2. Hoe ziet de brace eruit?

De brace bestaat uit **drie platte zilveren strips**, vastgemaakt met **twee
kleine klinknagels** (kleine metalen pinnetjes die de strips bij elkaar houden).

- De **onderste lus** is de golvende, boonvormige ring onderaan.
- De **bovenste lus** leunt over de onderste lus heen.
- Een **middelste strip** met een zachte S-bocht hoort bij allebei de lussen.
- Voorbij elke klinknagel steekt een kort stukje strip uit (ongeveer 10 mm aan de ene kant en 5 mm aan de andere).

Niets is precies rond of recht: de brace is met de hand gebogen. Het 3D-model
houdt die natuurlijke bochten aan.

![de zilveren brace voor het verven](img/real_brace_silver.jpg)

---

## 3. Hoe is het 3D-model gemaakt?

U hebt de brace gefilmd met een rolmaat ernaast. Uit die filmpjes:

1. **Foto's:** elk filmpje is in losse foto's geknipt (8 per seconde).
2. **Waar stond de camera?** Een programma (COLMAP) heeft voor elke foto
   precies uitgerekend waar de telefoon was en welke kant hij op wees. Dat doet
   het door dezelfde kleine plekjes op het zeil in veel foto's te herkennen.
3. **Hoe groot is het?** De rolmaat op de foto geeft de echte maat.
   Twee verschillende foto's gaven hetzelfde antwoord, tot op 0,1 %.
4. **De vorm:** de computer tekende drie buigzame lijnen in 3D, één per
   strip, en paste die net zo lang aan tot ze in 30 foto's tegelijk, van alle
   kanten, precies op de witte brace lagen.
5. **Het massieve model:** rond die lijnen zijn platte strips gemaakt
   (5,5 mm breed, 1,6 mm dik), met de twee klinknagels en de korte uiteinden.
6. **Gecontroleerd:** het klare model is terug over het originele filmpje
   gelegd. Het valt in elke foto samen met de echte brace (rood = model):

![model over het filmpje gelegd](img/model_on_video.jpg)

### Hoe nauwkeurig is het?

- **De totale maat en vorm:** op ongeveer **1 mm** nauwkeurig.
- **De breedte van de strip (5,5 mm):** gemeten uit het filmpje.
- **De dikte van de strip (1,6 mm):** een zorgvuldige **schatting**. De strip is
  zo dun dat het filmpje de dikte niet duidelijk laat zien.
- **De klinknagels:** die zitten onder de verf. Daarom zijn ze klein en plat
  getekend (4 mm doorsnee), zoals echte klinknagels meestal zijn.

> **Goed om te weten:** in het ongeverfde (zilveren) filmpje heeft de brace een
> iets andere vorm. Misschien is het zilver tussen de twee keer filmen een
> beetje verbogen. Het model volgt de geverfde brace, zoals hij nu is.

---

## 4. De belangrijkste maten

![wat u meet](img/measure_nl.png)

| Wat | Maat |
|---|---|
| Totale maat (staand op tafel) | 91 × 50 × 45 mm |
| Van klinknagel tot klinknagel (hart op hart) | **61 mm** |
| Onderste lus, buitenkant | 86 × 40 mm |
| Bovenste lus: lengte / hoogste punt | 90 mm / 45 mm boven de tafel |
| Breedte strip | 5,5 mm |
| Dikte strip | ongeveer 1,6 mm (schatting) |
| Uiteinden voorbij de klinknagels | 10 mm en 5 mm |

**Wilt u één ding nameten met een liniaal aan de echte brace?** De afstand
tussen het midden van de twee klinknagels. Is dat ongeveer **61 mm**, dan heeft
het model de goede maat. Hebt u een schuifmaat, meet dan ook de dikte van de
strip en geef die door aan degene die dit model heeft gemaakt; dan kan het
model worden bijgewerkt.

Er is ook een volledige technische tekening (voor iemand met een werkplaats
of een 3D-printer) in `output/technical_drawing.pdf`:

![technische tekening](img/drawing.png)

---

## 5. Welk bestand print ik?

Alle bestanden staan op GitHub: **https://github.com/krinya/hand-brace-3d**
(een afgeschermde pagina; vraag om toegang). De printbestanden staan in de map `output/print/`.

| Ik heb… | en ik wil… | print dit bestand |
|---|---|---|
| een filamentprinter (PLA) | een **stevige, sterke** testkopie (beste keus) | `brace_2.2mm_oriented_fdm.stl` |
| een filamentprinter (PETG) | een kopie net als het origineel | `brace_oriented_fdm.stl` |
| een filamentprinter (TPU, rubberachtig) | een **zachte** kopie om de pasvorm te voelen | `brace_oriented_fdm.stl` |
| een resinprinter | een **gladde, nauwkeurige** kopie | `brace_oriented_resin.stl` |
| een resinprinter | een sterkere kopie in resin | `brace_2.2mm_oriented_resin.stl` |

- **1.6 mm** = even dik als uw echte brace.
- **2.2 mm** = iets dikker, zodat plastic kopieën niet breken.
- Het woord **"oriented"** in de naam betekent: het bestand ligt **al gekanteld
  in de beste stand** om te printen. Draai het niet in het printprogramma.

### Welk materiaal?

| Materiaal | Hoe is het? | Goed voor |
|---|---|---|
| **PLA** | stijf, goedkoop, makkelijk te printen, maar kan **breken** als u het buigt | snel de vorm testen (neem het 2.2 mm-bestand) |
| **PETG** | iets buigzaam, taai, breekt niet snel | kopieën die u een tijdje wilt dragen |
| **TPU** | zacht en rubberachtig | de pasvorm voelen; houdt de hand niet vast zoals zilver |
| **Taaie resin** | glad, precies en sterk | de mooiste kopie; hiervoor is een resinprinter nodig |

---

## 6. Printen op een filamentprinter (PLA / PETG / TPU)

Een filamentprinter smelt een plastic draad en bouwt het voorwerp laagje voor
laagje op. De brace heeft een gebogen, "zwevende" vorm. Daarom bouwt de
printer er kleine **steunen** onder (supports). Die breekt u er na het printen af.

**De beste stand** (staat al goed in het bestand): de brace ligt **ongeveer
45° gekanteld**, met de onderste lus onderaan. Zo zijn er de minste steunen
nodig, en wordt het grootste deel van de strip in de lengte geprint. Dat maakt
hem sterker.

![beste stand voor een filamentprinter](img/position_filament.png)
*Rood = plekken die een steun eronder nodig hebben. Blauw = het printbed.*

### Stap voor stap

1. Open het bestand in uw printprogramma (de "slicer"), bijvoorbeeld
   Bambu Studio, PrusaSlicer, OrcaSlicer of Cura.
2. Druk **niet** op "automatisch draaien" of "plat leggen": het bestand ligt al goed.
3. Kies deze instellingen (in de meeste slicers onder "kwaliteit",
   "sterkte", "support" en "hechting"):

| Instelling | PLA | PETG | TPU |
|---|---|---|---|
| Laaghoogte | 0,12 mm | 0,12 mm | 0,16 mm |
| Temperatuur spuitmond | 210 °C | 238 °C | 225 °C |
| Temperatuur printbed | 60 °C | 80 °C | 50 °C |
| Wanden (perimeters) | 4 (6 bij het 2.2 mm-bestand) | zelfde | zelfde |
| Vulling (infill) | 100 % | 100 % | 100 % |
| Steunen (supports) | **Aan**, soort "tree" / "organic", overal | zelfde | zelfde |
| Hechting aan het bed | **Brim** 8 mm | brim 8 mm | brim 5 mm |
| Snelheid | rustig: ongeveer 30 mm/s voor de buitenkant | 30 mm/s | 20 mm/s |

4. Start de print. Dat duurt ongeveer **1 tot 1,5 uur**.
5. Laat hem afkoelen en haal hem dan van het bed.
6. **Haal de steunen eraf** met een klein tangetje. Langzaam draaien, niet rukken.
7. **Schuur** elke plek die uw huid raakt: eerst fijn schuurpapier (korrel 400),
   dan heel fijn (korrel 800). Rond alle scherpe randjes af.

> Een plastic kopie van 1,6 mm kan breken als u hem openbuigt om hem om te doen.
> Gebeurt dat, print dan het **2.2 mm**-bestand of gebruik **PETG**.

---

## 7. Printen op een resinprinter

Een resinprinter maakt een vloeistof (resin, een soort hars) laag voor laag
hard met licht. Het resultaat is heel glad en precies.

**De beste stand** (staat al goed in het bestand): de brace **staat op één
uiteinde**. Elke laag is dan klein. Zo komt de print makkelijk los van de
bodem van de bak en zijn er maar weinig steunen nodig.

![beste stand voor een resinprinter](img/position_resin.png)
*Rood = plekken die een steun nodig hebben.*

### Eerst: veiligheid

Vloeibare resin irriteert de huid. **Draag nitril handschoenen en een
veiligheidsbril**, werk in een geventileerde ruimte en houd het weg van
kinderen en huisdieren. Pak de brace pas met blote handen vast als hij
gewassen en helemaal uitgehard is.

### Stap voor stap

1. Gebruik **taaie** ("tough") of **ABS-achtige** resin. Gewone "standaard"
   resin is te bros voor iets dat buigt. (Voor kopieën die u veel draagt:
   kies een resin die als huidvriendelijk wordt verkocht.)
2. Open het bestand in het resinprogramma (bijvoorbeeld Chitubox of Lychee).
   Niet draaien.
3. Laat het programma de brace **5–8 mm optillen** en **lichte steunen** zetten.
   Zet de steunen het liefst op de **buitenkant** van de lussen, zodat de kant
   die uw hand raakt glad blijft.
4. Instellingen: laaghoogte **0,05 mm**. Voor de belichtingstijd: gebruik wat de
   maker van de resin aanraadt. Een korte testprint voor de belichting vooraf is verstandig.
5. Printen (ongeveer **2 uur**).
6. **Wassen** in isopropylalcohol (IPA): 3 minuten in een "vuil" bad, dan
   3 minuten in een schoon bad. Laten drogen.
7. **Steunen eraf halen** (na het wassen, vóór het uitharden; dan gaan ze er netter af).
8. **Uitharden** onder UV-licht, 5–10 minuten (een uithardingsstation of de zon);
   niet veel langer, anders wordt het bros. Schuur daarna de kleine plekjes van de steunen glad.

---

## 8. Na het printen: controleren voor het passen

1. **Meten:** het midden van de klinknagels van de geprinte kopie moet **ongeveer 61 mm**
   uit elkaar liggen. Klopt dat niet, dan is de maat in het printprogramma
   veranderd (controleer of die op 100 % staat).
2. **Voel** met uw vingertop langs elke rand. Schuur alles wat scherp of ruw is.
3. Houd de kopie naast uw echte brace en vergelijk.

### Passen

- Doe hem rustig om, net zoals uw echte brace.
- Draag hem de eerste keer **10–15 minuten**.
- **Doe hem meteen af** als het pijn doet, knelt, meer tintelt dan normaal,
  of **rode plekken** geeft die niet binnen ongeveer 20 minuten weg zijn.
- Uw echte brace is voor u gemaakt om te helpen tegen zenuwpijn. Voordat u
  verandert hoe een kopie uw hand vasthoudt: **overleg met uw handtherapeut
  of arts**, en laat hun de geprinte kopie zien.

---

## 9. Veranderingen uitproberen

Degene die dit model heeft gemaakt, kan snel nieuwe versies maken, bijvoorbeeld:

| Verandering | Voorbeeld |
|---|---|
| Dikkere of dunnere strip | 2,0 mm in plaats van 1,6 mm |
| Bredere of smallere strip | 6 mm in plaats van 5,5 mm |
| Bovenste lus meer open of meer dicht | 10° of 15° gedraaid |
| Rondere of scherpere verbindingen | |

Er staan al twee testversies klaar:
`variant_upper_loop_-15deg.stl` en `variant_upper_loop_15deg.stl` (bovenste lus
15° de ene of de andere kant op). Die liggen nog niet gekanteld om te printen:
laat de slicer ze neerleggen, of vraag om een "oriented" versie.

**Een goede manier om te testen:** print het origineel en één verandering, draag
ze allebei even, en schrijf op wat beter voelt. Verander steeds één ding tegelijk.

---

## 10. Problemen en oplossingen

| Probleem | Oplossing |
|---|---|
| De print laat los van het bed | Gebruik een brim (8 mm), maak het bed schoon, lijmstift bij PLA |
| Dunne draadjes tussen de delen | Normaal bij zo'n vorm; knip ze af of verwarm ze kort met een föhn |
| De kopie breekt als u hem buigt | Print het 2.2 mm-bestand, of gebruik PETG in plaats van PLA |
| Ruwe plekjes waar steunen zaten | Schuren met korrel 400, dan 800 |
| De kopie is te groot of te klein | Controleer of de schaal op 100 % staat; meet klinknagel tot klinknagel (61 mm) |
| Resinprint mislukt of mist stukken | Doe een belichtingstest; controleer de steunen; langzamer optillen |
| Hij past niet zoals de echte | Kan: misschien is de zilveren brace na het filmen verbogen. Meet de echte na en vraag om een nieuwe versie |

---

## 11. Waar staat alles?

Alle bestanden staan op **https://github.com/krinya/hand-brace-3d** (afgeschermd).

| Wat | Waar |
|---|---|
| Deze handleiding (Nederlands) | `docs/guide/Brace_handleiding_NL.pdf` |
| This guide (English) | `docs/guide/Brace_guide_EN.pdf` |
| Bestanden om te printen | `output/print/` |
| Het hoofdmodel in 3D | `output/brace.stl` |
| Technische tekening | `output/technical_drawing.pdf` |
| Uitgebreide printinstellingen (technisch, Engels) | `PRINTING.md` |
| Uw originele filmpjes | `videos/` |

---

## 12. Woordenlijst

| Woord | Betekenis |
|---|---|
| **3D-model** | Een digitaal voorwerp dat u op de computer bekijkt en naar een 3D-printer stuurt |
| **STL-bestand** | Het gewone bestandstype voor 3D-modellen die geprint worden |
| **Filamentprinter (FDM)** | Een 3D-printer die een plastic draad smelt en laagjes opbouwt |
| **Resinprinter (SLA/MSLA)** | Een 3D-printer die vloeibare resin met licht hard maakt |
| **Slicer** | Het programma dat het 3D-model klaarmaakt voor uw printer |
| **Steunen (supports)** | Tijdelijke pilaartjes onder overhangende delen; die haalt u er later af |
| **Brim** | Een dun extra randje onderaan, zodat de print beter op het bed blijft zitten |
| **Laaghoogte** | Hoe dik elke geprinte laag is; kleiner = gladder maar langzamer |
| **Vulling (infill)** | Hoe massief de binnenkant is; 100 % = helemaal massief |
| **PLA / PETG / TPU** | Soorten printerplastic: stijf / taai / rubberachtig |
| **IPA** | Isopropylalcohol, om resinprints mee te wassen |
| **Uitharden** | Een resinprint hard maken met UV-licht |
| **Klinknagel** | Een klein metalen pinnetje dat de strips van de brace bij elkaar houdt |
| **Schuifmaat** | Een meetinstrument voor kleine maten (tot op een tiende millimeter) |
