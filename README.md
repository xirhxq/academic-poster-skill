# Academic Poster Skill

A domain-agnostic agent skill and print-prepress QA toolkit for designing, plotting, auditing, and iteratively polishing publication-grade A0/A1 academic conference posters from any research paper or dataset.

## What It Provides

- **Paper-Driven Layout Methodology (`SKILL.md` + `references/`)**: Helps select among five cross-disciplinary layout archetypes (Vertical Narrative Bands, Classic 2/3-Column, Visual-Anchor Hero, Comparative Dual-Track, Theory-to-Empirical Flow) while enforcing unattended reading clarity, proximity co-location, and zero filler voids.
- **1:1 Vector Plotting & Asset Hygiene**: Enforces aspect-matched `pgfplots` / vector construction (`~1.00x` embedding), unified semantic encoding, clean 3D occlusion layering, and high-res media extraction.
- **Automated Print Gate & Pixel QA (`scripts/audit_poster_pdf.py`)**: Verifies exact A0/A1 page size, zero missing glyphs or Overfull boxes, 100% embedded subset fonts (`0` Type-3), parentheses discipline, SHA-256 checksums, and automatically cuts zoomed horizontal strips for mandatory pixel-level visual inspection.
- **Cross-Platform XeLaTeX Starter (`assets/templates/a0_academic_starter.tex`)**: A domain-neutral A0 portrait skeleton preconfigured with TeX Live open-source fonts (`Fira Sans` + `Fira Math` + `STIX Two Math`).

## Install

Copy this skill into your global skills directory:

```bash
mkdir -p ~/.agents/skills/academic-poster
cp -R . ~/.agents/skills/academic-poster/
```

Install optional Python dependencies for image/crop QA and MATLAB `.fig` extraction:

```bash
pip install -r requirements.txt
```

Note: `audit_poster_pdf.py` uses `poppler` CLI tools (`pdfinfo`, `pdffonts`, `pdftotext`, `pdftoppm`) and `xelatex` when compiling LaTeX posters.

## Quick Usage

Audit any compiled A0 poster and generate zoomed visual QA strips:

```bash
python3 scripts/audit_poster_pdf.py \
  --pdf path/to/poster.pdf \
  --log path/to/poster.log \
  --expected-size A0-portrait \
  --out-dir path/to/qa \
  --check-parens
```

Extract high-resolution images from a presentation deck:

```bash
python3 scripts/extract_pptx_media.py \
  --pptx path/to/slides.pptx \
  --out-dir path/to/extracted_media \
  --min-px 500
```

Extract 2D/3D numerical series and camera views from a MATLAB v5 `.fig`:

```bash
python3 scripts/extract_matlab_fig.py \
  --fig path/to/figure.fig \
  --out-dir path/to/extracted_data
```

## License

MIT
