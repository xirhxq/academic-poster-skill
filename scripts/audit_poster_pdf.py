#!/usr/bin/env python3
"""
Automated prepress & pixel-QA audit gate for academic poster PDFs.

Checks:
  1. Single-page PDF and exact trim dimensions (A0/A1 portrait/landscape or WxH pts).
  2. Embedded subset fonts and zero Type-3 bitmap fonts (via pdffonts).
  3. Zero missing glyphs and zero Overfull boxes in XeLaTeX/LaTeX .log (if provided).
  4. Optional parentheses scan in extracted text (pdftotext --check-parens).
  5. Automated interior whitespace void scan (--max-blank-band-mm, --strict-whitespace).
  6. SHA-256 fingerprint and automated rendering of full preview + high-res QA strips.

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


def _find_body_start_px(raw_bytes, w_px, h_px, px_x, px_y, w_mm):
    """Detect bottom of top dark header banner if present; otherwise 15 mm top margin."""
    x0 = int(15.0 * px_x)
    x1 = int(max(x0 + 1, (w_mm - 15.0) * px_x))
    probe_limit = min(h_px, int(30.0 * px_y))
    dark_rows = 0
    for y in range(0, probe_limit):
        row = sorted(raw_bytes[y * w_px + x0 : y * w_px + x1])
        if row and row[len(row) // 2] < 190:
            dark_rows += 1
    if dark_rows < int(15.0 * px_y):
        return int(15.0 * px_y)

    light_run = 0
    need = max(2, int(3.0 * px_y))
    max_y = min(h_px, int(240.0 * px_y))
    for y in range(0, max_y):
        row = sorted(raw_bytes[y * w_px + x0 : y * w_px + x1])
        if row and row[len(row) // 2] >= 200:
            light_run += 1
            if light_run >= need:
                return y - light_run + 1
        else:
            light_run = 0
    return int(15.0 * px_y)


def _find_inner_margin_px(raw_bytes, w_px, px_x, px_y, w_mm, y_start, y_end, is_left):
    """Crop inside 15 mm outer margins and step past outer canvas-to-section border if present."""
    if is_left:
        base_x = int(15.0 * px_x)
    else:
        base_x = int((w_mm - 15.0) * px_x)
    y0 = min(y_end, y_start + int(10.0 * px_y))
    y1 = max(y0 + 1, y_end - int(10.0 * px_y))
    step = max(1, (y1 - y0) // 100)
    sample_ys = list(range(y0, y1, step))
    if not sample_ys:
        return base_x

    for offset_mm in range(15, 29):
        x = int(offset_mm * px_x) if is_left else int((w_mm - offset_mm) * px_x)
        diffs = 0
        for y in sample_ys:
            if abs(raw_bytes[y * w_px + x] - raw_bytes[y * w_px + base_x]) > 8:
                diffs += 1
        if diffs > 0.5 * len(sample_ys):
            adj = offset_mm + 2
            return int(adj * px_x) if is_left else int((w_mm - adj) * px_x)
    return base_x


def scan_interior_whitespace(im, w_pts=None, h_pts=None, dpi=90, max_blank_band_mm=12.0):
    """
    Scan interior poster body (below header banner, inside 15 mm margins) for contiguous
    blank/uniform horizontal bands across full-width, halves, and thirds.
    """
    gray = im.convert("L")
    w_px, h_px = gray.size
    if w_pts and h_pts:
        w_mm = w_pts * 25.4 / 72.0
        h_mm = h_pts * 25.4 / 72.0
    else:
        w_mm = w_px * 25.4 / float(dpi)
        h_mm = h_px * 25.4 / float(dpi)
    px_x = w_px / w_mm
    px_y = h_px / h_mm
    raw_bytes = gray.tobytes()

    y_start = _find_body_start_px(raw_bytes, w_px, h_px, px_x, px_y, w_mm)
    y_end = min(h_px, int((h_mm - 15.0) * px_y))
    if y_end <= y_start:
        return [], {"full-width": 100.0}

    xl = _find_inner_margin_px(raw_bytes, w_px, px_x, px_y, w_mm, y_start, y_end, True)
    xr = _find_inner_margin_px(raw_bytes, w_px, px_x, px_y, w_mm, y_start, y_end, False)
    if xr <= xl + 10:
        xl = int(15.0 * px_x)
        xr = int((w_mm - 15.0) * px_x)
    xm = (xl + xr) // 2
    span = xr - xl

    # Precompute full-width row activity & median to ignore dark solid section heading bars
    fw_w = xr - xl
    fw_active = []
    fw_med = []
    for y in range(y_start, y_end):
        off = y * w_px
        row = raw_bytes[off + xl : off + xr]
        med = sorted(row)[fw_w // 2]
        dev = 0
        for p in row:
            if abs(p - med) > 12:
                dev += 1
        fw_active.append((float(dev) / fw_w) >= 0.006)
        fw_med.append(med)

    regions = [
        ("full-width", xl, xr),
        ("left-half", xl, xm),
        ("right-half", xm, xr),
        ("left-third", xl, xl + span // 3),
        ("right-third", xr - span // 3, xr),
    ]

    min_report_mm = max(10.0, float(max_blank_band_mm))
    all_bands = []
    cov_map = {}

    for rname, rx0, rx1 in regions:
        rw = rx1 - rx0
        if rw <= 0:
            continue
        row_info = []
        non_blank = 0
        for idx_y, y in enumerate(range(y_start, y_end)):
            # Dark solid section banner bar whose title text sits elsewhere in the row
            if fw_med[idx_y] < 175 and fw_active[idx_y]:
                row_info.append((False, fw_med[idx_y]))
                non_blank += 1
                continue
            off = y * w_px
            row = raw_bytes[off + rx0 : off + rx1]
            med = sorted(row)[rw // 2]
            dev = 0
            for p in row:
                if abs(p - med) > 12:
                    dev += 1
            is_blank = (float(dev) / rw) < 0.006
            row_info.append((is_blank, med))
            if not is_blank:
                non_blank += 1

        n_rows = len(row_info)
        cov_map[rname] = (100.0 * non_blank / n_rows) if n_rows else 100.0

        i = 0
        while i < n_rows:
            if row_info[i][0]:
                base_med = row_info[i][1]
                j = i + 1
                while j < n_rows and row_info[j][0] and abs(row_info[j][1] - base_med) <= 10:
                    j += 1
                h_band_mm = (j - i) / px_y
                if h_band_mm > min_report_mm:
                    all_bands.append((rname, (y_start + i) / px_y, (y_start + j) / px_y, h_band_mm))
                i = j
            else:
                i += 1

    return all_bands, cov_map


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
    ap.add_argument("--max-blank-band-mm", type=float, default=12.0, help="Max allowed contiguous interior blank band height in mm (default: 12.0).")
    ap.add_argument("--strict-whitespace", action="store_true", help="Fail audit with non-zero exit if any interior blank band exceeds --max-blank-band-mm.")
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

        # 7. Interior whitespace void scan (always reported)
        ws_bands, ws_cov = scan_interior_whitespace(
            im, w_pts=w_pts, h_pts=h_pts, dpi=args.dpi, max_blank_band_mm=args.max_blank_band_mm
        )
        print(
            "Whitespace audit: interior full-width non-blank coverage {:.1f}% | max allowed blank band {:.1f} mm | violations: {}".format(
                ws_cov["full-width"], args.max_blank_band_mm, len(ws_bands)
            )
        )
        for reg in ("full-width", "left-half", "right-half", "left-third", "right-third"):
            if reg in ws_cov:
                print("  Region {:11s}: {:.1f}% active".format(reg, ws_cov[reg]))
        for reg, y0_mm, y1_mm, h_mm_b in ws_bands:
            print(
                "  BLANK BAND [{:11s}]: y = {:.1f} -> {:.1f} mm (height {:.1f} mm > {:.1f} mm)".format(
                    reg, y0_mm, y1_mm, h_mm_b, args.max_blank_band_mm
                )
            )
        if args.strict_whitespace and ws_bands:
            failures.append(
                "{} interior blank band(s) exceeded {:.1f} mm (see Whitespace audit above).".format(
                    len(ws_bands), args.max_blank_band_mm
                )
            )

    if failures:
        print("\nAUDIT FAILED:", file=sys.stderr)
        for msg in failures:
            print(f"  - {msg}", file=sys.stderr)
        return 1

    print("\nAUDIT PASSED: Ready for mandatory pixel-level inspection of strip_XX.png.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
