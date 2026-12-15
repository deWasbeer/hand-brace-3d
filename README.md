# Hand brace: 3D model from phone videos

A 3D-printable model of a hand-made silver hand brace, rebuilt from 11 short
phone videos (WhatsApp, 848×478) of the brace lying on a tarp next to a tape
measure. The goal is to 3D-print copies and try alterations before changing
the real brace.

![Final model](output/brace_render.png)

**Print file:** [`output/brace.stl`](output/brace.stl): 91 × 45 × 45 mm,
watertight, strip 5.5 × 1.6 mm.

---

## What the brace is

From the videos (the unpainted silver video shows the rivets clearly), the brace is
**three flat silver strips running between two rivets**, with short tails past each rivet:

| strip | what it does |
|---|---|
| front strip (lower loop) | wavy, roughly kidney-shaped loop that rests on the table and climbs up to both rivets |
| middle strip | wavy S-shaped strip between the rivets, shared by both loops |
| top strip (upper loop) | leans over the lower loop, with a rounded end that turns back past the right rivet |
| tails | ~10 mm past the left rivet (continuing the front strip; the silver video shows screw holes there) and a ~5 mm tab at the right rivet |

The rivets are about **61 mm apart** and sit **15–20 mm above the table**,
not at table level. The strips are hand-bent, so nothing is symmetric.

## How the model was made

The approach got better in steps; every step was checked against the video.

| version | method | result |
|---|---|---|
| — | Apple Object Capture (RealityKit photogrammetry) | failed: rebuilt the tarp, the thin strip is just a bump ([image](docs/apple_object_capture_result.png)) |
| v1 | measured from one top-down frame + tape, parametric model | right idea, wrong sizes |
| v2 | COLMAP camera tracking + silhouette carving ("visual hull"), parametric model fitted to it | sizes closer, but projected back onto the video the **shape is clearly wrong** ([image](docs/v2_parametric_on_video.jpg)) |
| v3 | **free-form 3D curves fitted directly to the brace outline in 30 tracked frames** | matches the video to ~1.3 px, including frames the fit never saw ([image](docs/curve_fit_on_video.jpg)) |
| v4 (current) | v3 + strip tails, rivets, measured strip width, smooth blended joints | final ([joints](docs/rivet_joints.png), [check on video](output/fit_check_on_video.jpg)) |

### Pipeline (v3/v4)

1. **Frames:** `tools/extract_frames.swift` pulls 8 frames/s from each video.
2. **Camera tracking:** `tools/sfm.sh` runs COLMAP (CPU, exhaustive matching) per video.
   All frames registered in every video (reprojection error < 1 px), helped by the
   tarp's ripstop texture.
3. **Scale:** `tools/tape_scale.py` casts two tape-measure marks onto the floor plane.
   Two independent frames agree within 0.1–0.2 % (video 5: 33.9 mm per COLMAP unit).
4. **Brace outline:** white paint on a dark tarp, so a brightness threshold gives
   the brace in each frame (`tools/carve.py: brace_mask`).
5. **Shape:** `tools/curve_fit.py`: three Catmull-Rom splines (9 control points each)
   between two free rivet points, plus two tail splines. Fitted by least squares
   so every curve point lands on the brace and every brace pixel is near a curve,
   with a bending penalty. Starting shape and topology read off the frames by eye.
6. **Solid:** `tools/smooth_brace.py` sweeps a rounded-rectangle band along each
   curve as a signed distance field, adds domed rivets, joins everything with a
   1.5 mm smooth blend (so joints flow instead of stepping) and extracts the
   surface with marching cubes.
7. **Check:** `tools/overlay.py` projects the solid back onto the real frames.

> The brace was **moved partway through some videos**. Only still stretches of
> frames are used (video 5: frames 0–59).

### Strip width and thickness

- **Width 5.5 mm**, measured: the strip's brightness profile across hundreds of
  points where the band faces the camera, measured at half its peak brightness
  above the background (`tools/measure_strip_fwhm.py`: median 5.4 mm, middle half 4.6–6.1 mm).
- **Thickness 1.6 mm**, *inferred*: edge-on, the strip spans only 4–5 pixels, below
  what these compressed videos resolve. 1.6 mm is where the silhouette-overlap
  search (`tools/measure_strip.py`) puts the thickness for a 5.5 mm width.
- The paint layer adds a little to both. **Measuring the real strip with calipers
  would beat both numbers.**

### What is not certain

- **The unpainted silver video shows a different shape.** Placing the video-5 brace
  into it, rigidly or with the upper loop pivoted about the rivet axis, doesn't fit
  (≥ 4 px vs 1.3 px), and a free-form refit from there didn't converge
  (`tools/align_pivot.py`). Most likely the soft silver was bent between filming
  sessions. **This model follows video 5 (the painted brace, its current state).**
- Small dents and twists below ~1 mm aren't captured.

## Files

| file | what |
|---|---|
| `output/brace.stl` | **main model**: as measured, strip 5.5 × 1.6 mm |
| `output/brace_print_2.2mm.stl` | same shape, strip 2.2 mm thick (stiffer print) |
| `output/variant_upper_loop_-15deg.stl`, `..._15deg.stl` | upper loop turned ±15° about the rivet axis, for fit testing |
| `output/brace_v3_curves.npz` | fitted centrelines (rivets `R`, strip control points `C`, tails `T`, in mm) |
| `output/brace_render.png`, `output/fit_check_on_video.jpg` | render and video check |
| `output/history/` | earlier versions (v1, v2, raw carved scan) |
| `tools/` | all scripts |
| `docs/` | images used in this README |

## Making alterations

```bash
# thicker / wider strip
python tools/smooth_brace.py output/brace_v3_curves.npz my_brace.stl --width 6 --thick 2.0
# upper loop more open (+) or closed (-), degrees about the rivet axis
python tools/smooth_brace.py output/brace_v3_curves.npz my_brace.stl --loopB-angle 10
# softer or sharper joints
python tools/smooth_brace.py output/brace_v3_curves.npz my_brace.stl --blend 2.5
```

For shape changes, edit the control points in `brace_v3_curves.npz` (numpy) or
load the STL in CAD.

### Printing

The model doesn't lie flat, so print it with supports (tree supports work well).
For something worn on the hand, PETG, nylon or TPU are better than PLA; with
PLA, use the 2.2 mm version.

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



```bash
python3 -m venv venv && ./venv/bin/pip install -r requirements.txt
brew install colmap                     # macOS; COLMAP 4.x
swift tools/extract_frames.swift videos frames 8     # then split frames per video into <dir>/images
tools/sfm.sh <video_dir>                             # camera tracking
python tools/tape_scale.py <video_dir> <frame.jpg> u1 v1 u2 v2 <mm>   # scale from two tape marks
python tools/curve_fit.py <video_dir> 0:60 <mm_per_unit> init.npz curves.npz
python tools/smooth_brace.py curves.npz brace.stl
```

Earlier stages: `tools/carve.py` (visual hull), `tools/fit_model.py` +
`tools/brace_model.py` (parametric v2), `tools/photogrammetry.swift` (Apple Object Capture).

## Re-filming tips (for a better scan)

- Keep the brace completely still for the whole video.
- Send videos as WhatsApp *Document* (full resolution) or by cable.
- One slow full circle at two heights, tape measure in view.
- A few close-ups of the strip's edge next to a ruler would settle the thickness.
