#!/usr/bin/env python3
"""Génère 5 captures d'écran PNG haute résolution de la plateforme CS via Edge headless
+ écrit manifest_captures_cs.json pour alimenter captures_cs/catalogue_captures_cs.html."""

from __future__ import annotations

import functools
import http.server
import json
import socketserver
import subprocess
import threading
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CAP_DIR = ROOT / "captures_cs"
CAP_DIR.mkdir(parents=True, exist_ok=True)
EDGE_EXE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")

VIEWS = [
    ("01_coach_adaptatif_vial.png", "1. Coach Adaptatif (Suivi par Épreuve)", "view=coach", "Tableau de bord analytique, cible 3 000 Épreuves de 12 postes et alertes chrono."),
    ("02_socle_theorique_suisse.png", "2. Socle Théorique Suisse & Top Stats CH", "view=theorie", "Risques Psy→Somatique, 9 mnémotechniques, Top 10 stats suisses et droit CH."),
    ("03_epreuves_blanches_12_stations.png", "3. Épreuves Blanches (12 Postes · Zéro Spoiler)", "view=epreuves", "Épreuves officielles individualisées par 12 postes sans aucun diagnostic révélé à l'avance."),
    ("04_simulateur_porte_verrouillee.png", "4. Simulateur Porte (Mode Aveugle)", "view=sim", "Consigne porte candidate étanche — diagnostic et solution verrouillés avant fin d'exercice."),
    ("05_solution_verrou_grille_iml.png", "5. Garde-Fou Solution Verrouillée", "view=sim&stab=grille", "Écran bloquant l'accès anticipé au diagnostic, à la solution et à la grille IML."),
    ("06_atlas_3d_obsidian_asm.png", "6. Atlas 3D Humain Réel (GLB) & Obsidian A-S-M", "view=atlas", "Corps humain 3D anatomique réel 360°, 3 823+ diagnostics PROFILES/SSP et cartes A→S→M."),
]


def main() -> int:
    st = json.loads((ROOT / "data" / "stations_master.json").read_text(encoding="utf-8"))
    nb_stations = len(st.get("stations", []))

    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(ROOT), **kwargs)
        def log_message(self, format, *args):
            pass

    with socketserver.TCPServer(("127.0.0.1", 0), QuietHandler) as httpd:
        port = httpd.server_address[1]
        th = threading.Thread(target=httpd.serve_forever, daemon=True)
        th.start()

        entries = []
        for fname, title, qs, desc in VIEWS:
            out_png = CAP_DIR / fname
            url = f"http://127.0.0.1:{port}/app/index.html?{qs}"
            cmd = [
                str(EDGE_EXE),
                "--headless",
                "--disable-gpu",
                "--hide-scrollbars",
                "--window-size=1440,2200",
                "--virtual-time-budget=9000",
                f"--screenshot={out_png}",
                url,
            ]
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
            if res.returncode != 0 or not out_png.exists() or out_png.stat().st_size < 30_000:
                raise RuntimeError(f"Capture echouee pour {fname}: {res.stderr}")
            entries.append({
                "filename": fname,
                "titre": title,
                "description": desc,
                "url_query": qs,
                "size_bytes": out_png.stat().st_size,
                "width": 1440,
                "height": 2200,
            })
            print(f"[OK PNG] {fname}: {out_png.stat().st_size // 1024} Ko", flush=True)

        httpd.shutdown()

    manifest = {
        "genere_le": datetime.now(timezone.utc).isoformat(),
        "nb_stations_actives": nb_stations,
        "captures": entries,
    }
    mf_path = CAP_DIR / "manifest_captures_cs.json"
    mf_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"[OK MANIFEST] {mf_path} ({len(entries)} captures, {nb_stations} stations)", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
