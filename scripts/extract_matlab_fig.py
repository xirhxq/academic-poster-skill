#!/usr/bin/env python3
"""
Extract exact 2D/3D series coordinates, markers, limits, ticks, and 3D view angles
from MATLAB v5 .fig binaries into clean CSV files and metadata.json.
"""
import argparse
import csv
import json
import os
import sys
import numpy as np
import scipy.io as sio


def iter_children(obj):
    if obj is None:
        return
    if isinstance(obj, np.ndarray):
        for _, item in np.ndenumerate(obj):
            yield from iter_children(item)
    elif hasattr(obj, "_fieldnames"):
        yield obj


def find_axes(root):
    axes_list = []
    for obj in iter_children(root):
        if getattr(obj, "type", None) == "axes":
            axes_list.append(obj)
        ch = getattr(obj, "children", None)
        if ch is not None:
            axes_list.extend(find_axes(ch))
    return axes_list


def as_float_list(val):
    return [float(x) for x in np.atleast_1d(np.asarray(val, dtype=float)).ravel()]


def main():
    ap = argparse.ArgumentParser(description="Extract 2D/3D data series and view metadata from a MATLAB .fig file.")
    ap.add_argument("--fig", required=True, help="Path to input .fig file (MATLAB v5 MAT-file format).")
    ap.add_argument("--out-dir", required=True, help="Directory for output CSVs and metadata.json.")
    args = ap.parse_args()

    if not os.path.isfile(args.fig):
        print(f"ERROR: .fig file not found: {args.fig}", file=sys.stderr)
        return 2

    os.makedirs(args.out_dir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(args.fig))[0]
    mat = sio.loadmat(args.fig, squeeze_me=True, struct_as_record=False)
    root_key = next((k for k in mat.keys() if k.startswith("hgS_")), None)
    if not root_key:
        print("ERROR: Could not locate hgS_* handle-graphics root (HDF5/v7.3 .fig files are unsupported).", file=sys.stderr)
        return 1

    axes_list = find_axes(mat[root_key])
    meta = {"source": os.path.basename(args.fig), "axes": []}

    for ax_idx, ax in enumerate(axes_list):
        p = getattr(ax, "properties", None)
        if p is None:
            continue
        ax_info = {
            "axes_index": ax_idx,
            "view": as_float_list(p.View) if hasattr(p, "View") else [],
            "xlim": as_float_list(p.XLim) if hasattr(p, "XLim") else [],
            "ylim": as_float_list(p.YLim) if hasattr(p, "YLim") else [],
            "zlim": as_float_list(p.ZLim) if hasattr(p, "ZLim") else [],
            "xtick": as_float_list(p.XTick) if hasattr(p, "XTick") else [],
            "ytick": as_float_list(p.YTick) if hasattr(p, "YTick") else [],
            "ztick": as_float_list(p.ZTick) if hasattr(p, "ZTick") else [],
            "series": [],
        }

        s_idx = 0
        for ch in iter_children(getattr(ax, "children", None)):
            cp = getattr(ch, "properties", None)
            if cp is None or not hasattr(cp, "XData"):
                continue
            x = as_float_list(cp.XData)
            y = as_float_list(cp.YData)
            z = as_float_list(cp.ZData) if hasattr(cp, "ZData") else []
            if not x or not y:
                continue
            has_z = len(z) == len(x) and len(z) > 0
            dname = str(getattr(cp, "DisplayName", "")) if hasattr(cp, "DisplayName") else ""
            lstyle = str(getattr(cp, "LineStyle", "")) if hasattr(cp, "LineStyle") else ""
            marker = str(getattr(cp, "Marker", "")) if hasattr(cp, "Marker") else ""
            color = as_float_list(cp.Color) if hasattr(cp, "Color") else []

            safe_tag = "".join(c if c.isalnum() else "_" for c in (dname or f"series_{s_idx}")).strip("_")
            csv_name = f"{stem}_ax{ax_idx}_s{s_idx}_{safe_tag}.csv"
            csv_path = os.path.join(args.out_dir, csv_name)
            with open(csv_path, "w", newline="") as f:
                w = csv.writer(f)
                if has_z:
                    w.writerow(["x", "y", "z"])
                    for xi, yi, zi in zip(x, y, z):
                        w.writerow([f"{xi:.6g}", f"{yi:.6g}", f"{zi:.6g}"])
                else:
                    w.writerow(["x", "y"])
                    for xi, yi in zip(x, y):
                        w.writerow([f"{xi:.6g}", f"{yi:.6g}"])

            ax_info["series"].append({
                "csv": csv_name,
                "display_name": dname,
                "num_points": len(x),
                "has_z": has_z,
                "line_style": lstyle,
                "marker": marker,
                "color_rgb": color,
            })
            s_idx += 1

        meta["axes"].append(ax_info)

    meta_path = os.path.join(args.out_dir, f"{stem}_metadata.json")
    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=2)
    print(f"Extracted {sum(len(a['series']) for a in meta['axes'])} series across {len(meta['axes'])} axes -> {meta_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
