#!/usr/bin/env python3
"""image_cascade.py <n> [...] — capture PNG de l'algorithme de chaque SSP (vue d'ensemble), pour le chat."""
import glob, sys, pathlib
from playwright.sync_api import sync_playwright
T = "/home/claude/organigramme-examen-federal/Cascade-SSP-Trees"
out = pathlib.Path("/mnt/user-data/outputs/images"); out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1400, "height": 900})
    for n in sys.argv[1:]:
        f = glob.glob(f"{T}/*/**/{int(n):03d}_SSP_*/*_algorithme.html", recursive=True)
        if not f: print(f"{n}: absent"); continue
        pg.goto("file://" + f[0]); pg.wait_for_timeout(800)
        code = pathlib.Path(f[0]).name.replace("_algorithme.html", "")
        png = out / f"SSP_{int(n):03d}_{code}.png"; pg.screenshot(path=str(png), full_page=True); print(png)
    b.close()
