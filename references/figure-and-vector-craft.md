# Figures, 1:1 Vector Plotting & Visual Grammar

Poster figures suffer when square journal plots are dropped into wide rectangles (`0.6x` scaling shrinks axis numbers below `8 pt`), or when pasted bitmaps clash in font and color with the poster text. Follow this pipeline to keep every graphic crisp and cohesive.

---

## 1. The 1:1 Print-Scale Principle

When generating a standalone plot PDF (`tikz` / `pgfplots` / `matplotlib`) to fit inside a poster frame of interior size `W_frame x H_frame` (in mm):
1. Construct the standalone figure canvas directly at `W_plot ≈ 0.96 * W_frame` and `H_plot ≈ 0.96 * H_frame` (leaving space for the sub-label at the bottom of the frame).
2. Embed with `\includegraphics[width=..., height=..., keepaspectratio]{...}` where the scale factor lands between **`0.95x` and `1.05x`**.
3. Use the exact same sans-serif font family and weights (`12.5–14.0 pt` tick labels, `13.5–14.5 pt` axis labels) across every plot on the poster.

### Turning Multi-Panel Stacked Plots into Hero Wide Frames
- A tall `3x1` stacked subplot (`E / N / U` or `X / Y / Z`) fits poorly inside a shallow, wide horizontal span (`360 x 95 mm`).
- When space is wide and shallow, re-plot the exact underlying data as a **`1x3` horizontal row** (`Panel 1 | Panel 2 | Panel 3`) sharing y-limits and y-axis title on the left panel where appropriate, or using generous `12–15 mm` horizontal gutters when axes carry independent scales.
- Never extrapolate or fabricate points: re-plot solely from original `.mat`, `.fig`, CSV, or exact verified table measurements.

---

## 2. Unified Visual Encoding Across the Entire Poster

Define semantic color and line roles once in the preamble and keep them invariant across prose highlights, architecture diagrams, 2D curves, 3D trajectories, and summary tables:
- **Primary Proposed Method**: Saturated warm accent (e.g., Crimson `#BA2B2B` or Terracotta `#C2410C`), thick **dashed** curve (`dash pattern=on 5.2pt off 2.4pt`) when overlaid against a solid baseline so monochrome/colorblind readers can always tell them apart.
- **Primary Baseline**: Deep cool accent (e.g., Cobalt Blue `#1752A4` or Slate Indigo `#32366E`), **solid** curve.
- **Grid & Axis Lines**: Light neutral cool grid (`#DCE5EF`, `0.55 pt`), medium slate spines (`#556477`, `0.95 pt`), crisp pure white plot background (`fill=white`).
- **Legends**: Use one clean floating white-boxed legend or a section-level shared legend bar; verify it never obscures curves or start/end markers.

---

## 3. Spatial & 3D Schematic Discipline

### Parametric 3D Trajectories (`pgfplots`)
- Use **`3d box=background`** instead of `complete` so foreground box edges never bisect plotted lines or look like chart bars.
- Match the camera `(azimuth, elevation)` to clearly reveal separation along the key axis; avoid flat pancake views (`el < 5 deg`) unless perspective demands it.
- Represent start points with crisp filled circles, targets with high-contrast vector stars/markers, and unguided/cutoff terminal extrapolations with fine dotted lines (`densely dotted`).
- Disable comma thousands separators (`/pgf/number format/1000 sep={}`) and set `/pgf/number format/fixed` so small decimals (e.g., `0.005`) do not silently round to `0.01`.

### 3D Concept Diagrams (TikZ)
- Never imitate a 3D helix or crossing manifold with a flat 2D sine wave drawn blindly on top of an axis line.
- Instead, partition parametric points into **back-half (`depth < 0`)** and **front-half (`depth >= 0`)** segments:
  1. Draw back-half segments in lighter opacity behind the center axis.
  2. Draw the center reference axis/chord cleanly.
  3. Draw front-half segments with a **white halo stroke** (`line width = 2.0–2.4 mm`) underneath the crisp foreground curve so depth ordering reads unmistakably.

---

## 4. Extracting & Sourcing High-Quality Assets

- **MATLAB `.fig` files**: Use `scripts/extract_matlab_fig.py` to recover floating-point X/Y/Z arrays, exact limits, tick marks, and camera views directly from MATLAB v5 `.fig` binaries.
- **Uncompressed slide media**: Authors frequently store clean unannotated renders or original photographs inside presentation decks while leaving only low-res screenshots in the LaTeX tree. Run `scripts/extract_pptx_media.py --pptx deck.pptx --keyword "..." --min-px 400 --out-dir ...` to recover raw original images.
- **Pixel budget discipline**: Visually inspect every raster image via an image viewer before layout. Tight-crop excessive white borders cleanly with Pillow (preserving wingtips, legs, antennas, and labels); never stretch a `< 250 px` thumbnail into a giant `100 mm` hero frame.
- **Official studio hardware photos**: Replace cluttered lab-bench screenshots or tiny illegible callout text with clean studio photographs on solid white when representing physical hardware setups.
