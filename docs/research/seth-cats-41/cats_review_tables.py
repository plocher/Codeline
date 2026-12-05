"""Print the appendix tables of the layout review: every signal, turnout and sensor in a CATS file.

    uv run python docs/research/seth-cats-41/cats_review_tables.py CATS.xml JMRI.xml PAGES.txt [--tiles]

Markdown on stdout, in the layout owner's words (block, turnout, sensor, signal head). Each row
says which sheet of the plan it is on; PAGES.txt is the file cats_plan_svg.py --pages reads.
With --tiles each row also gives its grid tile, which is what the findings file needs.

Research tool, not part of the importer. It reads the grid through tools/cats_import.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools import cats_import as ci  # noqa: E402


def address(spec):
    """A C/MRI address as JMRI writes it (CS3023), and as node and bit (node 3, input 23)."""
    if spec is None:
        return "", ""
    prefix, number = spec.get("JMRIPREFIX"), int(spec.get("DECADDR"))
    if prefix not in ("CS", "CT"):
        return f"{prefix}{number}", "JMRI internal"
    return f"{prefix}{number}", f"node {number // 1000}, {'input' if prefix == 'CS' else 'output'} {number % 1000}"


def main(cats, jmri, pages, tiles=False):
    cells, user = ci.read(cats, jmri)
    sheets = []
    for line in Path(pages).read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            title, _, window = line.partition("|")
            sheets.append((title.strip(), *(int(v) for v in window.split())))

    def sheet(x, y):
        k = next((k for k, (_, x0, y0, x1, y1) in enumerate(sheets) if x0 <= x <= x1 and y0 <= y <= y1), None)
        return (f"{k + 1}" if k is not None else "") + (f" ({x},{y})" if tiles else "")

    block = ci.Union()                                   # the same flood fill as cats_plan_svg.py
    for (x, y), c in cells.items():
        for t in c["tracks"]:
            a, b = ci.SEGMENT[t]
            block.join((x, y, a), (x, y, b))
        for edge, e in c["edges"].items():
            n = ci.neighbour(cells, x, y, edge)
            if n and e.find("BLOCK") is None and cells[n]["edges"][ci.OPPOSITE[edge]].find("BLOCK") is None:
                block.join((x, y, edge), (n[0], n[1], ci.OPPOSITE[edge]))
    of = {}                                              # block root -> (CATS name, station, discipline, sensor spec, tile)
    for (x, y), c in sorted(cells.items()):
        for edge, e in sorted(c["edges"].items()):
            b = e.find("BLOCK")
            if b is not None and b.get("NAME"):
                of[block.find((x, y, edge))] = (b.get("NAME"), b.get("STATION") or "", b.get("DISCIPLINE"),
                                                b.find("OCCUPIEDSPEC/IOSPEC"), (x, y))

    signals, turnouts = [], []
    for (x, y), c in sorted(cells.items()):
        for edge, e in sorted(c["edges"].items()):
            sig = e.find("SECSIGNAL")
            if sig is not None:
                physical, icon = sig.find("PHYSIGNAL"), sig.find("PANELSIGNAL")
                heads = list(physical.iter("HEADSTATES")) if physical is not None else []
                names = [(h.get("SIGNALHEAD") or "") + (" (flashed by CATS)" if h.get("ASSISTANCE") == "true" else "")
                         for h in heads]
                template = (physical.text or "").strip() if physical is not None else "none (panel icon only)"
                lamps = (icon.get("SIGPANTYPE") if icon is not None else "") or ""
                count = len(heads) if physical is not None else int(lamps[4:]) if lamps[4:].isdigit() else 1
                signals.append(((sig.text or "").strip(), count, template, ", ".join(n for n in names if n), sheet(x, y)))
            sp = e.find("SWITCHPOINTS")
            if sp is not None:
                routes = sp.findall("ROUTEINFO")
                command = sp.find(".//ROUTECOMMAND/IOSPEC")
                request = sp.find(".//ROUTEREQUEST/IOSPEC")
                report = sp.find(".//SELECTEDREPORT/IOSPEC")
                first = next((s for s in (command, request, report) if s is not None), None)
                name = user.get(f'{first.get("JMRIPREFIX")}{first.get("DECADDR")}', "") if first is not None else ""
                for p in ci.NAME_PREFIXES:
                    name = name[len(p):] if name.startswith(p) else name
                home = of.get(block.find((x, y, edge)), ("", "", "", None, None))
                if len(routes) < 2:
                    how = "one route only: not a turnout"
                elif command is not None and request is not None:
                    how = ("crew, under Track Authority; the dispatcher cannot line it" if sp.get("SPUR") == "true"
                           else "dispatcher; crew under Track Authority")
                elif report is not None:
                    how = "no motor command in CATS; position is reported"
                else:
                    how = "no motor command and no report"
                turnouts.append((name or "(no name)", how, address(command)[0], address(request)[0], address(report)[0],
                                 home[0] or "", sheet(x, y)))

    print(f"### Signals ({len(signals)})\n")
    print("| Signal | Heads | CATS template | JMRI signal heads | Sheet |\n| :--- | :--- | :--- | :--- | :--- |")
    for name, count, template, heads, where in sorted(signals):
        print(f"| `{name}` | {count} | {template} | {heads} | {where} |")

    print(f"\n### Turnouts ({sum(1 for t in turnouts if 'not a turnout' not in t[1])}, and "
          f"{sum(1 for t in turnouts if 'not a turnout' in t[1])} with one route)\n")
    print("| Turnout | Worked by | Motor | Fascia switch | Position report | In CATS block | Sheet |\n"
          "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
    for name, how, command, request, report, home, where in sorted(turnouts):
        print(f"| `{name}` | {how} | {command} | {request} | {report} | `{home}` | {where} |")

    rows = sorted(of.values(), key=lambda r: (r[3] is None, user.get(address(r[3])[0], address(r[3])[0]) if r[3] is not None else r[0]))
    print(f"\n### Blocks and their sensors ({len(rows)} blocks, {sum(1 for r in rows if r[3] is not None)} with a sensor)\n")
    print("| JMRI sensor | CATS block | Station | Address | Where | CATS discipline | Sheet |\n"
          "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
    for name, station, discipline, spec, (x, y) in rows:
        jmri_name = f"`{user.get(address(spec)[0], address(spec)[0])}`" if spec is not None else "none: undetected"
        print(f"| {jmri_name} | `{name}` | {station} | {address(spec)[0]} | {address(spec)[1]} | {discipline} | {sheet(x, y)} |")


if __name__ == "__main__":
    main(*sys.argv[1:4], tiles="--tiles" in sys.argv)
