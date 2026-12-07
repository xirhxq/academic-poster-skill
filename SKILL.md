---
name: academic-poster
description: >-
  Design, lay out, vector-plot, audit, and iteratively refine publication-grade
  A0/A1 academic conference posters for any research discipline. Use when creating
  a conference poster from a paper or data, converting slides into a print poster,
  re-plotting figures at 1:1 print scale, or auditing poster typography, visual
  balance, and PDF print readiness.
---

# Academic Poster Methodology

Create print-ready, self-sufficient academic posters tailored to each paper's actual contribution structure rather than forcing every discipline into one fixed box template.

## Five-Phase Workflow

### Phase 0 — Context, Audience & Boundary Intake
Determine these constraints before writing any layout code:
1. **Viewing mode**: Distinguish **unattended viewing** (reader stands alone before the poster; requires self-contained prose paragraphs, explicit symbol definitions, and zero cryptic fragments) from **attended presentation** (compact synthesis with visual anchors supporting live talk).
2. **Physical canvas**: Confirm paper size and orientation (`A0-portrait` 841x1189 mm, `A0-landscape`, `A1`, or venue specs) plus 13–15 mm print-safe outer margins.
3. **Institutional branding**: Add a macro switch (`\ShowPartnerLogo=0` by default) for every partner or lab logo unless explicitly authorized.
4. **Source & asset inventory**: Locate the manuscript PDF/TeX source, exact numerical tables, vector figure sources (`.fig`, `.svg`, CSV/data), and highest-resolution unannotated photographs.

**Completion gate**: Viewing mode, physical dimensions, logo switches, and raw asset paths are all explicitly accounted for before layout begins.

### Phase 1 — Paper-Driven Storyline & Archetype Selection
Choose the narrative skeleton that fits the paper's logic instead of imposing a single rigid template. Consult [layout-and-composition.md](references/layout-and-composition.md) for the five cross-disciplinary archetypes:
1. **Vertical Narrative Bands** — linear Problem → Method Architecture → Validation → Conclusion flow.
2. **Classic 2/3-Column Academic** — balanced parallel tracks for general ML, theory, or systems papers.
3. **Visual-Anchor / Hero-Center** — central high-impact system diagram, theorem pipeline, or large result gallery flanked by derivations and ablations.
4. **Comparative Dual-Track** — mirrored A-vs-B architecture when validating one unified formulation across two regimes, scales, or benchmarks.
5. **Theory-to-Empirical Flow** — formal setup, assumptions, and theorem proof chain leading into targeted ablations.

Apply three structural rules across every archetype:
- **Proximity co-location**: Place apparatus, dataset samples, or task stimuli inside or adjacent to the empirical results column rather than detaching them into distant blocks; keep schematic diagrams beside the prose that defines their symbols.
- **Parallel prototyping on forks**: When two valid structural layouts or density trade-offs compete (e.g., compact introduction vs. contribution callout card), render A/B or 2x2 prototypes side by side so decisions rest on visual evidence.
- **Academic integrity**: Keep sequential figure and table numbers (`Fig. 1..N`, `Table I..M`) with zero gaps, ensure every bibliography item `[k]` is cited in body prose, and state empirical scope, sample size, and failure boundaries candidly.

**Completion gate**: One primary archetype is mapped to exact paper claims, equations, figures, and tables with verified sequential numbering.

### Phase 2 — 1:1 Print-Scale Figures & Visual Grammar
Construct standalone plots directly at the physical aspect ratio of their target frame so labels remain crisp at ~`1.00x` embedding scale. See [figure-and-vector-craft.md](references/figure-and-vector-craft.md) for exact dimensioning rules and pitfalls.
- **Pure vector priority**: Re-plot 2D/3D curves from exact data using uniform font family and tick scale (`12–14 pt` at 1:1 A0 scale) rather than pasting downscaled screenshots. Use [extract_matlab_fig.py](scripts/extract_matlab_fig.py) when MATLAB `.fig` sources are available.
- **Unified visual grammar**: Enforce one consistent color palette, dash pattern, marker shape, and legend vocabulary across every plot, diagram, diagram arrow, and summary table.
- **Spatial clarity in 3D**: Use back-face box grids (`3d box=background`) to prevent foreground vertical bars from slicing through plotted curves; layer front/back crossings with subtle white halos when drawing 3D schematics.
- **High-resolution photo sourcing**: Prefer clean official product images or uncropped slides media via [extract_pptx_media.py](scripts/extract_pptx_media.py); verify clarity at actual print size and keep low-resolution photos in compact frames matching their pixel budget.

**Completion gate**: Every vector plot matches its target frame aspect ratio within 10% and shares identical typography and encoding across the entire poster.

### Phase 3 — Spatial Fill Balance & Micro-Typography
Achieve >= 80% active visual fill across **every outer section box and every inner sub-card, quadrant, and footer** ("size containers from real content outward, never leave blank lower halves"):
- Size every box, sub-card, and footer around its real content height with uniform `6–10 mm` internal margins and matching adjacent column bottoms. Whenever a box or sub-card shows `> 15 mm` or `> 20%` dead lower whitespace, fix it without filler prose using three ordered remedies: (1) tighten the box height and give freed height to 1:1 figures or tables, (2) replace vague 2-line blurbs with concrete technical checklists or exact metrics, or (3) harmonize type sizes across sibling columns.
- Remove non-mathematical parenthetical clutter from prose, captions, table headers, and axis labels (write `Time, s` instead of `Time (s)`; reserve parentheses for mathematical function calls).
- Wrap short inline equations and multi-part expressions in `\mbox{...}` so symbols and signs never split across lines, eliminate trailing single-word orphan lines, and apply full-row shading cleanly in tables.
- Detailed typography ladders (A0/A1 font sizes) and LaTeX table traps live in [layout-and-composition.md](references/layout-and-composition.md).

**Completion gate**: Every box and inner sub-card meets >= 80% fill with <= 15 mm lower whitespace, adjacent columns align within ~3 mm at their bottoms, zero trailing orphan words remain, and prose/captions/axes contain zero non-math parentheses.

### Phase 4 — Automated Print Gate, Multi-Angle Review & Mandatory Pixel QA
Exit code `0` from LaTeX proves compilation only—never visual quality. Every finished poster must pass both automated checks and mandatory pixel inspection using [audit_poster_pdf.py](scripts/audit_poster_pdf.py) and [review-and-print-qa.md](references/review-and-print-qa.md):
1. Compile twice with `xelatex -halt-on-error` so TikZ `remember picture, overlay` coordinates settle.
2. Run the automated audit script:
   ```bash
   python3 scripts/audit_poster_pdf.py \
     --pdf path/to/poster.pdf \
     --log path/to/poster.log \
     --expected-size A0-portrait \
     --out-dir path/to/qa \
     --check-parens
   ```
   Hard pass requirements: single page matching target paper dimensions, `0` missing characters, `0` Overfull hboxes, 100% embedded subset fonts, `0` Type-3 bitmap fonts, and non-math parentheses resolved.
3. **Mandatory pixel inspection**: Visually inspect the rendered full preview AND every zoomed horizontal strip PNG produced by `audit_poster_pdf.py`. Treat any `> 15 mm` or `> 20%` blank void inside an outer section, footer, or inner sub-card—as well as edge touches, cramped bridge gaps, colliding labels, or blurry figures—as a **hard pixel-QA failure** requiring another polish pass.
4. **Four-angle critique loop**: Re-examine the rendered image sequentially as (a) Visual Designer, (b) Domain Reviewer verifying equations/units/claims against source data, (c) Unattended Conference Reader at 1.5 m distance, and (d) Print/Prepress Auditor. Fix every discovered defect and re-audit until spotless.
5. **Sequential archiving**: Store numbered iteration previews (e.g., `all-versions-png/01_v1_initial.png`, `02_v2_polished.png`) with SHA-256 checksums without overwriting prior milestones.

**Completion gate**: Automated audit exits `0`, every horizontal QA strip has been visually verified spotless after the final edit, and final PDF + PNG + SHA-256 are recorded.

## Bundled Starter & Utilities

- Starter skeleton: [a0_academic_starter.tex](assets/templates/a0_academic_starter.tex) — cross-platform XeLaTeX/TikZ A0 starter using open-source fonts (`Fira Sans` + `Fira Math`), customizable color tokens, safe margins, and logo toggle.
- Print gate & QA cropper: [audit_poster_pdf.py](scripts/audit_poster_pdf.py)
- Slide media extractor: [extract_pptx_media.py](scripts/extract_pptx_media.py)
- MATLAB `.fig` extractor: [extract_matlab_fig.py](scripts/extract_matlab_fig.py)
