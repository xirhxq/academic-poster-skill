# Layout Selection, Typography Scale & Micro-Typography

This reference guides structure selection, font sizing, spatial balance, and typographic polish for arbitrary academic disciplines.

---

## 1. Selecting a Layout Archetype

Match the poster grid to the paper's intellectual flow rather than forcing unrelated work into one fixed scaffold:

| Archetype | Structure | Best Suited For | Key Advantage |
| :--- | :--- | :--- | :--- |
| **1. Vertical Narrative Bands** | 3–4 full-width horizontal bands stacked top-to-bottom (`1. Motivation -> 2. Method -> 3. Results -> 4. Conclusions`) | Systems, robotics, control, algorithms with one overarching architecture feeding into experiments | Natural top-to-bottom conference reading flow; wide span for end-to-end pipeline diagrams |
| **2. Classic 2/3-Column Academic** | Traditional equal-width columns flowing top-to-bottom per column | Empirical ML, NLP, HCI, biomedical studies with modular background, method, datasets, ablations | Very flexible block sizing; easy side-by-side comparison across wide tables |
| **3. Visual-Anchor / Hero-Center** | Large central architecture diagram, dataset showcase, or theorem chain surrounded by compact framing boxes | Vision, graphics, hardware systems, complex multi-stage models | Captures attention from 3–4 meters away in crowded poster halls |
| **4. Comparative Dual-Track** | Single shared top front end splitting cleanly into mirrored Left Track vs. Right Track across method and results | Papers validating one core idea across two distinct domains, benchmarks, baselines, or physical regimes | Makes invariance and structural parallels immediately obvious at a glance |
| **5. Theory-to-Empirical Flow** | Top/left formal problem statement, assumptions, and derivation chain; bottom/right targeted proofs-of-concept and ablations | Applied math, optimization, theoretical CS, guarantees-driven learning papers | Respects derivation continuity without breaking proofs across arbitrary columns |

### Proximity Co-Location Principles
- Place hardware rigs, dataset examples, participant setups, or stimulus snapshots **inside the top or side of the Experiments section**, directly paired with the curves/tables they produced.
- Place schematic figures directly beside the paragraph that introduces their symbols so readers never scan across the poster to decode notation.

---

## 2. Print-Scale Typography Ladder

For an **A0 Portrait** (`841 x 1189 mm`) poster viewed at `1.0–2.0 m` distance:

| Element | Recommended Size | Line Leading | Notes |
| :--- | :--- | :--- | :--- |
| Conference / Venue Metadata | `22–25 pt` | `25–28 pt` | High contrast light/muted accent on header banner |
| Poster Main Title | `60–68 pt` Bold | `65–72 pt` | Maximum 2–3 crisp lines across full printable width |
| Authors & Affiliations | `30–33 pt` / `19–21 pt` | `34 / 23 pt` | Superscripts clean; keep corresponding note concise |
| Section Banner Headers | `31–34 pt` Bold | `33–36 pt` | Consistent solid bar height (`17–19 mm`) |
| Unattended Intro / Body Prose | `23–27 pt` Regular | `28–33 pt` | Full grammatical academic sentences |
| Dense Method / Math Explanations | `21–24 pt` Regular | `26–29 pt` | Equal font size across sibling method columns |
| Sub-Section Titles | `24–26 pt` Bold | `26–28 pt` | Distinct dark accent hue aligned to track |
| Tables (Headers & Data) | `20–23 pt` | `23–26 pt` | Bold best result; inline colored deltas without parens |
| Figure Sub-Labels & Captions | `16.5–18.5 pt` | `19–21 pt` | Crisp sentence-case academic captions |
| Plot Ticks & Axis Titles (1:1) | `12.5–14 pt` | `14–16 pt` | Designed at 1:1 physical mm so effective scale stays `~1.00x` |
| References & Footnotes | `18.5–21 pt` | `22–29 pt` | Compact single-line entries where possible |

*Scaling note for **A1** (`594 x 841 mm`)*: scale linear coordinates by `~0.707` or reduce nominal type sizes by ~20–25% (`17–21 pt` body) while holding minimum plot tick legibility above `10 pt` at 1:1 print scale.

---

## 3. Unattended vs. Attended Density Rules

- **Unattended mode** (no presenter beside the board): Write full self-contained academic prose paragraphs that explain **motivation -> gap -> mechanism -> exact empirical setup -> quantitative outcome -> scope/limitations**. Never rely on telegraphic bullet fragments or unintroduced shorthand abbreviations.
- **Attended mode** (live walkthrough): Trim body prose by 30–40%, replace narrative bridges with concise structured callouts (`Core Idea`, `Key Finding`), and let enlarged figures carry the main explanation.

---

## 4. Inside-Out Box Sizing (`>= 80%` Fill Rule)

Size **every outer section box AND every inner sub-card, quadrant, or footer from its real content outward** rather than drawing oversized rectangles and hoping text fills them:

1. **Eliminate half-empty containers (`> 15 mm` / `> 20%` void = hard fail)**: Whenever an outer section, footer, or inner sub-card has blank space below text, apply in priority order: (a) shrink the container height and reallocate saved mm to 1:1 figures or tables, (b) expand terse 2-line blurbs into concrete checkable technical criteria or verified empirical bounds (zero fluff), or (c) harmonize sibling font sizes (`21–26 pt`) across left/right columns.
2. **Center moats inside wide flow cards**: When a flowchart card spans half the poster width, avoid placing a short left title and short right equation separated by blank whitespace; instead use a balanced two-row layout (title + spec subtitle above, full-width centered output pill below).
3. **Cramped bridge gaps**: Reserve `10–14 mm` below prominent full-width interface bars before branching arrows split downward, preventing `+ state` labels from squishing.
4. **Border kisses & ragged sibling bottoms**: Leave `6–10 mm` bottom padding inside every white container and `13–15 mm` outer page safety margin. Align sibling columns (`Left` vs `Right`, `Conclusions` vs `References`) to matching bottom coordinates within `~3 mm`.

---

## 5. Micro-Typography & LaTeX Table Discipline

- **Eliminate non-math parentheses**: Replace `Time (s)` with `Time, s`; `Fig. (1)` or `(a)` with `Fig. 1`, `a.`; inline commentary `(mean ± std)` with natural clauses separated by commas or em-dashes; delta tags `(+114%)` with clean offset tags `+114%`. Reserve `(...)` strictly for mathematical function evaluation like `f(x)`, `\sat{...}{0}{1}`, `\operatorname{atan2}(y,x)`.
- **Unbreakable inline math & no orphans**: Wrap compact inline definitions and vectors (`\mbox{$q_1 = ...$}`, `\mbox{$\mathbf{u} = [...]$}`) so relational operators never leave dangling hyphens at line ends; adjust phrasing by 1–2 words to remove isolated 1-word final lines.
- **`colortbl` + `p{}` trap in LaTeX**: Never use `\textcolor{...}` inside a `\tabularx` `p{...}` column directly after vertical mode—`colortbl` inserts color specials that push cell text onto a second line. Use `l` columns with explicit `@{\hspace{...}}` spacing or wrap in `{ \color{...} ... }`.
- **Table polish**: Use clean zero-gap rules (`\aboverulesep=0pt`, `\belowrulesep=0pt`) with generous `\arraystretch` (`1.22–1.30`) and subtle alternating full-row tinting (`WashSlate` header, pale accent tint on winning/proposed method rows).
