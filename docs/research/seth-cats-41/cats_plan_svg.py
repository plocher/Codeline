"""Draw a CATS track plan as an SVG with every name written on it (no hover needed).

    uv run python docs/research/seth-cats-41/cats_plan_svg.py CATS.xml JMRI.xml OUT.svg [--detectors]

With --detectors each detected block (CATS) also carries its detector's JMRI name; that is
a busier drawing, so it is written as a second file.

With --pages FILE the plan is also cut into pages, one SVG each, named OUT-<page>.svg. Each
line of FILE is `Title | x0 y0 x1 y1`, a window of grid tiles, inclusive. Lines that are
empty or start with # are skipped. Where a track leaves a page, the page says which page it
goes to, so the windows should not overlap and should cut the track between control points.
With --findings FILE, each line `x y [, x y ...] | text` is a finding to show on the plan: a
numbered ring at each tile, on the overview and on the page that holds the tile, with the text
listed below. A line with no tiles is a finding about the whole layout: the overview lists it,
and it has no ring.

OUT-overview.svg shows the whole plan with each page's window outlined and numbered, and
carries the one copy of the legend; the pages have none.

The drawing is the CATS panel's own grid: every tile is where CATS Designer put it. Only the
connections between tiles are read as track; nothing here lays the plan out afresh.

Research tool, not part of the importer. It reads the grid through tools/cats_import.py and
draws what the CATS file states: track, block (CATS) boundaries, switch points, signals.
A signal is drawn as a mast, |-oo: its base at the joint, on the engineer's right, the mast
laid along the way its trains move and one circle per head at the far end, with the name the
CATS file gives it. A signal name used more than once is drawn in red.
"""
import collections
import sys
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools import cats_import as ci  # noqa: E402

S, M = 46, 40                                       # tile size and margin, px
INK, DARK, SIGNAL, DUP, SWITCH, STATION = "#333333", "#999999", "#0b6e4f", "#c8102e", "#1f4e9c", "#777777"
DETECTOR, CUT, FLAG = "#9a5b00", "#6a3d9a", "#e06c00"


LEGEND = [(SIGNAL, "signal mast: base at the joint, heads towards the way its trains move, on the engineer's right"),
          (DUP, "a signal name used more than once"), (SWITCH, "turnout: a dot at its points, with its JMRI name"),
          (INK, "track with a sensor; a tick is a block boundary"), (DARK, "dotted: track with no sensor"),
          (STATION, "italic: station"), (DETECTOR, "sensor (JMRI name) of the block below it")]


def frame(body, x, y, w, h, title, with_detectors, shown_width, over=None, with_legend=True, notes=()):
    """One SVG: the window (x, y, w, h) of the drawing, a title above it and the legend below, one entry a line."""
    legend = (LEGEND if with_detectors else LEGEND[:-1]) if with_legend else []
    lines = [(k, part) for n in notes for k, part in enumerate(textwrap.wrap(n, max(30, int((w - 30) / 6.3))))]
    top, foot = (26 if title else 0), (16 * len(legend) + 14 if legend else 0) + (16 * len(lines) + 14 if lines else 0)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y - top} {w} {h + top + foot}" width="{shown_width}" '
         f'height="{round(shown_width * (h + top + foot) / w)}" font-family="Helvetica,Arial,sans-serif">',
         f'<rect x="{x}" y="{y - top}" width="{w}" height="{h + top + foot}" fill="#ffffff"/>']
    if title:
        o.append(f'<text x="{x + 12}" y="{y - 8}" font-size="15" font-weight="bold" fill="#333333">{title}</text>')
    o.append(f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{x} {y} {w} {h}">')
    o += body
    o.append("</svg>")
    o += over or []
    for k, (colour, text) in enumerate(legend):
        ly = y + h + 18 + 16 * k
        o.append(f'<rect x="{x + 12}" y="{ly - 9}" width="10" height="10" fill="{colour}"/>')
        o.append(f'<text x="{x + 27}" y="{ly}" font-size="11" fill="#333333">{text}</text>')
    base = y + h + (16 * len(legend) + 14 if legend else 0)
    for n, (k, part) in enumerate(lines):
        o.append(f'<text x="{x + (12 if k == 0 else 30)}" y="{base + 16 + 16 * n}" font-size="12" fill="#333333">{part}</text>')
    o.append("</svg>")
    return "\n".join(o) + "\n"


def main(cats, jmri, out, with_detectors=False, pages=None, findings=None):
    cells, user = ci.read(cats, jmri)
    xs, ys = [x for x, _ in cells], [y for _, y in cells]
    width, height = (max(xs) + 1) * S + 2 * M, (max(ys) + 1) * S + 2 * M

    def at(x, y, edge):
        return M + (x + ci.MIDPOINT[edge][0]) * S, M + (y + ci.MIDPOINT[edge][1]) * S

    o, track = [], []

    # which tiles are detected: a block (CATS) element with an occupancy input, spread over its block
    block = ci.Union()
    for (x, y), c in cells.items():
        for t in c["tracks"]:
            a, b = ci.SEGMENT[t]
            block.join((x, y, a), (x, y, b))
        for edge, e in c["edges"].items():
            n = ci.neighbour(cells, x, y, edge)
            if n and e.find("BLOCK") is None and cells[n]["edges"][ci.OPPOSITE[edge]].find("BLOCK") is None:
                block.join((x, y, edge), (n[0], n[1], ci.OPPOSITE[edge]))
    detected, station, detector = {}, {}, {}
    for (x, y), c in cells.items():
        for edge, e in c["edges"].items():
            b = e.find("BLOCK")
            if b is not None:
                root = block.find((x, y, edge))
                detected[root] = detected.get(root, False) or b.find("OCCUPIEDSPEC") is not None
                spec = b.find("OCCUPIEDSPEC/IOSPEC")
                if spec is not None:
                    address = f'{spec.get("JMRIPREFIX")}{spec.get("DECADDR")}'
                    detector[root] = user.get(address, address)
                if b.get("STATION"):
                    station.setdefault(b.get("STATION"), []).append((x, y))

    for (x, y), c in sorted(cells.items()):
        for t in c["tracks"]:
            a, b = ci.SEGMENT[t]
            (x1, y1), (x2, y2) = at(x, y, a), at(x, y, b)
            dark = not detected.get(block.find((x, y, a)), False)
            track.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{DARK if dark else INK}" stroke-width="3" '
                     f'stroke-linecap="round"{" stroke-dasharray=\"2 6\"" if dark else ""}/>')

    names = collections.Counter()
    signals = []
    for (x, y), c in sorted(cells.items()):
        for edge, e in sorted(c["edges"].items()):
            px, py = at(x, y, edge)
            if e.find("BLOCK") is not None:                                  # a block (CATS) boundary
                dx, dy = (0, 7) if edge in ("LEFT", "RIGHT") else (7, 0)
                o.append(f'<line x1="{px - dx}" y1="{py - dy}" x2="{px + dx}" y2="{py + dy}" stroke="{INK}" stroke-width="1.5"/>')
            sp = e.find("SWITCHPOINTS")
            if sp is not None and len(sp.findall("ROUTEINFO")) == 2:
                address = None
                for tag in ("ROUTECOMMAND", "ROUTEREQUEST", "SELECTEDREPORT"):
                    for r in sp.iter(tag):
                        i = r.find("IOSPEC")
                        if i is not None and address is None:
                            address = f'{i.get("JMRIPREFIX")}{i.get("DECADDR")}'
                name = user.get(address, address or "?")
                for p in ci.NAME_PREFIXES:
                    name = name[len(p):] if name.startswith(p) else name
                o.append(f'<circle cx="{px}" cy="{py}" r="4" fill="{SWITCH}"/>')
                o.append(f'<text x="{px}" y="{py + 30}" font-size="10" fill="{SWITCH}" text-anchor="middle">{name}</text>')
            sig = e.find("SECSIGNAL")
            if sig is not None:
                name = (sig.text or "").strip()
                names[name] += 1
                physical, icon = sig.find("PHYSIGNAL"), sig.find("PANELSIGNAL")
                lamps = (icon.get("SIGPANTYPE") if icon is not None else "") or ""
                heads = (len(list(physical.iter("HEADSTATES"))) if physical is not None
                         else int(lamps[4:]) if lamps[4:].isdigit() else 1)
                signals.append((x, y, edge, name, physical is None, heads))

    # travel direction and the engineer's right-hand side, for a signal on each edge
    WAY = {"LEFT": ((1, 0), (0, 1)), "RIGHT": ((-1, 0), (0, -1)), "BOTTOM": ((0, -1), (1, 0)), "TOP": ((0, 1), (-1, 0))}
    for x, y, edge, name, panel_only, heads in signals:
        px, py = at(x, y, edge)
        (dx, dy), (nx, ny) = WAY[edge]
        colour = DUP if names[name] > 1 else SIGNAL
        label = name + (" (panel only)" if panel_only else "")
        bx, by = px + nx * 12, py + ny * 12                                  # the mast's base, beside the joint
        o.append(f'<line x1="{bx - nx * 5}" y1="{by - ny * 5}" x2="{bx + nx * 5}" y2="{by + ny * 5}" stroke="{colour}" stroke-width="2"/>')
        o.append(f'<line x1="{bx}" y1="{by}" x2="{bx + dx * 7}" y2="{by + dy * 7}" stroke="{colour}" stroke-width="1.5"/>')
        for k in range(heads):
            o.append(f'<circle cx="{bx + dx * (10.5 + 7 * k)}" cy="{by + dy * (10.5 + 7 * k)}" r="3.5" fill="#ffffff" '
                     f'stroke="{colour}" stroke-width="1.5"/>')
        length = 7 + 7 * heads
        if dx:                                                               # the name follows the heads
            tx, ty, anchor = bx + dx * (length + 4), by + 3.5, "start" if dx > 0 else "end"
        else:                                                                # the name stands beside the mast
            tx, ty, anchor = bx + nx * 9, by + dy * length / 2 + 3.5, "start" if nx > 0 else "end"
        o.append(f'<text x="{tx}" y="{ty}" font-size="10" font-weight="bold" fill="{colour}" text-anchor="{anchor}">{label}</text>')

    # each detector's JMRI name, once, over the middle of its block (CATS)
    tiles = collections.defaultdict(set)
    for (x, y), c in cells.items():
        for t in c["tracks"]:
            root = block.find((x, y, ci.SEGMENT[t][0]))
            if root in detector:
                tiles[root].add((x, y, t == "HORIZONTAL"))
    for root, where in sorted(tiles.items()) if with_detectors else ():
        flat = sorted(p for p in where if p[2]) or sorted(where)
        row = collections.Counter(p[1] for p in flat).most_common(1)[0][0]
        run = sorted(p[0] for p in flat if p[1] == row)
        x = run[len(run) // 2] if len(run) % 2 else (run[len(run) // 2 - 1] + run[len(run) // 2]) / 2
        o.append(f'<text x="{M + (x + 0.5) * S}" y="{M + (row + 0.5) * S - 22}" font-size="9" fill="{DETECTOR}" '
                 f'text-anchor="middle" stroke="#ffffff" stroke-width="3" paint-order="stroke">{detector[root]}</text>')

    for name, where in sorted(station.items()):
        x = sum(p[0] for p in where) / len(where)
        y = min(p[1] for p in where)
        o.append(f'<text x="{M + (x + 0.5) * S}" y="{M + y * S - 14}" font-size="11" fill="{STATION}" '
                 f'text-anchor="middle" font-style="italic">{name}</text>')

    Path(out).write_text(frame(track + o, 0, 0, width, height, "", with_detectors, width), encoding="utf-8")
    written = [out]
    sheets = []
    for line in Path(pages).read_text(encoding="utf-8").splitlines() if pages else ():
        if line.strip() and not line.startswith("#"):
            title, _, window = line.partition("|")
            sheets.append((title.strip(), *(int(v) for v in window.split())))

    flags = []                                                               # (number, [(x, y)], text)
    for line in Path(findings).read_text(encoding="utf-8").splitlines() if findings else ():
        if line.strip() and not line.startswith("#"):
            where, _, text = line.partition("|")
            flags.append((len(flags) + 1, [tuple(int(v) for v in w.split()) for w in where.split(",") if w.strip()],
                          text.strip()))

    def rings(inside, scale):
        marks = []
        for number, where, _ in flags:
            for x, y in where:
                if inside(x, y):
                    cx, cy = M + (x + 0.5) * S, M + (y + 0.5) * S
                    marks.append(f'<circle cx="{cx}" cy="{cy}" r="{24 * scale}" fill="none" stroke="{FLAG}" stroke-width="{2.5 * scale}"/>')
                    marks.append(f'<circle cx="{cx + 21 * scale}" cy="{cy - 21 * scale}" r="{9 * scale}" fill="{FLAG}"/>')
                    marks.append(f'<text x="{cx + 21 * scale}" y="{cy - 21 * scale + 4 * scale}" font-size="{11 * scale}" '
                                 f'font-weight="bold" fill="#ffffff" text-anchor="middle">{number}</text>')
        return marks

    def sheet_of(x, y):
        return next((k for k, (_, x0, y0, x1, y1) in enumerate(sheets) if x0 <= x <= x1 and y0 <= y <= y1), None)

    for k, (title, x0, y0, x1, y1) in enumerate(sheets):
        over = []                                                            # where a track leaves this page, and to where
        for (x, y), c in sorted(cells.items()):
            if sheet_of(x, y) != k:
                continue
            for edge in sorted(c["edges"]):
                n = ci.neighbour(cells, x, y, edge)
                if n is None or sheet_of(*n) in (k, None):
                    continue
                px, py = at(x, y, edge)
                to = f"{sheet_of(*n) + 1}. {sheets[sheet_of(*n)][0]}"
                tx, ty, anchor, text = {"RIGHT": (px + 20, py + 17, "end", f"to {to} \u2192"),
                                        "LEFT": (px - 20, py - 7, "start", f"\u2190 to {to}"),
                                        "TOP": (px + 6, py - 8, "start", f"\u2191 to {to}"),
                                        "BOTTOM": (px + 6, py + 16, "start", f"\u2193 to {to}")}[edge]
                over.append(f'<text x="{tx}" y="{ty}" font-size="10" font-style="italic" font-weight="bold" fill="{CUT}" '
                            f'text-anchor="{anchor}" stroke="#ffffff" stroke-width="3" paint-order="stroke">{text}</text>')
        name = Path(out).with_name(f"{Path(out).stem}-{k + 1}-{title.lower().replace(' ', '-').replace(',', '')}.svg")
        name.write_text(frame(track + o, M + x0 * S - S // 2, M + y0 * S - S // 2, (x1 - x0 + 2) * S, (y1 - y0 + 2) * S,
                              f"{k + 1}. {title}", with_detectors, 1000, over + rings(lambda x, y: sheet_of(x, y) == k, 0.8),
                              with_legend=False,
                              notes=[f"{n}. {t}" for n, where, t in flags if any(sheet_of(*w) == k for w in where)]),
                        encoding="utf-8")
        written.append(str(name))
    if sheets:                                                               # the whole plan, each page's window outlined
        over = []
        for k, (title, x0, y0, x1, y1) in enumerate(sheets):
            rx, ry, rw, rh = M + x0 * S - 8, M + y0 * S - 8, (x1 - x0 + 1) * S + 16, (y1 - y0 + 1) * S + 16
            over.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="8" fill="{CUT}" fill-opacity="0.06" '
                        f'stroke="{CUT}" stroke-width="2"/>')
            over.append(f'<text x="{rx + 10}" y="{ry + 24}" font-size="20" font-weight="bold" fill="{CUT}">{k + 1}. {title}</text>')
        legend = [("#6a3d9a", "a sheet: its number and title; each is a file of its own")] + (LEGEND if with_detectors else LEGEND[:-1])
        over += rings(lambda x, y: True, 1.6)
        asks = [f"{n}. {t}" + ("" if where else " (whole layout: no ring)") for n, where, t in flags]
        tall = height + 30 * (len(legend) + len(asks) + (2 if asks else 0)) + 10
        for n, (colour, text) in enumerate(legend):                         # the one copy of the legend, for every sheet
            ly = height + 10 + 30 * n
            over.append(f'<rect x="{M}" y="{ly - 16}" width="18" height="18" fill="{colour}"/>')
            over.append(f'<text x="{M + 28}" y="{ly}" font-size="20" fill="#333333">{text}</text>')
        for n, text in enumerate(([f"Findings, {len(asks)}:"] if asks else []) + asks):
            ly = height + 10 + 30 * (len(legend) + 1 + n)
            over.append(f'<text x="{M}" y="{ly}" font-size="20" fill="{FLAG if n == 0 else "#333333"}"'
                        f'{" font-weight=\"bold\"" if n == 0 else ""}>{text}</text>')
        o2 = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {tall}" width="1200" '
              f'height="{round(1200 * tall / width)}" font-family="Helvetica,Arial,sans-serif">',
              f'<rect width="{width}" height="{tall}" fill="#ffffff"/>'] + track + over + ["</svg>"]
        name = Path(out).with_name(f"{Path(out).stem}-overview.svg")
        name.write_text("\n".join(o2) + "\n", encoding="utf-8")
        written.append(str(name))
    dups = sorted(n for n, k in names.items() if k > 1)
    print(f"wrote {len(written)} file(s): {len(signals)} signals, duplicate names: {dups or 'none'}")
    for w in written:
        print("  " + w)


if __name__ == "__main__":
    main(*sys.argv[1:4], with_detectors="--detectors" in sys.argv,
         pages=sys.argv[sys.argv.index("--pages") + 1] if "--pages" in sys.argv else None,
         findings=sys.argv[sys.argv.index("--findings") + 1] if "--findings" in sys.argv else None)
