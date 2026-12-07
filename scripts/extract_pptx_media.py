#!/usr/bin/env python3
"""
Extract uncompressed high-resolution images from a PowerPoint (.pptx) deck,
optionally filtering by slide text keywords and minimum pixel dimensions.
"""
import argparse
import io
import os
import re
import sys
import zipfile
from PIL import Image


def main():
    ap = argparse.ArgumentParser(description="Extract original embedded media images from a .pptx file.")
    ap.add_argument("--pptx", required=True, help="Path to source .pptx file.")
    ap.add_argument("--out-dir", required=True, help="Directory to write extracted images.")
    ap.add_argument("--keyword", default=None, help="Optional case-insensitive regex to match slide text.")
    ap.add_argument("--min-px", type=int, default=400, help="Minimum max(width, height) in pixels (default: 400).")
    args = ap.parse_args()

    if not os.path.isfile(args.pptx):
        print(f"ERROR: PPTX not found: {args.pptx}", file=sys.stderr)
        return 2

    os.makedirs(args.out_dir, exist_ok=True)
    pat = re.compile(args.keyword, re.I) if args.keyword else None

    with zipfile.ZipFile(args.pptx) as z:
        target_media = None
        if pat:
            target_media = set()
            for name in sorted(z.namelist()):
                if re.match(r"ppt/slides/slide\d+\.xml$", name):
                    xml_txt = z.read(name).decode("utf-8", "ignore")
                    clean = " ".join(re.findall(r"<a:t[^>]*>([^<]+)</a:t>", xml_txt))
                    if pat.search(clean):
                        rel = name.replace("ppt/slides/", "ppt/slides/_rels/") + ".rels"
                        if rel in z.namelist():
                            rel_txt = z.read(rel).decode("utf-8", "ignore")
                            for m in re.findall(r'Target="\.\./media/([^"]+)"', rel_txt):
                                target_media.add("ppt/media/" + m)

        saved = 0
        for name in sorted(z.namelist()):
            if not name.startswith("ppt/media/"):
                continue
            if target_media is not None and name not in target_media:
                continue
            ext = os.path.splitext(name)[1].lower()
            if ext not in (".png", ".jpg", ".jpeg"):
                continue
            data = z.read(name)
            try:
                im = Image.open(io.BytesIO(data))
                w, h = im.size
            except Exception:
                continue
            if max(w, h) < args.min_px:
                continue
            out_name = f"{w}x{h}_{os.path.basename(name)}"
            out_path = os.path.join(args.out_dir, out_name)
            with open(out_path, "wb") as f:
                f.write(data)
            saved += 1
            print(f"Extracted: {out_path} ({w}x{h}, {len(data)//1024} KB)")

    print(f"Done. Extracted {saved} image(s) >= {args.min_px} px.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
