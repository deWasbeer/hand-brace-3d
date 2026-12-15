# Printing the brace

Two ways to print it: an **FDM printer** (filament: PLA, PETG, TPU) or a **resin
printer** (MSLA/SLA). Ready-oriented files are in [`output/print/`](output/print/):
load them as they are and don't let the slicer auto-orient or "lay flat on face".

| file | for |
|---|---|
| `brace_oriented_fdm.stl` | FDM, strip 1.6 mm (as measured) |
| `brace_2.2mm_oriented_fdm.stl` | FDM, strip 2.2 mm (**recommended for PLA**: stiffer, less likely to crack) |
| `brace_oriented_resin.stl` | resin, strip 1.6 mm |
| `brace_2.2mm_oriented_resin.stl` | resin, strip 2.2 mm |

Size 91 × 50 × 45 mm (standing as filmed). Material: about 4 g PLA (1.6 mm) or 6 g (2.2 mm),
plus supports; about 3.5–5 ml of resin. Dimensions: see the
[technical drawing](output/technical_drawing.pdf).

## Orientation

`tools/print_orientation.py` tried 600 build directions and scored each one
(numbers for the 1.6 mm model):

| | support needed (FDM, >45°) | support needed (resin, >30°) | strip running vertically¹ | largest single layer² | height |
|---|---|---|---|---|---|
| as `brace.stl` is saved | 908 mm² | 1187 mm² | 13 % | 358 mm² | 45 mm |
| **FDM pick**: tilted ~45° | **425 mm²** | — | **11 %** | 193 mm² | 55 mm |
| **Resin pick**: standing on its end | — | **762 mm²** | (70 %, no issue in resin) | **115 mm²** | 91 mm |

¹ In FDM the layer lines are the weak direction. Where the strip runs vertically,
the layers cross the strip, and that's where a flexed part snaps. Resin parts
are equally strong in every direction.
² A large flat layer pulls hard on the resin vat film; smaller layers print more reliably.

**FDM:** the brace lies tilted about 45°, lower loop down, so both loops lean.
Most of the strip then runs along the layers, and supports halve compared with
printing it upright. Only a small part touches the bed, so use a brim.
![FDM orientation](output/print/orientation_fdm.png)

**Resin:** stand it on one end (the rivet line roughly vertical). Each layer is
then a few small strip cross-sections, so peel forces stay low and few supports
are needed. Raise it 5–8 mm off the plate on supports (the file sits at z = 0;
let the slicer lift it).
![Resin orientation](output/print/orientation_resin.png)

## FDM settings (0.4 mm nozzle)

| setting | PLA | PETG | TPU 95A |
|---|---|---|---|
| layer height | 0.12 mm (first layer 0.2) | 0.12 mm (first 0.2) | 0.16 mm (first 0.2) |
| nozzle / bed | 210 °C / 60 °C | 238 °C / 80 °C | 225 °C / 50 °C |
| part cooling | 100 % from layer 3 | 30–50 % | 50 % |
| walls | 4 (1.6 mm strip → solid) / 6 for the 2.2 mm version | same | same |
| top / bottom layers | 5 / 5 | 5 / 5 | 5 / 5 |
| infill | 100 % (the walls fill it anyway) | 100 % | 100 % |
| outer / inner wall speed | 30 / 50 mm/s | 30 / 45 mm/s | 20 / 25 mm/s |
| minimum layer time | 8 s (or print 2–3 copies together) | 10 s | 10 s |
| supports | tree (organic), everywhere, 45° threshold | tree, 45° | tree, 45° |
| support Z / XY distance | 0.2 / 0.8 mm | 0.25 / 0.8 mm | 0.25 / 1.0 mm |
| support interface | 2 layers | 2 layers | none (tears off) |
| adhesion | brim 8 mm + glue stick | brim 8 mm (glue stick as release on PEI) | brim 5 mm |
| retraction (direct drive) | 0.8 mm @ 35 mm/s | 1.0 mm @ 35 mm/s | 0.5 mm @ 25 mm/s or off |
| seam | rear / aligned | rear | rear |

Notes:
- **PLA is brittle at 1.6 mm.** If the brace has to flex to go on, use the 2.2 mm
  version, or print PETG. TPU gives a soft, flexible test brace: good for trying
  the fit, but it won't hold a position the way the silver does.
- Expect about 1–1.5 h per brace at these settings (most of it supports).
- Remove supports gently; sand the inner faces that touch the skin (400 → 800 grit).

## Resin settings (MSLA, 405 nm)

Exposure depends on the resin and printer. Start from the resin maker's values
and run an exposure test (e.g. the AmeraLabs town or Cones of Calibration) first.

| setting | value |
|---|---|
| resin | **tough / ABS-like** or a tough resin mixed with 20–30 % flexible resin. Standard resin is too brittle for a part that flexes. |
| layer height | 0.05 mm |
| exposure | typical mono-LCD: 2–3 s normal, 25–35 s bottom, 4–6 bottom layers (calibrate) |
| lift distance / speed | 6–8 mm, slow (≈60 mm/min) for the first mm |
| lift from plate | 5–8 mm on supports; the part doesn't touch the plate |
| supports | light–medium; tip 0.3–0.4 mm; 60–80 % density; slicer's island check on |
| support placement | outer faces of the loops where possible, so the skin-side faces stay smooth |
| hollowing | no (the strips are solid and thin) |
| wash | IPA, 2 × 3 min (dirty bath then clean), then dry fully |
| supports off | after washing, before curing (they snap off cleaner) |
| cure | 405 nm, 5–10 min, 60 °C if the curing station heats; don't over-cure (brittle) |

Notes:
- **Skin contact:** uncured resin irritates skin. Wear gloves until it's washed and
  fully cured, and sand any support marks. For a brace worn for long periods,
  prefer a resin sold as skin-safe or biocompatible.
- Expect about 2 h per brace (91 mm tall at 0.05 mm layers). Several fit side by side on the plate.

## Before wearing a printed test brace

- Check the scale: the printed rivet centres should be **61 mm** apart.
- Round off every edge that touches the hand.
- The original is a prescribed brace for nerve pain: have a hand therapist or
  doctor look at changes that affect how it holds the hand.
