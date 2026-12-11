"""Run box rules and lot rules over a group's six lots, then write batch_report.json.

    python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv
    python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json

`data` holds lo1 … lo6 from the coach's zip, each with prelabel.json and lidar/<frame>.bin.
With --fixed DIR, a lot whose DIR/lo<n>_fixed.json exists is read from that file instead.

Two kinds of rules, found by name:
  rule_*(box, ctx)        -> list of E codes for one box
  batch_rule_*(lot, ctx)  -> {"flag": bool, "type": "L-…", "evidence": {...}} for a whole lot
`lot` is the list of every box in the lot (all frames). `ctx` gives ctx.points_in(box),
ctx.ground_z(box) and ctx.neighbors(box, r), each read from the frame the box belongs to.
"""

import argparse
from collections import Counter
import csv
import json
import math
from pathlib import Path
import re
import statistics
import sys

import numpy as np

# Table 4.3: (min, max) of length, width, height in metres
SIZES = {
    "Car": ((3.8, 5.3), (1.7, 2.1), (1.4, 2.1)),
    "Truck": ((2.0, 16.0), (1.5, 2.6), (0.8, 4.1)),
    "Bus": ((10.0, 18.5), (2.5, 3.1), (3.0, 3.5)),
    "Cyclist": ((1.6, 3.5), (0.5, 1.5), (1.4, 2.0)),
    "Pedestrian": ((0.3, 0.9), (0.3, 0.9), (0.9, 1.95)),
}
# Median box base (z - h/2) per class over the VF reference labels, in metres
REF_BASE = {"Car": -1.74, "Truck": -1.65, "Bus": -1.73, "Cyclist": -1.56, "Pedestrian": -1.46}
LOT_TYPES = ("L-YAW", "L-SIZE", "L-Z", "L-XY", "L-OTHER", "L-NONE")
MAX_RANGE = 50.0


class LotContext:
    """Point clouds and boxes of one lot. Every method takes a box and uses that box's frame."""

    def __init__(self, lot_dir, boxes):
        self.lot_dir = Path(lot_dir)
        self.by_frame = {}
        for box in boxes:
            self.by_frame.setdefault(box["frame"], []).append(box)
        self._points = {}

    def points(self, frame):
        if frame not in self._points:
            path = self.lot_dir / "lidar" / f"{frame}.bin"
            if not path.is_file() or not path.stat().st_size or path.stat().st_size % 16:
                raise ValueError(f"{path}: thiếu hoặc sai kích thước BIN (float32 x 4)")
            self._points[frame] = np.fromfile(path, dtype="<f4").reshape(-1, 4)
        return self._points[frame]

    def footprint(self, box):
        pts = self.points(box["frame"])
        dx, dy = pts[:, 0] - box["x"], pts[:, 1] - box["y"]
        c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
        return pts, abs(c * dx + s * dy), abs(-s * dx + c * dy)

    def points_in(self, box):
        pts, u, v = self.footprint(box)
        return pts[(u <= box["l"] / 2) & (v <= box["w"] / 2) & (abs(pts[:, 2] - box["z"]) <= box["h"] / 2)]

    def ground_z(self, box, margin=4.0):
        """5th percentile of the ring 0–margin m around the footprint, or None when the ring is too sparse."""
        pts, u, v = self.footprint(box)
        l, w = box["l"] / 2, box["w"] / 2
        z = pts[(u <= l + margin) & (v <= w + margin) & ((u > l) | (v > w)), 2]
        if len(z) < 12:
            return None
        ground = float(np.percentile(z, 5))
        if np.count_nonzero((z >= ground - 0.1) & (z <= ground + 0.15)) < 12:
            return None
        return ground

    def neighbors(self, box, radius):
        return [o for o in self.by_frame.get(box["frame"], ()) if o is not box
                and math.hypot(o["x"] - box["x"], o["y"] - box["y"]) <= radius]


def base(box):
    return box["z"] - box["h"] / 2


def yaw_diff(a, b):
    """Smallest unsigned angle difference in radians [0, pi]."""
    d = abs(a - b) % math.tau
    return min(d, math.tau - d)


def in_table_4_3(box):
    return all(low <= box[k] <= high for k, (low, high) in zip("lwh", SIZES[box["label"]]))


# ---- Box rules (Day 24 + Day 25). Each returns a list of E codes. ----

def rule_base(box, ctx):
    margin = 1.5 if box["label"] == "Pedestrian" else 4.0
    ground = ctx.ground_z(box, margin=margin)
    if ground is None and margin != 4.0:
        ground = ctx.ground_z(box, margin=4.0)
    return ["E2"] if ground is not None and abs(base(box) - ground) > 0.3 else []


def rule_size(box, ctx):
    bounds = [(low * 0.85, high * 1.15) for low, high in SIZES[box["label"]]]
    return ["E3"] if any(not low <= box[k] <= high for k, (low, high) in zip("lwh", bounds)) else []


def rule_points(box, ctx):
    # Few points are a reason to look for E6, but a real object far away or occluded also has few.
    return ["E6"] if len(ctx.points_in(box)) < 5 else []


def rule_xy_offset(box, ctx):
    """Flag E7 when a near object cluster sits mostly outside the box footprint on one side."""
    if math.hypot(box["x"], box["y"]) > 30.0 or box["label"] in ("Bus", "Truck"):
        return []
    pts, u, v = ctx.footprint(box)
    gz = ctx.ground_z(box)
    z_floor = (gz + 0.25) if gz is not None else (base(box) + 0.20)
    z_ceil = max(box["z"] + box["h"] / 2, z_floor + box["h"])
    above_ground = (pts[:, 2] >= z_floor) & (pts[:, 2] <= z_ceil)
    in_tight = above_ground & (u <= box["l"] / 2) & (v <= box["w"] / 2)
    in_expanded = above_ground & (u <= box["l"] / 2 + 0.55) & (v <= box["w"] / 2 + 0.55)
    n_exp = int(np.count_nonzero(in_expanded))
    if n_exp < 20:
        return []
    n_tight = int(np.count_nonzero(in_tight))
    if n_tight / n_exp >= 0.45:
        return []
    sub = pts[in_expanded]
    shift = math.hypot(float(np.median(sub[:, 0]) - box["x"]), float(np.median(sub[:, 1]) - box["y"]))
    return ["E7"] if shift > 0.35 else []


def rule_cyclist_yaw(box, ctx):
    """Flag E1 candidate when a Cyclist points >145 deg opposite to >=2 parallel-corridor Cars within 10 m."""
    if box["label"] != "Cyclist":
        return []
    corridor_cars = [
        o for o in ctx.neighbors(box, 10.0)
        if o["label"] == "Car" and (yaw_diff(box["yaw"], o["yaw"]) < math.radians(30)
                                    or yaw_diff(box["yaw"], o["yaw"]) > math.radians(150))
    ]
    if len(corridor_cars) >= 2 and all(yaw_diff(box["yaw"], o["yaw"]) > math.radians(145) for o in corridor_cars):
        return ["E1"]
    return []


# ---- Lot rules. Each returns {"flag", "type", "evidence"}. ----

def batch_rule_base(lot, ctx):
    """Compare median box base against local LiDAR ground_z (with REF_BASE fallback)."""
    evidence, flag = {}, False
    flagged_classes = []
    for cls, ref in REF_BASE.items():
        grp = [b for b in lot if b["label"] == cls]
        if len(grp) < 5:
            continue
        bases = [base(b) for b in grp]
        med_base = round(statistics.median(bases), 3)
        key = cls.lower()
        evidence[f"median_base_{key}"] = med_base
        evidence[f"n_{key}"] = len(grp)

        margin = 1.5 if cls == "Pedestrian" else 4.0
        gdiffs = []
        for b in grp:
            gz = ctx.ground_z(b, margin=margin)
            if gz is None and margin != 4.0:
                gz = ctx.ground_z(b, margin=4.0)
            if gz is not None:
                gdiffs.append(base(b) - gz)

        if len(gdiffs) >= 3:
            med_gdiff = round(statistics.median(gdiffs), 3)
            evidence[f"median_base_minus_ground_{key}"] = med_gdiff
            # Verify vertical column floor (p5 z directly beneath/inside footprint) to separate
            # true floating/sinking boxes from motorbikes/pedestrians parked on raised sidewalks.
            col_diffs = []
            for b in grp:
                pts, u, v = ctx.footprint(b)
                col_z = pts[(u <= b["l"] / 2 + 0.15) & (v <= b["w"] / 2 + 0.15), 2]
                if len(col_z) >= 8:
                    col_diffs.append(base(b) - float(np.percentile(col_z, 5)))
            med_col = round(statistics.median(col_diffs), 3) if len(col_diffs) >= 3 else med_gdiff
            evidence[f"median_base_minus_col_p5_{key}"] = med_col
            if abs(med_gdiff) > 0.26 and abs(med_col) > 0.20 and (med_gdiff * med_col > 0):
                flag = True
                flagged_classes.append(cls)
                evidence[f"ref_{key}"] = ref
        elif not gdiffs and abs(med_base - ref) > 0.30:
            flag = True
            flagged_classes.append(cls)
            evidence[f"ref_{key}"] = ref
    if flagged_classes:
        evidence["flagged_classes"] = flagged_classes
    return {"flag": flag, "type": "L-Z" if flag else "L-NONE", "evidence": evidence}


def batch_rule_size(lot, ctx):
    """Median (l, w, h) and Table 4.3 compliance share per class."""
    evidence, flag = {}, False
    flagged_classes = []
    for cls, bounds in SIZES.items():
        grp = [b for b in lot if b["label"] == cls]
        if len(grp) < 5:
            continue
        key = cls.lower()
        med_l = round(statistics.median(b["l"] for b in grp), 3)
        med_w = round(statistics.median(b["w"] for b in grp), 3)
        med_h = round(statistics.median(b["h"] for b in grp), 3)
        in_share = round(sum(in_table_4_3(b) for b in grp) / len(grp), 3)
        e3_share = round(sum(bool(rule_size(b, ctx)) for b in grp) / len(grp), 3)
        evidence[f"median_lwh_{key}"] = [med_l, med_w, med_h]
        evidence[f"in_table_4_3_{key}"] = in_share
        evidence[f"e3_rate_{key}"] = e3_share
        evidence[f"n_{key}"] = len(grp)

        out_dims = sum(not (low <= val <= high) for val, (low, high) in zip((med_l, med_w, med_h), bounds))
        if len(grp) >= 10 and ((in_share < 0.25 and e3_share > 0.33) or out_dims >= 2 or e3_share > 0.40):
            flag = True
            flagged_classes.append(cls)
    if flagged_classes:
        evidence["flagged_classes"] = flagged_classes
    return {"flag": flag, "type": "L-SIZE" if flag else "L-NONE", "evidence": evidence}


def batch_rule_xy(lot, ctx):
    """Detect systematic XY translation via points_in offset and non-ground cluster capture gain."""
    evidence, flag = {}, False
    flagged_classes = []
    shifts_grid = (-0.40, -0.35, -0.25, 0.0, 0.25, 0.35, 0.40)

    for cls in ("Car", "Cyclist", "Pedestrian", "Truck"):
        grp = [b for b in lot if b["label"] == cls and math.hypot(b["x"], b["y"]) <= 35.0]
        if len(grp) < 5:
            continue
        key = cls.lower()

        # 1. Offset between box centre and points_in centroid
        dx_in, dy_in = [], []
        # 2. Expanded non-ground point patches to detect boxes shifted off the true LiDAR cluster
        patches = []
        dx_exp, dy_exp = [], []
        for b in grp:
            pin = ctx.points_in(b)
            if len(pin) >= 10:
                dx_in.append(float(np.median(pin[:, 0]) - b["x"]))
                dy_in.append(float(np.median(pin[:, 1]) - b["y"]))

            pts = ctx.points(b["frame"])
            gz = ctx.ground_z(b)
            z0 = (gz + 0.25) if gz is not None else (base(b) + 0.25)
            mask = ((np.abs(pts[:, 0] - b["x"]) <= b["l"] + 1.0)
                    & (np.abs(pts[:, 1] - b["y"]) <= b["w"] + 1.0)
                    & (pts[:, 2] >= z0) & (pts[:, 2] <= z0 + 2.2))
            sub = pts[mask, :2]
            if len(sub) >= 10:
                patches.append((b, sub))
                if cls in ("Cyclist", "Pedestrian"):
                    dx_exp.append(float(np.median(sub[:, 0]) - b["x"]))
                    dy_exp.append(float(np.median(sub[:, 1]) - b["y"]))

        if dx_in:
            evidence[f"pts_in_offset_{key}"] = [round(statistics.median(dx_in), 3), round(statistics.median(dy_in), 3)]
        if dx_exp:
            med_ex, med_ey = round(statistics.median(dx_exp), 3), round(statistics.median(dy_exp), 3)
            evidence[f"cluster_offset_{key}"] = [med_ex, med_ey]

        if len(patches) >= 8:
            def count_captured(ddx, ddy):
                tot = 0
                for b, sub in patches:
                    dx = sub[:, 0] - (b["x"] + ddx)
                    dy = sub[:, 1] - (b["y"] + ddy)
                    c, s = math.cos(b["yaw"]), math.sin(b["yaw"])
                    u = np.abs(c * dx + s * dy)
                    v = np.abs(-s * dx + c * dy)
                    tot += int(np.count_nonzero((u <= b["l"] / 2) & (v <= b["w"] / 2)))
                return tot

            base_pts = count_captured(0.0, 0.0)
            best_pts, best_dx, best_dy = base_pts, 0.0, 0.0
            for ddx in shifts_grid:
                for ddy in shifts_grid:
                    if ddx == 0.0 and ddy == 0.0:
                        continue
                    c_pts = count_captured(ddx, ddy)
                    if c_pts > best_pts:
                        best_pts, best_dx, best_dy = c_pts, ddx, ddy
            gain_pct = round((best_pts / max(base_pts, 1) - 1.0) * 100.0, 1)
            evidence[f"capture_gain_pct_{key}"] = gain_pct
            evidence[f"best_shift_{key}"] = [best_dx, best_dy]

            compact_shift = math.hypot(dx_exp and statistics.median(dx_exp) or 0.0,
                                       dy_exp and statistics.median(dy_exp) or 0.0)
            if (gain_pct > 30.0 and math.hypot(best_dx, best_dy) >= 0.25) or (
                    cls == "Cyclist" and len(dx_exp) >= 10 and compact_shift > 0.28 and gain_pct > 25.0):
                flag = True
                flagged_classes.append(cls)

    if flagged_classes:
        evidence["flagged_classes"] = flagged_classes
    return {"flag": flag, "type": "L-XY" if flag else "L-NONE", "evidence": evidence}


def batch_rule_yaw(lot, ctx):
    """Detect Cyclist heading flip (>135 deg vs nearest Car in 8 m and parallel-corridor Cars in 15 m)."""
    cycs = [b for b in lot if b["label"] == "Cyclist"]
    if len(cycs) < 5:
        return {"flag": False, "type": "L-NONE", "evidence": {}}

    opp_8, tot_8 = 0, 0
    opp_corridor, tot_corridor = 0, 0
    for b in cycs:
        cars_8 = [o for o in ctx.neighbors(b, 8.0) if o["label"] == "Car"]
        if cars_8:
            nearest = min(cars_8, key=lambda o: math.hypot(o["x"] - b["x"], o["y"] - b["y"]))
            tot_8 += 1
            if math.degrees(yaw_diff(b["yaw"], nearest["yaw"])) > 135.0:
                opp_8 += 1

        corridor = [
            o for o in ctx.neighbors(b, 15.0)
            if o["label"] == "Car" and (math.degrees(yaw_diff(b["yaw"], o["yaw"])) < 35.0
                                        or math.degrees(yaw_diff(b["yaw"], o["yaw"])) > 145.0)
        ]
        if corridor:
            nearest_c = min(corridor, key=lambda o: math.hypot(o["x"] - b["x"], o["y"] - b["y"]))
            tot_corridor += 1
            if math.degrees(yaw_diff(b["yaw"], nearest_c["yaw"])) > 145.0:
                opp_corridor += 1

    rate_8 = round(opp_8 / tot_8, 3) if tot_8 else 0.0
    rate_corridor = round(opp_corridor / tot_corridor, 3) if tot_corridor else 0.0
    evidence = {
        "n_cyclist": len(cycs),
        "cyclist_with_car_8m": tot_8,
        "cyclist_opp_car_8m": opp_8,
        "cyclist_opp_car_8m_rate": rate_8,
        "cyclist_corridor_15m": tot_corridor,
        "cyclist_opp_corridor_15m_rate": rate_corridor,
        "note": "Dấu hiệu nghi ngờ ngược hướng; cần mở xem camera ít nhất 2 frame để xác nhận.",
    }
    flag = tot_8 >= 10 and rate_8 > 0.38 and tot_corridor >= 10 and rate_corridor > 0.55
    if flag:
        evidence["flagged_classes"] = ["Cyclist"]
    return {"flag": flag, "type": "L-YAW" if flag else "L-NONE", "evidence": evidence}


def summarize_box_flags(boxes, box_flags):
    """Per-class and lot-wide E-code warning share for diagnostic reporting."""
    total = len(boxes)
    if not total:
        return {}
    by_code = Counter(code for _, _, _, code, _ in box_flags)
    rates = {f"rate_{code.lower()}": round(cnt / total, 3) for code, cnt in sorted(by_code.items())}
    by_cls_code = Counter((cls, code) for _, _, cls, code, _ in box_flags)
    cls_totals = Counter(b["label"] for b in boxes)
    for (cls, code), cnt in sorted(by_cls_code.items()):
        rates[f"rate_{cls.lower()}_{code.lower()}"] = round(cnt / cls_totals[cls], 3)
    return rates


def read_lot(path):
    """Boxes of one lot file. box_id is p<n>, the box's position in its frame, as prelabel.py push and to-csv use."""
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    boxes = []
    for frame, items in sorted(doc["frames"].items()):
        if re.fullmatch(r"s\d{2}f\d{2}", frame) is None:
            raise ValueError(f"{path}: tên frame không đúng dạng sSSfII: {frame}")
        for n, raw in enumerate(items, 1):
            box = {k: float(raw[src]) for k, src in
                   (("x", "x"), ("y", "y"), ("z", "z"), ("l", "length"), ("w", "width"), ("h", "height"))}
            box["yaw"] = float(raw["yaw"]) % math.tau
            if not all(map(math.isfinite, box.values())) or min(box["l"], box["w"], box["h"]) <= 0:
                raise ValueError(f"{path} frame {frame} hộp {n}: số không hữu hạn hoặc kích thước <= 0")
            if raw["label"] not in SIZES:
                raise ValueError(f"{path} frame {frame} hộp {n}: lớp lạ {raw['label']!r}")
            if math.hypot(box["x"], box["y"]) > MAX_RANGE:
                continue
            boxes.append(dict(box, frame=frame, label=raw["label"], score=raw.get("score"),
                              box_id=f"p{n}"))
    return boxes


def find_lots(data_dir, fixed_dir=None):
    lots = {}
    for lot_dir in sorted(Path(data_dir).glob("lo*"), key=lambda p: (len(p.name), p.name)):
        if re.fullmatch(r"lo\d+", lot_dir.name) and (lot_dir / "prelabel.json").is_file():
            fixed = Path(fixed_dir) / f"{lot_dir.name}_fixed.json" if fixed_dir else None
            lots[lot_dir.name] = (lot_dir, fixed if fixed and fixed.is_file() else lot_dir / "prelabel.json")
    if not lots:
        raise ValueError(f"{data_dir}: không thấy lo<n>/prelabel.json")
    return lots


def class_table(name, boxes):
    rows = []
    for cls in SIZES:
        group = [b for b in boxes if b["label"] == cls]
        if not group:
            continue
        med = {k: statistics.median(b[k] for b in group) for k in "lwh"}
        inside = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", SIZES[cls])) for b in group)
        rows.append((name, cls, len(group), *(round(med[k], 2) for k in "lwh"),
                     round(inside / len(group), 2), round(statistics.median(base(b) for b in group), 2)))
    return rows


def run(lots):
    box_rules = [(n, f) for n, f in sorted(globals().items()) if n.startswith("rule_") and callable(f)]
    lot_rules = [(n, f) for n, f in sorted(globals().items()) if n.startswith("batch_rule_") and callable(f)]
    report, flags, table = [], [], []
    for name, (lot_dir, path) in lots.items():
        boxes = read_lot(path)
        ctx = LotContext(lot_dir, boxes)
        lot_box_flags = []
        for box in boxes:
            for rule_name, rule in box_rules:
                for code in rule(box, ctx):
                    lot_box_flags.append((box["frame"], box["box_id"], box["label"], code, rule_name))
                    flags.append((name, box["frame"], box["box_id"], box["label"], code, rule_name))
        e_summary = summarize_box_flags(boxes, lot_box_flags)
        entries = []
        passive_evidence = {"n_boxes_50m": len(boxes), **e_summary}
        for rule_name, rule in lot_rules:
            result = rule(boxes, ctx)
            if result.get("type") not in LOT_TYPES or not isinstance(result.get("evidence", {}), dict):
                raise ValueError(f"{rule_name} trả type ngoài {LOT_TYPES} hoặc evidence không phải dict")
            ev = dict(result.get("evidence", {}))
            if result.get("flag"):
                ev.update(e_summary)
                entries.append({"lot": name, "flag": True, "type": result["type"],
                                "evidence": ev, "rule": rule_name})
            else:
                for k, v in ev.items():
                    if k not in passive_evidence and k != "note":
                        passive_evidence[k] = v
        report.extend(entries or [{"lot": name, "flag": False, "type": "L-NONE", "evidence": passive_evidence}])
        table.extend(class_table(name, boxes))
    return report, flags, table


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data", type=Path, help="thư mục chứa lo1 … lo6")
    parser.add_argument("--fixed", type=Path, help="thư mục có lo<n>_fixed.json để dùng thay prelabel.json")
    parser.add_argument("--out", type=Path, default=Path("batch_report.json"))
    parser.add_argument("--flags", type=Path, help="ghi cờ từng box ra CSV")
    args = parser.parse_args()
    try:
        report, flags, table = run(find_lots(args.data, args.fixed))
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.flags:
        args.flags.parent.mkdir(parents=True, exist_ok=True)
        with args.flags.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(("lot", "frame", "box_id", "class", "code", "rule"))
            writer.writerows(flags)
    print("lot | class | n | l | w | h | trong_bang_4_3 | base")
    for row in table:
        print(" | ".join(map(str, row)))
    flagged = [f"{e['lot']}:{e['type']}" for e in report if e["flag"]]
    print(f"{len(flags)} cờ box, lô có cờ: {', '.join(flagged) or 'không'} -> {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
