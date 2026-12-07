#!/usr/bin/env python3
"""
Automated prepress & pixel-QA audit gate for academic poster PDFs.

Checks:
  1. Single-page PDF and exact trim dimensions (A0/A1 portrait/landscape or WxH pts).
  2. Embedded subset fonts and zero Type-3 bitmap fonts (via pdffonts).
  3. Zero missing glyphs and zero Overfull boxes in XeLaTeX/LaTeX .log (if provided).
  4. Optional parentheses scan in extracted text (pdftotext --check-parens).
  5. SHA-256 fingerprint and automated rendering of full preview + high-res QA strips.

Exit code 0 indicates all hard prepress gates passed; non-zero flags failures.
"""
import argparse
import hashlib
import os
import re
import subprocess
import sys
from PIL import Image

PRESET_SIZES_PTS = {
    "A0-portrait":  (2383.94, 3370.39),
    "A0-landscape": (3370.39, 2383.94),
    "A1-portrait":  (1683.78, 2383.94),
    "A1-landscape": (2383.94, 1683.78),
}


def run_cmd(cmd):
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return res.returncode, res.stdout.decode("utf-8", "ignore"), res.stderr.decode("utf-8", "ignore")


def parse_expected_size(spec):
    if not spec:
        return None
    if spec in PRESET_SIZES_PTS:
        return PRESET_SIZES_PTS[spec]
    m = re.match(r"^\s*([0-9.]+)\s*[xX]\s*([0-9.]+)\s*$", spec)
    if m:
        return float(m.group(1)), float(m.group(2))
    raise ValueError(f"Unsupported --expected-size '{spec}'. Use {list(PRESET_SIZES_PTS)} or WxH pts.")


def main():
    ap = argparse.ArgumentParser(description="Prepress audit and visual-QA strip renderer for academic posters.")
    ap.add_argument("--pdf", required=True, help="Path to compiled poster PDF.")
    ap.add_argument("--log", default=None, help="Optional XeLaTeX/LaTeX .log file to inspect for missing glyphs and overflows.")
    ap.add_argument("--expected-size", default="A0-portrait", help="A0-portrait, A0-landscape, A1-portrait, A1-landscape, WxH, or 'none'.")
    ap.add_argument("--out-dir", required=True, help="Directory to save full_preview.png and strip_XX.png crops.")
    ap.add_argument("--dpi", type=int, default=90, help="Rasterization DPI via pdftoppm (default: 90).")
    ap.add_argument("--strips", type=int, default=4, help="Number of overlapping horizontal QA strips to render (default: 4).")
    ap.add_argument("--max-preview-px", type=int, default=2500, help="Max dimension for full_preview.png (default: 2500).")
    ap.add_argument("--check-parens", action="store_true", help="Print all (...) matches in extracted PDF text for manual non-math audit.")
    args = ap.parse_args()

    if not os.path.isfile(args.pdf):
        print(f"ERROR: PDF not found: {args.pdf}", file=sys.stderr)
        return 2

    os.makedirs(args.out_dir, exist_ok=True)
    failures = []

    # 1. SHA-256 & File Size
    with open(args.pdf, "rb") as f:
        data = f.read()
    sha256 = hashlib.sha256(data).hexdigest()
    print(f"PDF: {os.path.abspath(args.pdf)}")
    print(f"Size: {len(data):,} bytes ({len(data)/(1024*1024):.2f} MB)")
    print(f"SHA-256: {sha256}")

    # 2. pdfinfo page count & dimensions
    rc, out, err = run_cmd(["pdfinfo", args.pdf])
    if rc != 0:
        failures.append(f"pdfinfo failed: {err.strip()}")
    else:
        pages = None
        w_pts, h_pts = None, None
        for line in out.splitlines():
            if line.startswith("Pages:"):
                pages = int(line.split(":", 1)[1].strip())
            elif line.startswith("Page size:"):
                m = re.search(r"([0-9.]+)\s*x\s*([0-9.]+)\s*pts", line)
                if m:
                    w_pts, h_pts = float(m.group(1)), float(m.group(2))
        print(f"Pages: {pages} | Dimensions: {w_pts} x {h_pts} pts")
        if pages != 1:
            failures.append(f"Expected 1 page, found {pages}.")
        if args.expected_size and args.expected_size.lower() != "none":
            ew, eh = parse_expected_size(args.expected_size)
            if w_pts is None or abs(w_pts - ew) > 2.5 or abs(h_pts - eh) > 2.5:
                failures.append(f"Page size {w_pts}x{h_pts} pts does not match expected {ew}x{eh} pts ({args.expected_size}).")

    # 3. pdffonts embedding & Type-3 check
    rc, out, err = run_cmd(["pdffonts", args.pdf])
    if rc != 0:
        failures.append(f"pdffonts failed: {err.strip()}")
    else:
        lines = out.splitlines()[2:]
        bad_fonts = []
        for row in lines:
            cols = row.split()
            if len(cols) < 5:
                continue
            # Typical columns: name type encoding emb sub uni object ID
            if "Type 3" in row or " no " in f" {row} ":
                bad_fonts.append(row)
        print(f"Fonts: {len(lines)} total | Unembedded or Type-3 issues: {len(bad_fonts)}")
        if bad_fonts:
            for b in bad_fonts[:10]:
                print("  FONT ISSUE:", b)
            failures.append(f"{len(bad_fonts)} unembedded or Type-3 fonts detected.")

    # 4. Log inspection
    if args.log:
        if not os.path.isfile(args.log):
            failures.append(f"Log file not found: {args.log}")
        else:
            log_txt = open(args.log, errors="ignore").read()
            miss = [l for l in log_txt.splitlines() if "Missing character" in l]
            over = [l for l in log_txt.splitlines() if "Overfull " in l]
            print(f"LaTeX log: {len(miss)} missing characters | {len(over)} overfull boxes")
            for m_line in miss[:10]:
                print("  MISSING:", m_line)
            for o_line in over[:10]:
                print("  OVERFULL:", o_line)
            if miss:
                failures.append(f"{len(miss)} missing character warnings in log.")
            if over:
                failures.append(f"{len(over)} overfull boxes in log.")

    # 5. Optional parentheses audit
    if args.check_parens:
        rc, txt, _ = run_cmd(["pdftotext", args.pdf, "-"])
        if rc == 0:
            hits = re.findall(r"[^\n]{0,20}\([^\)\n]{0,44}\)[^\n]{0,20}", txt)
            print(f"Parentheses occurrences in extracted PDF text: {len(hits)}")
            for h in hits:
                print(f"  - {h.strip()}")

    # 6. Rasterize & export full preview + zoomed QA strips
    raw_prefix = os.path.join(args.out_dir, "_raw_render")
    rc, _, err = run_cmd(["pdftoppm", "-png", "-r", str(args.dpi), "-singlefile", args.pdf, raw_prefix])
    raw_png = raw_prefix + ".png"
    if rc != 0 or not os.path.isfile(raw_png):
        failures.append(f"pdftoppm rasterization failed: {err.strip()}")
    else:
        im = Image.open(raw_png)
        W, H = im.size
        prev = im.copy()
        prev.thumbnail((args.max_preview_px, args.max_preview_px), Image.LANCZOS)
        prev_path = os.path.join(args.out_dir, "full_preview.png")
        prev.save(prev_path)
        print(f"Rendered full preview: {prev_path} ({prev.size[0]}x{prev.size[1]} px)")

        n_strips = max(1, args.strips)
        overlap = 0.03
        for idx in range(n_strips):
            f0 = max(0.0, idx / n_strips - (overlap if idx > 0 else 0.0))
            f1 = min(1.0, (idx + 1) / n_strips + (overlap if idx < n_strips - 1 else 0.0))
            crop = im.crop((0, int(H * f0), W, int(H * f1)))
            crop.thumbnail((2400, 2400), Image.LANCZOS)
            strip_path = os.path.join(args.out_dir, f"strip_{idx+1:02d}.png")
            crop.save(strip_path)
            print(f"Rendered QA strip {idx+1}: {strip_path} ({crop.size[0]}x{crop.size[1]} px)")

    if failures:
        print("\nAUDIT FAILED:", file=sys.stderr)
        for msg in failures:
            print(f"  - {msg}", file=sys.stderr)
        return 1

    print("\nAUDIT PASSED: Ready for mandatory pixel-level inspection of strip_XX.png.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
