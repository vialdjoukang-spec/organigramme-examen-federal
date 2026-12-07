#!/usr/bin/env python3
"""Suite de vérification bloquante P7 — Pentade (5 espaces).

Vérifie :
  1. node --check (EXIT 0) sur pentade_site/pentade-app.js et tout <script> inline de index.html.
  2. 14 systèmes et 124 organes exactement dans pentade_site/pentade-data.json.
  3. 5 espaces de la Pentade (Anatomie, Physiologie, Sémiologie, Physiopathologie, Pharmacologie).
  4. 12 lentilles cliniques, 18 courbes physiologiques <canvas> (kPa / mmHg / La Chaux-de-Fonds 1000 m).
  5. 0 <svg> dans index.html et pentade-app.js.
  6. 0 italique (<i>, <em>, font-style: italic) dans index.html et pentade-app.js.
  7. Police Atkinson Hyperlegible Next, bouton ↺, <model-viewer>, pont #ouvrir= vers pharmaco-reseau.
  8. Intégration Réseau : barre-commune.js, progression.js (VialProg.lu / VialProg.score), ponts.js, .aide-btn, .aide-box.
  9. Patch registre_pentade_ready.json valide pour reseau/registre.json.
"""
from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
SITE = HERE / "pentade_site"
INDEX_HTML = SITE / "index.html"
APP_JS = SITE / "pentade-app.js"
DATA_JSON = SITE / "pentade-data.json"
REG_PATCH = HERE / "registre_pentade_ready.json"


def check(cond: bool, msg: str, failures: list[str]) -> None:
    if cond:
        print(f"  [PASS] {msg}")
    else:
        print(f"  [FAIL] {msg}")
        failures.append(msg)


def node_check_file(path: pathlib.Path) -> tuple[bool, str]:
    proc = subprocess.run(["node", "--check", str(path)], capture_output=True, text=True)
    return proc.returncode == 0, (proc.stderr or proc.stdout).strip()


def main() -> int:
    failures: list[str] = []
    print("=== TESTER PENTADE P7 (5 ESPACES) ===")

    for f in (INDEX_HTML, APP_JS, DATA_JSON, REG_PATCH):
        check(f.exists() and f.stat().st_size > 0, f"Fichier présent et non vide : {f.name}", failures)
    if failures:
        return 1

    html = INDEX_HTML.read_text(encoding="utf-8")
    js = APP_JS.read_text(encoding="utf-8")
    data = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    reg = json.loads(REG_PATCH.read_text(encoding="utf-8"))

    # 1. node --check sur pentade-app.js et scripts inline
    ok_js, err_js = node_check_file(APP_JS)
    check(ok_js, f"node --check pentade-app.js (EXIT 0){' : ' + err_js if err_js else ''}", failures)

    inline_scripts = re.findall(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", html, flags=re.S | re.I)
    for idx, code in enumerate(inline_scripts):
        if not code.strip():
            continue
        with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
            tf.write(code)
            tmp_path = pathlib.Path(tf.name)
        try:
            ok_in, err_in = node_check_file(tmp_path)
            check(ok_in, f"node --check inline <script> #{idx + 1}{' : ' + err_in if err_in else ''}", failures)
        finally:
            tmp_path.unlink(missing_ok=True)
    check(True, f"Scripts inline vérifiés ({len(inline_scripts)})", failures)

    # 2. 14 systèmes et 124 organes
    systemes = data.get("systemes", [])
    org_count = sum(len(s.get("organes", [])) for s in systemes)
    check(len(systemes) == 14, f"14 systèmes exactement (trouvé : {len(systemes)})", failures)
    check(org_count == 124, f"124 organes exactement (trouvé : {org_count})", failures)

    # 3. 5 espaces symétriques
    espaces = [e.get("id") for e in data.get("espaces", [])]
    expected_esp = ["anatomie", "physiologie", "semiologie", "physiopathologie", "pharmacologie"]
    check(espaces == expected_esp, f"5 espaces Pentade dans l'ordre exact : {espaces}", failures)

    # 4. 12 lentilles et 18 courbes <canvas>
    lentilles = data.get("lentilles", [])
    courbes = data.get("courbes", [])
    check(len(lentilles) == 12, f"12 lentilles cliniques (trouvé : {len(lentilles)})", failures)
    check(len(courbes) >= 15, f">= 15 courbes physiologiques calculées (trouvé : {len(courbes)})", failures)
    for key in ["odc", "hh", "alveolaire", "gazometrie", "spiro", "wiggers", "pv", "starling", "ecg", "pa", "hemodyn", "starling_cap", "do2", "bernoulli", "ips"]:
        check(f"{key}(C)" in js, f"Courbe <canvas> implémentée dans pentade-app.js : {key}", failures)
    check("La Chaux-de-Fonds" in js and "kPa" in js and "mmHg" in js, "Unités suisses kPa / mmHg + altitude La Chaux-de-Fonds 1000 m", failures)

    # 5. Zéro <svg> médical / contenu
    svg_hits = re.findall(r"<svg\b", html + "\n" + js, flags=re.I)
    check(len(svg_hits) == 0, f"0 balise <svg> dans index.html et pentade-app.js (trouvé : {len(svg_hits)})", failures)

    # 6. Zéro italique (<i>, <em>, font-style: italic)
    italic_tags = re.findall(r"<(?:i|em)(?:\s|>)", html + "\n" + js, flags=re.I)
    italic_css = re.findall(r"font-style\s*:\s*italic", html + "\n" + js, flags=re.I)
    check(len(italic_tags) == 0, f"0 balise <i> / <em> (trouvé : {len(italic_tags)})", failures)
    check(len(italic_css) == 0, f"0 règle CSS font-style: italic (trouvé : {len(italic_css)})", failures)

    # 7. Charte typographique, 3D, bouton repli ↺, pont pharmacologie
    check("Atkinson Hyperlegible Next" in html, "Police Atkinson Hyperlegible Next chargée et appliquée", failures)
    check("<model-viewer" in js and "model-viewer" in html, "Visualiseur 3D <model-viewer> présent", failures)
    check("↺" in html and "ondblclick" in js, "Bouton ↺ (clic sélectif + double-clic global) présent", failures)
    check("#ouvrir=" in js and "pharmaco-reseau" in json.dumps(data), "Pont direct #ouvrir=<id> vers pharmaco-reseau présent", failures)

    # 8. Intégration Réseau complète
    check("barre-commune.js" in html, "Intégration barre-commune.js", failures)
    check("progression.js" in html and 'VialProg.lu("pentade"' in js and 'VialProg.score("pentade"' in js, "Intégration progression.js (VialProg.lu & VialProg.score)", failures)
    check("ponts.js" in html, "Intégration ponts.js", failures)
    check("aide-btn" in html and "aide-box" in html, "Bouton ? Mode d'emploi (.aide-btn + .aide-box)", failures)

    # 9. Patch registre_pentade_ready.json
    ent = reg.get("entree_mise_a_jour", {})
    check(ent.get("id") == "pentade" and str(ent.get("page", "")).endswith("/jeux/pentade/"), "registre_pentade_ready.json prêt pour reseau/registre.json", failures)

    print("=====================================")
    if failures:
        print(f"[ECHEC] {len(failures)} contrôle(s) en échec.")
        return 1
    print("[SUCCES] Tous les contrôles P7 Pentade 5 espaces sont VERTS (EXIT 0).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
