#!/usr/bin/env python3
"""A sheet drawn as a project of its own becomes one sheet of a project of several. Run once, 2026-12-05, on the
Radum wye, from the repository root:

    python3 kicad/up-oakland-sub/edits/2026-12-05-join-project.py radum-wye.kicad_sch Radum.kicad_sch UP-Oakland-Sub Radum

Every symbol of a KiCad sheet records the project and the sheet path it is placed under. This rewrites both to the
path kicad/draw_cats_root.py gives the sheet named SHEET, and drops the sheet's own root page entry. Nothing else of
the drawing is touched.
"""
import re, sys
sys.path.insert(0, "kicad")
from draw_cats_segment import sheet_path
src, dst, project, sheet = sys.argv[1:]
t = open(src).read()
own = re.search(r'^\t\(uuid "([^"]+)"\)', t, re.M).group(1)
old = re.search(r'\(project "([^"]+)"\n\s*\(path "/' + own, t).group(1)
n1 = t.count(f'(project "{old}"'); n2 = t.count(f'(path "/{own}"')
t = t.replace(f'(project "{old}"', f'(project "{project}"').replace(f'(path "/{own}"', f'(path "{sheet_path(project, sheet)}"')
t, n3 = re.subn(r'\t\(sheet_instances\n\t\t\(path "/"\n\t\t\t\(page "1"\)\n\t\t\)\n\t\)\n', '', t)
open(dst, "w").write(t); print(f"{old} -> {project}: {n1} projects, {n2} paths, {n3} sheet_instances removed")
