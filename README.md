# Hand brace: 3D model from phone videos

A 3D-printable model of a hand-made silver hand brace, rebuilt from
[11 short phone videos](#source-videos) (WhatsApp, 848×478) of the brace lying
on a tarp next to a tape measure. The goal is to 3D-print copies and try alterations before changing
the real brace.

![Final model](output/brace_render.png)

> ### For the brace's owner: start here / Voor de eigenaar: begin hier
> A plain-language guide to the model and how to print it, with pictures:
>
> - **English:** [Brace_guide_EN.pdf](docs/guide/Brace_guide_EN.pdf) ([read online](docs/guide/Brace_guide_EN.md))
> - **Nederlands:** [Brace_handleiding_NL.pdf](docs/guide/Brace_handleiding_NL.pdf) ([online lezen](docs/guide/Brace_handleiding_NL.md))
>
> Everything below is the technical background.

**Print file:** [`output/brace.stl`](output/brace.stl): 91 × 50 × 45 mm standing as filmed,
watertight, strip 5.5 × 1.6 mm, rivet joints 4.4–4.8 mm thick.

- **Technical drawing with dimensions:** [`output/technical_drawing.pdf`](output/technical_drawing.pdf)
  ([PNG preview](output/technical_drawing.png))
- **How to print it (FDM/PLA and resin), with pre-oriented files:** [PRINTING.md](PRINTING.md)

---

## What the brace is

From the videos (the unpainted silver video, v06, shows the rivets clearly), the brace is
**three flat silver strips running between two rivets**, with short tails past each rivet:

| strip | what it does |
|---|---|
| front strip (lower loop) | wavy, roughly kidney-shaped loop that rests on the table and climbs up to both rivets |
| middle strip | wavy S-shaped strip between the rivets, shared by both loops |
| top strip (upper loop) | leans over the lower loop, with a rounded end that turns back past the right rivet |
| tails | ~10 mm past the left rivet (continuing the front strip; the silver video shows screw holes there) and a ~5 mm tab at the right rivet |

The rivets are about **61 mm apart** and sit off the table (4 mm and 10 mm up
when the brace stands as filmed), not at table level. The strips are hand-bent,
so nothing is symmetric.

## How the model was made

The approach got better in steps; every step was checked against the video.

| version | method | result |
|---|---|---|
| — | Apple Object Capture (RealityKit photogrammetry) | failed: rebuilt the tarp, the thin strip is just a bump ([image](docs/apple_object_capture_result.png)) |
| v1 | measured from one top-down frame + tape, parametric model | right idea, wrong sizes |
| v2 | COLMAP camera tracking + silhouette carving ("visual hull"), parametric model fitted to it | sizes closer, but projected back onto the video the **shape is clearly wrong** ([image](docs/v2_parametric_on_video.jpg)) |
| v3 | **free-form 3D curves fitted directly to the brace outline in 30 tracked frames** | matches the video to ~1.3 px, including frames the fit never saw ([image](docs/curve_fit_on_video.jpg)) |
| v4 (current) | v3 + strip tails, measured strip width, flat two-layer riveted joints, smooth blends | final ([joints](docs/rivet_joints.png), [check on video](output/fit_check_on_video.jpg)) |

### Pipeline (v3/v4)

1. **Frames:** `tools/extract_frames.swift` pulls 8 frames/s from each video.
2. **Camera tracking:** `tools/sfm.sh` runs COLMAP (CPU, exhaustive matching) per video.
   All frames registered in every video (reprojection error < 1 px), helped by the
   tarp's ripstop texture.
3. **Scale:** `tools/tape_scale.py` casts two tape-measure marks onto the floor plane.
   Two independent frames agree within 0.1–0.2 % (v05: 33.9 mm per COLMAP unit).
4. **Brace outline:** white paint on a dark tarp, so a brightness threshold gives
   the brace in each frame (`tools/carve.py: brace_mask`).
5. **Shape:** `tools/curve_fit.py`: three Catmull-Rom splines (9 control points each)
   between two free rivet points, plus two tail splines. Fitted by least squares
   so every curve point lands on the brace and every brace pixel is near a curve,
   with a bending penalty. Starting shape and topology read off the frames by eye.
6. **Solid:** `tools/smooth_brace.py` sweeps a rounded-rectangle band along each
   curve as a signed distance field, builds the rivet joints (below), joins
   everything with a 0.8 mm smooth blend and extracts the surface with marching cubes.
7. **Check:** `tools/overlay.py` projects the solid back onto the real frames.

> The brace was **moved partway through some videos**. Only still stretches of
> frames are used (v05: frames 0–59).

### Rivet joints

Built like real riveted strips: over the last 14 mm before each rivet the strips
turn so their flat faces lie in one plane (normal to the rivet axis) and stack in
**two layers**: the upper loop's strip on one side, the others on the other. A
small rivet (4 mm head, 0.5 mm proud) goes through the faces.

| | through the rivet | thickest point within 3 mm |
|---|---|---|
| earlier version (strips crossing, 5.5 mm domed rivets) | 6.8–7.6 mm | 8.6–8.7 mm |
| **now** | **4.4–4.8 mm** (2 × 1.6 mm strip + 2 × 0.5 mm heads) | 6.8–7.0 mm |

The remaining extra thickness near the joints is where the steep upper strip
turns flat. [Close-up](docs/rivet_joints.png).

### Strip width and thickness

- **Width 5.5 mm**, measured: the strip's brightness profile across hundreds of
  points where the band faces the camera, measured at half its peak brightness
  above the background (`tools/measure_strip_fwhm.py`: median 5.4 mm, middle half 4.6–6.1 mm).
- **Thickness 1.6 mm**, *inferred*: edge-on, the strip spans only 4–5 pixels, below
  what these compressed videos resolve. 1.6 mm is where the silhouette-overlap
  search (`tools/measure_strip.py`) puts the thickness for a 5.5 mm width.
- The paint layer adds a little to both. **Measuring the real strip with calipers
  would beat both numbers.**

### How sure are the sizes?

- **Scale** comes from the tape measure: two different frames of v05, using
  different marks (2″→4″ and 4→14 cm), agree within 0.1 % (33.90 vs 33.91 mm per
  COLMAP unit). v02, scaled from its own tape, gave the same brace length within
  0.3 %. Overall size is good to about 1 % (≈1 mm). One camera model covers the
  whole scene, so the brace standing above the tarp doesn't change the scale.
- **Quick check on the real brace:** rivet centre to rivet centre should be **61 mm**.

### What is not certain

- **The unpainted silver video (v06) shows a different shape.** Placing the v05 brace
  into it, rigidly or with the upper loop pivoted about the rivet axis, doesn't fit
  (≥ 4 px vs 1.3 px), and a free-form refit from there didn't converge
  (`tools/align_pivot.py`). Most likely the soft silver was bent between filming
  sessions. **This model follows v05 (the painted brace, its current state).**
- Small dents and twists below ~1 mm aren't captured.

## Files

| file | what |
|---|---|
| `output/brace.stl` | **main model**: as measured, strip 5.5 × 1.6 mm |
| `output/brace_print_2.2mm.stl` | same shape, strip 2.2 mm thick (stiffer print) |
| `output/variant_upper_loop_-15deg.stl`, `..._15deg.stl` | upper loop turned ±15° about the rivet axis, for fit testing |
| `output/brace_v3_curves.npz` | fitted centrelines (rivets `R`, strip control points `C`, tails `T`, in mm) |
| `output/brace_render.png`, `output/fit_check_on_video.jpg` | render and video check |
| `output/technical_drawing.pdf` / `.png` | A3 drawing: front/top/side/iso views, strip section, rivet joint, key dimensions |
| `output/print/` | STLs pre-oriented for FDM and resin, plus orientation previews ([PRINTING.md](PRINTING.md)) |
| `docs/guide/` | **plain-language guides for the owner**, English and Dutch, as Markdown and PDF |
| `PRINTING.md` | technical print guide: orientation scores, full FDM and resin settings |
| `output/history/` | earlier versions (v1, v2, raw carved scan) |
| `videos/` | the 11 source videos ([list](#source-videos)) |
| `tools/` | all scripts |
| `docs/` | images used in this README and the guides |

## Making alterations

```bash
# thicker / wider strip
python tools/smooth_brace.py output/brace_v3_curves.npz my_brace.stl --width 6 --thick 2.0
# upper loop more open (+) or closed (-), degrees about the rivet axis
python tools/smooth_brace.py output/brace_v3_curves.npz my_brace.stl --loopB-angle 10
# softer or sharper blends where strips meet
python tools/smooth_brace.py output/brace_v3_curves.npz my_brace.stl --blend 1.5
```

For shape changes, edit the control points in `brace_v3_curves.npz` (numpy) or
load the STL in CAD.

### Printing

See **[PRINTING.md](PRINTING.md)**: best orientations (found by scoring 600
build directions), FDM settings for PLA/PETG/TPU, resin settings, and
pre-oriented STLs in `output/print/`.

## Source videos

The 11 original videos are in [`videos/`](videos/). The scripts number them in
filename order:

| # | file | notes |
|---|---|---|
| v00 | `WhatsApp Video 2026-12-13 at 1.31.00 PM.mp4` | painted |
| v01 | `WhatsApp Video 2026-12-13 at 1.31.03 PM.mp4` | painted |
| v02 | `WhatsApp Video 2026-12-13 at 1.31.21 PM (1).mp4` | painted; used to cross-check sizes |
| v03 | `WhatsApp Video 2026-12-13 at 1.31.21 PM (2).mp4` | painted |
| v04 | `WhatsApp Video 2026-12-13 at 1.31.21 PM (3).mp4` | painted; used to cross-check sizes |
| v05 | `WhatsApp Video 2026-12-13 at 1.31.21 PM (4).mp4` | painted; **the model is fitted to frames 0–59 of this one** |
| v06 | `WhatsApp Video 2026-12-13 at 1.31.21 PM.mp4` | **unpainted silver**: rivets visible; brace moved mid-video |
| v07 | `WhatsApp Video 2026-12-13 at 11.31.29 AM.mp4` | painted |
| v08 | `WhatsApp Video 2026-12-13 at 11.31.33 AM.mp4` | painted |
| v09 | `WhatsApp Video 2026-12-13 at 11.31.41 AM (1).mp4` | painted |
| v10 | `WhatsApp Video 2026-12-13 at 11.31.41 AM.mp4` | painted |

Frame names like `v05_f0024` mean video v05, frame 24 at 8 frames/s.

## Reproducing

Everything runs from the videos in this repo. Tested on macOS (Apple Silicon)
with Python 3.14 and COLMAP 4.2 (CPU only). Example for v05, the video the model
is fitted to:

```bash
python3 -m venv venv && ./venv/bin/pip install -r requirements.txt
brew install colmap

# 1. frames: 8 per second from every video, then one folder per video
swift tools/extract_frames.swift videos frames 8
for v in $(ls frames | sed 's/_f.*//' | sort -u); do
  mkdir -p pv/$v/images && mv frames/${v}_*.jpg pv/$v/images/
done

# 2. camera tracking (a few minutes per video)
tools/sfm.sh pv/v05

# 3. scale: two tape marks in one frame (pixel x y of each) and their distance in mm.
#    For v05 these are the 2" and 4" marks; prints ~33.9 mm per unit.
./venv/bin/python tools/tape_scale.py pv/v05 v05_f0064.jpg 240 215 236 402 50.8

# 4. fit the strip curves to frames 0-59 (where the brace stays still).
#    Start from the curves in this repo (or from your own rough guess).
./venv/bin/python tools/curve_fit.py pv/v05 0:60 33.9 output/brace_v3_curves.npz curves.npz

# 5. build the printable solid and check it against the video
./venv/bin/python tools/smooth_brace.py curves.npz brace.stl --local brace_local.stl
python3 -c "import numpy; numpy.save('pose_id.npy', numpy.zeros(6))"
./venv/bin/python tools/overlay.py pv/v05 0:60 33.9 brace_local.stl pose_id.npy check.jpg 0 25 33 49
```

The `.npz` curve files hold the rivets `R` (2×3), the strip control points `C`
(3×9×3) and the tails `T` (2×3×3), in mm, in the local frame `tools/carve.py`
builds for that video segment (floor at z = 0).

Drawing and print preparation:

```bash
./venv/bin/python tools/drawing.py output/brace_v3_curves.npz brace_local.stl output/technical_drawing.pdf
./venv/bin/python tools/print_orientation.py output/brace.stl output/brace_v3_curves.npz output/print
```

Guides (Markdown → PDF; needs Google Chrome):

```bash
./venv/bin/python tools/make_guides.py docs/guide
```

Earlier stages: `tools/carve.py` (visual hull), `tools/fit_model.py` +
`tools/brace_model.py` (parametric v2), `tools/photogrammetry.swift` (Apple Object Capture).

## Project history

What was done, in order:

1. **First try:** Apple Object Capture on the videos. It failed: the thin strip is
   too featureless at WhatsApp resolution, so it rebuilt the tarp instead.
2. **v1:** a parametric model measured from one top-down frame and the tape measure.
3. **Professional pipeline:** COLMAP camera tracking for 7 videos (every frame
   registered), tape-measure scale, silhouette carving. Found that the brace was
   moved partway through some videos.
4. **v2:** the parametric model fitted to the carved scans. Projected back onto the
   video, it clearly had the wrong shape.
5. **v3:** free-form 3D curves (rivets and three strips) fitted directly to the
   brace outline in 30 frames, ~1.3 px error, confirmed on held-out frames.
   The topology was read off the unpainted video.
6. **Rivet areas tidied:** real strip tails added, fins removed, no twisting at the joints.
7. **Open items:** strip width measured (5.5 mm; thickness 1.6 mm estimated);
   smooth blended joints; the pivot hypothesis tested on the silver video (not
   confirmed); ±15° upper-loop variants and a 2.2 mm print version.
8. **Repo:** private GitHub repo with the videos and this README.
9. **Scale check:** confirmed from the tape measure (±1 %).
10. **Slimmer rivet joints:** flat two-layer stack and small rivets, 4.4–4.8 mm
    (was 6.8–7.6 mm).
11. **Technical drawing** (A3) and **print preparation**: orientation scoring
    for FDM and resin, pre-oriented STLs, [PRINTING.md](PRINTING.md).
12. **Owner's guides** in English and Dutch (Markdown + PDF), in plain language.

## Re-filming tips (for a better scan)

- Keep the brace completely still for the whole video.
- Send videos as WhatsApp *Document* (full resolution) or by cable.
- One slow full circle at two heights, tape measure in view.
- A few close-ups of the strip's edge next to a ruler would settle the thickness.
