# Your hand brace in 3D

### A simple guide to the 3D model, and how to print copies of it

---

## 1. What is this?

Your silver hand brace has been turned into a **3D model**: an exact digital
copy that a 3D printer can make. With it you can print plastic copies of the
brace and **try out changes** (a bit wider, a bit thicker, a loop more open or
more closed) without touching or bending your real silver brace.

This guide explains, in plain words:

- how the 3D model was made, and how accurate it is
- the main measurements
- how to print it, on a normal filament printer or on a resin printer
- how to try on a printed copy safely
- what to do if something goes wrong

There is a short list of the technical words at the end of this guide
([section 12](#12-words-explained)).

| Your real brace (painted white for filming) | The 3D model |
|---|---|
| ![real brace](img/real_brace_painted.jpg) | ![3D model](img/model_views.png) |

---

## 2. What does the brace look like?

The brace is made of **three flat silver strips**, joined by **two small
rivets** (little metal pins that hold the strips together).

- The **lower loop** is the wavy, bean-shaped ring at the bottom.
- The **upper loop** leans over the lower loop.
- A **middle strip** with a gentle S-curve is shared by both loops.
- Past each rivet, a short end of strip sticks out (about 10 mm on one side and 5 mm on the other).

Nothing about it is perfectly round or straight: it was bent by hand. The 3D
model keeps those natural bends.

![the silver brace before painting](img/real_brace_silver.jpg)

---

## 3. How was the 3D model made?

You filmed the brace with a tape measure next to it. From those videos:

1. **Pictures:** each video was cut into single pictures (8 per second).
2. **Where was the camera?** A program (COLMAP) worked out, for every picture,
   exactly where the phone was and which way it was pointing. It does this by
   recognising the same little spots on the tarp in many pictures.
3. **How big is it?** The tape measure in the picture gives the real size.
   Two different pictures gave the same answer to within 0.1 %.
4. **The shape:** the computer drew three bendy lines in 3D, one for each
   strip, and kept adjusting them until they matched the white brace in
   30 pictures at once, from all sides.
5. **The solid model:** around those lines it built flat strips
   (5.5 mm wide, 1.6 mm thick), the two rivets and the short ends.
6. **Checked:** the finished model was laid back over the original video.
   It lines up with the real brace in every picture (red = model):

![model laid over the video](img/model_on_video.jpg)

### How accurate is it?

- **The overall size and shape:** within about **1 mm**.
- **The strip width (5.5 mm):** measured from the video.
- **The strip thickness (1.6 mm):** a careful **estimate**. The strip is so thin
  that the video can't show its thickness clearly.
- **The rivets:** the paint hides them, so they were drawn small and flat
  (4 mm across), the way real rivets usually are.

> **Good to know:** the unpainted (silver) video shows the brace in a slightly
> different shape. The silver may have been bent a little between the two
> filming sessions. The model follows the painted brace, as it is now.

---

## 4. The main measurements

![what to measure](img/measure_en.png)

| What | Size |
|---|---|
| Total size (standing on the table) | 91 × 50 × 45 mm |
| From rivet to rivet (centre to centre) | **61 mm** |
| Lower loop, outside | 86 × 40 mm |
| Upper loop: length / highest point | 90 mm / 45 mm above the table |
| Strip width | 5.5 mm |
| Strip thickness | about 1.6 mm (estimate) |
| Ends sticking out past the rivets | 10 mm and 5 mm |

**Please check one thing with a ruler on the real brace:** the distance between
the centres of the two rivets. If it is about **61 mm**, the model is the right
size. If you have a caliper (sliding gauge), also measure the strip's
thickness and send it to the person who made this model; the model can then
be updated.

There is also a full technical drawing (for someone with a workshop or a 3D
printer) in `output/technical_drawing.pdf`:

![technical drawing](img/drawing.png)

---

## 5. Which file should I print?

All files are on GitHub: **https://github.com/krinya/hand-brace-3d**
(a private page; ask for access). The print files are in the folder `output/print/`.

| I have… | and I want… | print this file |
|---|---|---|
| a filament printer (PLA) | a **stiff, strong** test copy (best choice) | `brace_2.2mm_oriented_fdm.stl` |
| a filament printer (PETG) | a copy just like the original | `brace_oriented_fdm.stl` |
| a filament printer (TPU, rubbery) | a **soft** copy to test the fit | `brace_oriented_fdm.stl` |
| a resin printer | a **smooth, detailed** copy | `brace_oriented_resin.stl` |
| a resin printer | a stronger resin copy | `brace_2.2mm_oriented_resin.stl` |

- **1.6 mm** = the same thickness as your real brace.
- **2.2 mm** = a bit thicker, so plastic copies don't crack.
- The word **"oriented"** in the name means the file is **already tilted into
  the best position** for printing. Don't rotate it in the printer software.

### Which material?

| Material | What it is like | Good for |
|---|---|---|
| **PLA** | stiff, cheap, easy to print, but can **snap** if bent | quick shape tests (use the 2.2 mm file) |
| **PETG** | a bit flexible, tough, doesn't snap easily | copies you want to wear for a while |
| **TPU** | soft and rubbery | feeling the fit; it won't hold the hand like silver does |
| **Tough resin** | smooth and precise, strong | the nicest-looking copy; needs a resin printer |

---

## 6. Printing on a filament printer (PLA / PETG / TPU)

A filament printer melts a plastic thread and builds the object layer by
layer. The brace is a curved, "floating" shape, so the printer has to build
small **supports** underneath it. You break these off afterwards.

**The best position** (already set in the file): the brace lies **tilted at
about 45°**, lower loop at the bottom. This needs the fewest supports, and
most of the strip is printed along its length, which makes it stronger.

![best position for a filament printer](img/position_filament.png)
*Red = places that need support underneath. Blue = the printer's bed.*

### Step by step

1. Open the file in your printer software ("slicer"), for example
   Bambu Studio, PrusaSlicer, OrcaSlicer or Cura.
2. **Don't** press "auto orient" or "lay flat": the file is already in the best position.
3. Choose these settings (most slicers have them under "quality",
   "strength", "support" and "adhesion"):

| Setting | PLA | PETG | TPU |
|---|---|---|---|
| Layer height | 0.12 mm | 0.12 mm | 0.16 mm |
| Nozzle temperature | 210 °C | 238 °C | 225 °C |
| Bed temperature | 60 °C | 80 °C | 50 °C |
| Walls (perimeters) | 4 (6 for the 2.2 mm file) | same | same |
| Infill | 100 % | 100 % | 100 % |
| Supports | **On**, type "tree" / "organic", everywhere | same | same |
| Bed adhesion | **Brim** 8 mm | brim 8 mm | brim 5 mm |
| Speed | slow: about 30 mm/s for the outside | 30 mm/s | 20 mm/s |

4. Start the print. It takes about **1 to 1.5 hours**.
5. Let it cool down, then take it off the bed.
6. **Remove the supports** carefully with small pliers. Twist slowly, don't yank.
7. **Sand** every place that will touch your skin: first fine sandpaper
   (400 grit), then very fine (800 grit). Round off all sharp edges.

> A plastic copy at 1.6 mm can crack when you bend it open to put it on.
> If that happens, print the **2.2 mm** file or use **PETG**.

---

## 7. Printing on a resin printer

A resin printer hardens a liquid (resin) with light, layer by layer. The
result is very smooth and precise.

**The best position** (already set in the file): the brace **stands on one
end**. Each layer is then small, so the print comes loose easily from the
bottom of the tank and needs only a few supports.

![best position for a resin printer](img/position_resin.png)
*Red = places that need support.*

### Safety first

Liquid resin irritates the skin. **Wear nitrile gloves and safety glasses**,
work in a ventilated room, and keep it away from children and pets. Only touch
the brace with bare hands once it is washed and fully hardened.

### Step by step

1. Use a **tough** or **ABS-like** resin. Ordinary "standard" resin is too
   brittle for something that bends. (For copies that will be worn a lot,
   choose a resin that is sold as skin-safe.)
2. Open the file in the resin software (for example Chitubox or Lychee).
   Don't rotate it.
3. Let the software **raise the brace 5–8 mm** and add **light supports**.
   Try to keep supports on the **outside** of the loops, so the side that
   touches your hand stays smooth.
4. Settings: layer height **0.05 mm**. For exposure times, use what the resin
   maker recommends; a quick exposure test print first is a good idea.
5. Print (about **2 hours**).
6. **Wash** in isopropyl alcohol (IPA): 3 minutes in a "dirty" bath, then 3 minutes in a clean one. Let it dry.
7. **Remove the supports** (after washing, before hardening; they come off cleaner).
8. **Harden** it under UV light for 5–10 minutes (a curing station or sunlight);
   not much longer, or it gets brittle. Then sand away the little support marks.

---

## 8. After printing: checks before trying it on

1. **Measure:** the rivet centres of the printed copy should be **about 61 mm** apart.
   If not, the size went wrong in the printer software (check it is set to 100 %).
2. **Feel** every edge with your fingertip. Sand anything sharp or rough.
3. Hold it next to your real brace and compare.

### Trying it on

- Put it on gently, the same way as your real brace.
- Wear it for **10–15 minutes** the first time.
- **Take it off straight away** if it hurts, pinches, tingles more than usual,
  or leaves **red marks** that don't go away within about 20 minutes.
- Your real brace was made for you to help with nerve pain. Before you change
  how a copy holds your hand, **talk to your hand therapist or doctor**,
  and show them the printed copy.

---

## 9. Trying out changes

The person who made this model can quickly make new versions, for example:

| Change | Example |
|---|---|
| Thicker or thinner strip | 2.0 mm instead of 1.6 mm |
| Wider or narrower strip | 6 mm instead of 5.5 mm |
| Upper loop more open or more closed | turned 10° or 15° |
| Rounder or sharper joints | |

Two ready-made test versions are already there:
`variant_upper_loop_-15deg.stl` and `variant_upper_loop_15deg.stl` (upper loop
15° one way or the other). These are not yet tilted for printing: let the
slicer place them, or ask for an "oriented" version.

**A good way to test:** print the original and one change, wear each for a
short time, and write down what feels better. Change one thing at a time.

---

## 10. Problems and solutions

| Problem | Solution |
|---|---|
| The print comes loose from the bed | Use a brim (8 mm), clean the bed, glue stick for PLA |
| Thin hairs ("strings") between parts | Normal for a shape like this; snip them off or warm them briefly with a hair dryer |
| The copy snaps when you bend it | Print the 2.2 mm file, or use PETG instead of PLA |
| Rough spots where supports were | Sand with 400 then 800 grit |
| The copy is too big or too small | Check the scale is 100 %; measure rivet to rivet (61 mm) |
| Resin print failed or is missing parts | Do an exposure test; check the supports; slower lift speed |
| It doesn't fit like the real one | Possible: the silver brace may have been bent since filming. Measure the real one and ask for an update |

---

## 11. Where is everything?

All files are on **https://github.com/krinya/hand-brace-3d** (private).

| What | Where |
|---|---|
| This guide (English) | `docs/guide/Brace_guide_EN.pdf` |
| Deze handleiding (Nederlands) | `docs/guide/Brace_handleiding_NL.pdf` |
| Files to print | `output/print/` |
| The main 3D model | `output/brace.stl` |
| Technical drawing | `output/technical_drawing.pdf` |
| Detailed print settings (technical) | `PRINTING.md` |
| Your original videos | `videos/` |

---

## 12. Words explained

| Word | Meaning |
|---|---|
| **3D model** | A digital object you can view on a computer and send to a 3D printer |
| **STL file** | The usual file type for 3D models that are going to be printed |
| **Filament printer (FDM)** | A 3D printer that melts a plastic thread and builds layers |
| **Resin printer (SLA/MSLA)** | A 3D printer that hardens liquid resin with light |
| **Slicer** | The program that prepares the 3D model for your printer |
| **Supports** | Temporary pillars that hold up overhanging parts; you remove them afterwards |
| **Brim** | A thin extra rim around the bottom that helps the print stick to the bed |
| **Layer height** | How thick each printed layer is; smaller = smoother but slower |
| **Infill** | How solid the inside is; 100 % = completely solid |
| **PLA / PETG / TPU** | Types of printer plastic: stiff / tough / rubbery |
| **IPA** | Isopropyl alcohol, used to wash resin prints |
| **Curing** | Hardening a resin print with UV light |
| **Rivet** | A small metal pin that holds the strips of the brace together |
| **Caliper** | A sliding measuring tool for small sizes (to a tenth of a millimetre) |
