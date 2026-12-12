"""Radum's nine masts move from the project's own library to Railroad-Trackplan, and the project's library goes.

The Railroad library's masts carry `signal`, `direction` and `heads` since 2026-12-05, so the wye sheet no longer
needs its own copies. Each placed mast keeps its fields and its place; only its `lib_id` changes. The sheet's
embedded copies of the two symbols are replaced by the library's, taken from Hearst.kicad_sch, which embeds them
as KiCad itself wrote them. The pinned library is dropped from the project file, and Radum-Trackplan.kicad_sym and
sym-lib-table are deleted.

Run once, with KiCad closed, from this project's folder:  python3 edits/2026-12-05-radum-masts-to-library.py
"""
import glob, os, re, sys

def block(text, start):
    depth = 0
    for at in range(start, len(text)):
        depth += {"(": 1, ")": -1}.get(text[at], 0)
        if depth == 0:
            return text[start:at + 1]

if glob.glob("~*.lck"):
    sys.exit("KiCad has the project open: close it first")
radum, hearst = open("Radum.kicad_sch").read(), open("Hearst.kicad_sch").read()
for kind in ("Single", "Double"):
    old = block(radum, radum.index(f'(symbol "Radum-Trackplan:Signal Mast {kind}"'))
    new = block(hearst, hearst.index(f'(symbol "Railroad-Trackplan:Signal Mast {kind}"'))
    radum = radum.replace(old, new)
radum, moved = re.subn(r'\(lib_id "Radum-Trackplan:(Signal Mast (?:Single|Double))"\)', r'(lib_id "Railroad-Trackplan:\1")', radum)
if "Radum-Trackplan" in radum:
    sys.exit("something on the sheet still names Radum-Trackplan")
open("Radum.kicad_sch", "w").write(radum)
project = open("UP-Oakland-Sub.kicad_pro").read()
project, n = re.subn(r'("pinned_symbol_libs": )\[\s*"Radum-Trackplan"\s*\]', r"\1[]", project)
open("UP-Oakland-Sub.kicad_pro", "w").write(project)
for name in ("Radum-Trackplan.kicad_sym", "sym-lib-table"):
    os.remove(name)
print(f"{moved} masts moved to Railroad-Trackplan; pinned library dropped: {bool(n)}")
