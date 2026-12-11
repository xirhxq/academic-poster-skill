# Multi-Angle Review & Automated Print QA

Compilation success (`xelatex` returning exit code `0`) only confirms valid syntax. Visual layout defects—border touches, over-tight gaps, broken inline math, subtle overlapping labels, and clipped plots—only show up when inspecting high-resolution rendered crops.

---

## 1. Automated Prepress Audit (`scripts/audit_poster_pdf.py`)

Run after every major edit and **mandatory** before delivery:

```bash
python3 scripts/audit_poster_pdf.py \
  --pdf output/Poster_A0.pdf \
  --log src/Poster_A0.log \
  --expected-size A0-portrait \
  --out-dir scratch/qa-v1 \
  --check-parens \
  --strict-whitespace
```

### Hard Pass Requirements
1. **Exact geometry**: `Pages: 1` and physical trim matches target (`2383.94 x 3370.39 pts` for A0 portrait within `+-2 pts`).
2. **Clean compiler log**: Zero `Missing character` warnings (verify math glyphs like `\mathbb{R}`, `\top`, bold Greek, minus signs exist in selected math font) and zero `Overfull \hbox` / `Overfull \vbox` overflows.
3. **Prepress font hygiene**: `pdffonts` reports `yes` embedded + subset + unicode on 100% of fonts, and **zero `Type 3` bitmap fonts**.
4. **Parentheses discipline**: Output of `--check-parens` contains only mathematical function arguments (`f(x)`, `max(a,b)`, `sat(...)`, vector indexing) and **zero** prose, caption, table-header, or axis-unit parentheses.
5. **Zero-Void whitespace gate**: Automated interior whitespace scan reports overall interior active coverage (`>= 88–90%` visual density at box level) and zero contiguous blank bands exceeding `--max-blank-band-mm` (default `12.0 mm`; polish target `<= 10 mm`) across full-width, left-half, and right-half interior slices; `--strict-whitespace` returns non-zero if any band fails.
6. **Reproducible fingerprint**: SHA-256 checksum recorded alongside the version preview.

---

## 2. Mandatory Pixel-Level Visual Inspection

`audit_poster_pdf.py` automatically outputs:
- `full_preview.png` (max `2500 px`, suitable for overview archive)
- `strip_01.png` ... `strip_04.png` (overlapping horizontal bands at crisp legible zoom)

Inspect **every single image** directly (never guess from code coordinates). Any **empty lower region `> 10 mm` inside any outer section, column, footer, table region, or inner sub-card**—as well as AI-style `|` / `·` separator chains, per-word pill clutter, or small plots floating inside oversized frames—is a **hard pixel-QA failure** on par with overlapping labels:
- **Strip 1 (Header + Section 1)**: Title balance, clean natural metadata without `|` / `·` pipe chains, venue/logo spacing, intro bottom alignment vs. right visual/contribution block (`6–9 mm` bottom pad, sibling columns within `<= 3 mm`).
- **Strip 2 (Method & Theory)**: Interface arrows unobstructed? Spacing below full-width bridges generous (`10–14 mm`)? Side-by-side method columns equal in baseline height and font scale (`>= 88–90%` fill, `<= 10 mm` bottom void)? Zero broken inline math, ad-hoc abbreviations, or dangling orphan words? Plot ticks crisp (`13.5–15.5 pt`) and unclipped?
- **Strip 3 (Experiments & Tables)**: Results height meets or exceeds Method/Equation height? Every plot fills `>= 92%` of its frame at `1:1` aspect ratio with no overlapping legends? Table row shading seamless (`X` column spans 100% width, full-row tinting rather than per-word pills) with zero dead white rectangles underneath?
- **Strip 4 (Bottom Tables + Conclusions & References)**: Bottom boundary clearance at least `13–15 mm` above physical paper edge? Footer container sized tightly around its content (`6–9 mm` bottom pad, zero dead bottom half)? Left conclusions and right references (with full titles) ending level within `<= 3 mm`?

Fix **all** visual defects found in Round 1, recompile twice, re-run `audit_poster_pdf.py`, and re-inspect before declaring done. At least **two complete render-and-inspect cycles** are expected for non-trivial posters.

---

## 3. Four-Perspective Critique Rubric

Walk through the poster once per lens after layout settles:
1. **Visual & Composition Designer**: Scan from afar (`full_preview.png`). Are the visual hierarchy, section colors, alignment axes, and whitespace distribution rhythmic and free of dead voids or crowded pinch points?
2. **Domain & Technical Reviewer**: Cross-check every equation, sign, coordinate handedness (right-handed axes in 3D drawings), symbol definition, unit, table entry, and claimed percentage against the source manuscript. Verify all claims explicitly note experimental scope and assumptions.
3. **Unattended Conference Reader**: Read straight from Section 1 to Section 4 without any author present. Can an intelligent researcher outside your immediate sub-field follow the problem, shared interface, mechanism, and takeaways cleanly without undefined abbreviations (`OLS`, unexplained acronyms)?
4. **Print & Typography QA**: Inspect the 4 zoomed strips for font consistency, minus-sign stroke matching, figure-to-text numbering (`Fig. 1..N`), citation completeness (no uncited bibliography entries `[k]`), and print margin clearance.

---

## 4. Common XeLaTeX / TikZ / pgfplots Traps

- **Double-compile for `remember picture, overlay`**: A single `xelatex` pass shifts coordinates or leaves overlays misaligned; always run twice cleanly (`-halt-on-error -interaction=nonstopmode`).
- **Blank lines inside `\begin{axis}[...]`**: Empty lines inside a `pgfplots` option bracket trigger `\par` errors that hang batch TeX without `-halt-on-error`. Always pass `-halt-on-error` and strip empty option lines.
- **Weight mismatch on minus signs**: Sans-serif math fonts sometimes render thin hyphens beside bold colored percentage highlights (`-84.0%`). Define a stroke-matched `\MedMinus` rule macro for colored metric deltas.
- **No external network leaks or destructive edits**: Keep historical poster versions (`v1`, `v2`, ...) intact and append numbered `01_...`, `02_...` PNGs to `all-versions-png/` so design regressions remain reversible.
