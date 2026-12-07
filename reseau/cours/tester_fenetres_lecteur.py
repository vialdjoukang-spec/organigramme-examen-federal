#!/usr/bin/env python3
"""
tester_fenetres_lecteur.py — Suite de validation Comité 3 (Fenêtres Cliniques #17–#20)
Vérifie :
1. Syntaxe JS via `node --check` sur `fenetres-cliniques.js` ET sur le `<script>` extrait de `lecteur.html` (EXIT 0).
2. Validité JSON de `SCHEMA_FENETRES_CLINIQUES.json` et `sample_fenetres_demo.json`.
3. Exécution fonctionnelle Node.js de `fenetres-cliniques.js` sur :
   - `sample_fenetres_demo.json` (mode natif : #17, #18 5 onglets, #19 par But + 3 modalités dont Imagerie comparée `#b00020` avec bouton « Observer puis voir l'annotation », #20 5 onglets CH avec Buts majeurs en tête + checklist interactive).
   - De vraies fiches SSP auditées existantes au format 14 points (mode synthèse rétro-compatible sans `fenetres_cliniques`).
4. Respect `/obsession` : zéro régression sur `lecteur.html` (Atkinson Hyperlegible Next, variables `--vif`/`--pale`/`--pale2`/`--noir`, `A-/A+`, `VialProg`, `@media print`, zéro `<svg>` pour les images médicales).
"""

import glob
import json
import os
import re
import subprocess
import sys
import tempfile

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LECTEUR_HTML = os.path.join(BASE_DIR, "lecteur.html")
ENGINE_JS = os.path.join(BASE_DIR, "fenetres-cliniques.js")
SCHEMA_JSON = os.path.join(BASE_DIR, "SCHEMA_FENETRES_CLINIQUES.json")
DEMO_JSON = os.path.join(BASE_DIR, "sample_fenetres_demo.json")
IMAGERIE_INDEX_JSON = os.path.join(BASE_DIR, "imagerie_ssp_index.json")
CONSTRUIRE_PY = os.path.join(os.path.dirname(BASE_DIR), "construire_cours_audites.py")
MASTER_SSP_DIR = r"c:\Users\viald\OneDrive\Documents\1_Master_EFMH_Situations_Starting_Point"


def run_node_check(filepath: str, label: str) -> None:
    res = subprocess.run(["node", "--check", filepath], capture_output=True, text=True)
    if res.returncode != 0:
        raise AssertionError(f"node --check FAILED on {label}:\n{res.stderr}\n{res.stdout}")
    print(f"[OK] node --check {label} (EXIT 0)")


def check_lecteur_html() -> None:
    with open(LECTEUR_HTML, encoding="utf-8") as f:
        html = f.read()

    # Vérifications /obsession
    required_markers = [
        "Atkinson Hyperlegible Next",
        "--vif:",
        "--pale:",
        "--pale2:",
        "--noir:",
        "A−",
        "A+",
        "VialProg",
        "@media print",
        'src="fenetres-cliniques.js"',
        "FenetresCliniques.monter(d,fi)",
    ]
    for marker in required_markers:
        assert marker in html, f"Marqueur obligatoire manquant dans lecteur.html : {marker}"

    # Extraire le <script> inline de lecteur.html et le vérifier via node --check
    scripts = re.findall(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", html, flags=re.S | re.I)
    assert len(scripts) >= 1, "Aucun <script> inline trouvé dans lecteur.html"

    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
        tf.write("\n".join(scripts))
        tmp_js = tf.name
    try:
        run_node_check(tmp_js, "lecteur.html (<script> inline extrait)")
    finally:
        if os.path.exists(tmp_js):
            os.remove(tmp_js)


def check_json_files() -> None:
    with open(SCHEMA_JSON, encoding="utf-8") as f:
        schema = json.load(f)
    assert "$defs" in schema and "fenetres_cliniques" in schema.get("properties", {}), "Schéma JSON incomplet"
    for def_name in ("AnamneseSyndromes17", "ExamenPhysiqueIPPA18", "ExplorationsParacliniques19", "PriseEnChargeGlobale20"):
        assert def_name in schema["$defs"], f"Définition manquante dans le schéma : {def_name}"
    print(f"[OK] SCHEMA_FENETRES_CLINIQUES.json valide ({len(schema['$defs'])} définitions)")

    with open(DEMO_JSON, encoding="utf-8") as f:
        demo = json.load(f)
    fc = demo.get("fenetres_cliniques", {})
    for key in ("anamnese_syndromes", "examen_physique_ippa", "explorations_paracliniques", "prise_en_charge_globale"):
        assert key in fc, f"Clé manquante dans sample_fenetres_demo.json : {key}"
    print("[OK] sample_fenetres_demo.json valide (mode natif #17-#20 complet)")

    assert os.path.exists(IMAGERIE_INDEX_JSON), f"Index manquant : {IMAGERIE_INDEX_JSON}"
    raw_idx = open(IMAGERIE_INDEX_JSON, encoding="utf-8").read()
    assert "git:HEAD:" not in raw_idx, "INTERDIT : URL git:HEAD: trouvée dans imagerie_ssp_index.json"
    idx = json.loads(raw_idx)
    ssp_map = idx.get("ssp", {})
    meta = idx.get("_meta", {})
    assert len(ssp_map) == 248, f"Attendu 248 SSP couverts (Jalon 4), trouvé {len(ssp_map)}"
    assert meta.get("total_cliches_uniques", 0) >= 907, f"Attendu >= 907 clichés uniques (833 historiques + 74 Open-Access), trouvé {meta.get('total_cliches_uniques')}"
    assert meta.get("cliches_avec_reperes_extraits", 0) >= 85, "Attendu >= 85 clichés annotés avec repères"
    n_oa_lesions = sum(
        1 for entry in ssp_map.values() for l in (entry.get("lesions_ippa") or []) if str(l.get("id", "")).startswith("OA-C4-")
    )
    n_oa_paires = sum(
        1 for entry in ssp_map.values() for p in (entry.get("paires_imagerie") or []) if str(p.get("id", "")).startswith("OA-C4-")
    )
    assert n_oa_lesions >= 46, f"Attendu >= 46 lésions #18 Open-Access Jalon 4, trouvé {n_oa_lesions}"
    assert n_oa_paires >= 28, f"Attendu >= 28 paires #19 Open-Access Jalon 4, trouvé {n_oa_paires}"
    print(
        f"[OK] imagerie_ssp_index.json valide ({len(ssp_map)}/248 SSP, {meta.get('total_cliches_uniques')} clichés uniques, "
        f"{meta.get('cliches_avec_reperes_extraits')} annotés / {meta.get('reperes_uniques_extraits')} repères, "
        f"Jalon 4: +{n_oa_paires} #19 / +{n_oa_lesions} #18, 0 git:HEAD:)"
    )

    with open(CONSTRUIRE_PY, encoding="utf-8") as f:
        c_src = f.read()
    assert '"imagerie_ssp_index.json"' in c_src, "imagerie_ssp_index.json absent de construire_cours_audites.py"
    print("[OK] construire_cours_audites.py publie imagerie_ssp_index.json")


def find_sample_audited_fiches(limit: int = 5):
    found = []
    if not os.path.isdir(MASTER_SSP_DIR):
        return found
    for root, _dirs, files in os.walk(MASTER_SSP_DIR):
        for fn in files:
            if fn in ("Phase_A.json", "DX.1.json", "DX.2.json"):
                found.append(os.path.join(root, fn))
                if len(found) >= limit:
                    return found
    return found


def find_audited_fiches_for_bridge():
    """Trouve des fiches SSP auditées réelles dont le code_profiles a des paires annotées #19 et des lésions #18."""
    idx = json.load(open(IMAGERIE_INDEX_JSON, encoding="utf-8"))
    ssp_map = idx.get("ssp", {})
    pair_fiche = None
    lesion_fiche = None
    if not os.path.isdir(MASTER_SSP_DIR):
        return []
    for root, _dirs, files in os.walk(MASTER_SSP_DIR):
        if "json_" not in os.path.basename(root).lower() or "auditer" in os.path.basename(root).lower():
            continue
        for fn in sorted(files):
            if fn not in ("Phase_A.json", "DX.1.json"):
                continue
            fp = os.path.join(root, fn)
            try:
                j = json.load(open(fp, encoding="utf-8"))
            except Exception:
                continue
            code = str((j.get("meta") or {}).get("code_profiles") or "").strip()
            entry = ssp_map.get(code)
            if not entry:
                continue
            paires = entry.get("paires_imagerie") or []
            lesions = entry.get("lesions_ippa") or []
            if not pair_fiche and any(p.get("reperes") and (p.get("patho") or {}).get("url") for p in paires):
                pair_fiche = fp
            if not lesion_fiche and any(l.get("url") for l in lesions):
                lesion_fiche = fp
            if pair_fiche and lesion_fiche:
                return [pair_fiche, lesion_fiche]
    return [x for x in (pair_fiche, lesion_fiche) if x]


def run_functional_node_tests() -> None:
    audited = find_sample_audited_fiches(limit=5)
    assert len(audited) >= 2, f"Moins de 2 vraies fiches auditées trouvées dans {MASTER_SSP_DIR}"
    bridge_fiches = find_audited_fiches_for_bridge()
    assert len(bridge_fiches) >= 2, f"Fiches SSP auditées pour le pont C3<->C4 introuvables ({len(bridge_fiches)})"

    node_script = r"""
const fs = require('fs');
const FC = require(process.argv[1]);
const demoPath = process.argv[2];
const auditedPaths = JSON.parse(process.argv[3]);
const indexPath = process.argv[4];
const bridgePaths = JSON.parse(process.argv[5]);

function assert(cond, msg) {
  if (!cond) {
    console.error('ASSERT FAILED:', msg);
    process.exit(1);
  }
}

// 1) Test mode natif sur sample_fenetres_demo.json
const demo = JSON.parse(fs.readFileSync(demoPath, 'utf8'));
const mDemo = FC.preparerModele(demo);
assert(mDemo.anamnese._source === 'natif', 'anamnese doit etre natif');
assert(mDemo.ippa._source === 'natif', 'ippa doit etre natif');
assert(mDemo.explorations._source === 'natif', 'explorations doit etre natif');
assert(mDemo.pec._source === 'natif', 'pec doit etre natif');

const hAnamn = FC.renderAnamneseModal(mDemo.anamnese);
assert(hAnamn.includes('role="tablist"'), 'Anamnese tablist manquant');
assert(/«[^»]+\?\s*»/.test(hAnamn), 'Question patient ECOS manquante');
assert(hAnamn.includes('Syndrome de condensation'), 'Synthese syndromique manquante');

const hIppa = FC.renderIPPAModal(mDemo.ippa);
assert((hIppa.match(/role="tab"/g) || []).length === 5, 'IPPA doit avoir 5 onglets symetriques');
assert(hIppa.includes('1. Inspection') && hIppa.includes('5. Manœuvres spéciales'), 'Labels IPPA incomplets');

const hBut = FC.renderBilanParButModal(mDemo.explorations);
assert(hBut.includes('1re intention') && hBut.includes('Gold standard') && hBut.includes('2e intention'), 'Hierarchie diagnostique incomplete');

const mods = mDemo.explorations.fenetres_modalites;
assert(mods.length === 3, 'Demo doit contenir 3 modalites (fonctionnel, biologie, imagerie)');
const hFonc = FC.renderModaliteModal(mods.find(x => x.type_modalite === 'fonctionnel'));
assert((hFonc.match(/role="tab"/g) || []).length === 4, 'Fonctionnel doit avoir 4 onglets');

const hBio = FC.renderModaliteModal(mods.find(x => x.type_modalite === 'biologie'));
assert((hBio.match(/role="tab"/g) || []).length === 3, 'Biologie doit avoir 3 onglets');
assert(hBio.includes('Syndrome inflammatoire'), 'Tableau syndromes biologiques manquant');

const hImg = FC.renderModaliteModal(mods.find(x => x.type_modalite === 'imagerie'));
assert((hImg.match(/role="tab"/g) || []).length === 4, 'Imagerie doit avoir 4 onglets');
assert(hImg.includes("Observer puis voir l'annotation"), 'Bouton auto-exercice manquant');
assert(hImg.includes('#b00020'), 'Couleur annotation #b00020 manquante');
assert(!/<svg[\s>]/i.test(hImg), 'INTERDIT: balise <svg> detectee dans la fenetre imagerie');

const hPec = FC.renderPECModal(mDemo.pec, 'DEMO_S48');
assert((hPec.match(/role="tab"/g) || []).length === 5, 'PEC globale doit avoir 5 onglets');
assert(hPec.includes('Buts majeurs du traitement'), 'Buts majeurs en tete manquants');
assert(hPec.includes('OPAS') && hPec.includes('Spitex') && hPec.includes('OAC'), 'Ancrages suisses CH manquants');
assert(hPec.includes('type="checkbox"'), 'Checklist interactive de sortie manquante');

console.log('[OK] Mode natif sample_fenetres_demo.json : 100% des assertions #17-#20 passees');

// 2) Test mode retro-compatible (14 points) sur vraies fiches SSP auditees
for (const fp of auditedPaths) {
  const d = JSON.parse(fs.readFileSync(fp, 'utf8'));
  const m = FC.preparerModele(d);
  assert(m.anamnese._source === 'synthese', 'Fiche 14pts doit passer en mode synthese pour anamnese: ' + fp);
  assert(m.ippa._source === 'synthese', 'Fiche 14pts doit passer en mode synthese pour ippa: ' + fp);
  assert(m.explorations._source === 'synthese', 'Fiche 14pts doit passer en mode synthese pour explorations: ' + fp);
  assert(m.pec._source === 'synthese', 'Fiche 14pts doit passer en mode synthese pour pec: ' + fp);

  const a = FC.renderAnamneseModal(m.anamnese);
  const ip = FC.renderIPPAModal(m.ippa);
  const b = FC.renderBilanParButModal(m.explorations);
  const p = FC.renderPECModal(m.pec, 'TEST_RETRO');
  assert((ip.match(/role="tab"/g) || []).length === 5, 'Retro IPPA doit avoir 5 onglets: ' + fp);
  assert((p.match(/role="tab"/g) || []).length === 5, 'Retro PEC doit avoir 5 onglets: ' + fp);
  assert(a.includes('role="tablist"') && b.includes('role="tablist"'), 'Tablists retro manquants: ' + fp);
  for (const mod of m.explorations.fenetres_modalites) {
    const hm = FC.renderModaliteModal(mod);
    assert(!/<svg[\s>]/i.test(hm), 'SVG interdit en mode retro: ' + fp);
  }
}
console.log('[OK] Mode retro-compatible 14 points verifie sur ' + auditedPaths.length + ' vraies fiches SSP auditees');

// 3) Test Pont C3 <-> C4 : injection automatique #19 (paire comparative annotee) + #18 (photo lesion) via setImagerieIndex
const imgIdx = JSON.parse(fs.readFileSync(indexPath, 'utf8'));
FC.setImagerieIndex(imgIdx);
assert(FC.getImagerieIndex() === imgIdx, 'getImagerieIndex doit retourner l index injecte');

let checkedPair = false;
let checkedLesion = false;
for (const fp of bridgePaths) {
  const d = JSON.parse(fs.readFileSync(fp, 'utf8'));
  const m = FC.preparerModele(d);
  const hIppa = FC.renderIPPAModal(m.ippa);
  assert(!/<svg[\s>]/i.test(hIppa), 'SVG interdit dans #18 pont C3<->C4: ' + fp);
  assert(!/<(i|em)[\s>]/i.test(hIppa), 'Italique <i>/<em> interdit dans #18: ' + fp);
  assert(!hIppa.includes('git:HEAD:'), 'git:HEAD: interdit dans #18: ' + fp);
  if (hIppa.includes('fc-lesion-box') && hIppa.includes('https://raw.githubusercontent.com/')) {
    checkedLesion = true;
  }

  const imgMod = (m.explorations.fenetres_modalites || []).find(x => x.type_modalite === 'imagerie');
  if (imgMod) {
    const hImg = FC.renderModaliteModal(imgMod);
    assert(!/<svg[\s>]/i.test(hImg), 'SVG interdit dans #19 pont C3<->C4: ' + fp);
    assert(!/<(i|em)[\s>]/i.test(hImg), 'Italique <i>/<em> interdit dans #19: ' + fp);
    assert(!hImg.includes('git:HEAD:'), 'git:HEAD: interdit dans #19: ' + fp);
    assert(hImg.includes("Observer puis voir l'annotation"), 'Bouton auto-exercice manquant en pont C3<->C4: ' + fp);
    assert(hImg.includes('#b00020'), 'Couleur #b00020 manquante en pont C3<->C4: ' + fp);
    if (hImg.includes('https://raw.githubusercontent.com/') && hImg.includes('fc-repere')) {
      checkedPair = true;
    }
  }
}
assert(checkedPair, 'Aucune paire comparative #19 annotee injectee avec URL raw GitHub sur les fiches SSP auditees');
assert(checkedLesion, 'Aucune photographie clinique de lesion #18 injectee avec URL raw GitHub sur les fiches SSP auditees');
console.log('[OK] Pont C3<->C4 verifie via setImagerieIndex : paire comparative #19 annotee + lesion #18 injectees (0 <svg>, 0 <i>, 0 git:HEAD:)');
"""

    res = subprocess.run(
        ["node", "-e", node_script, ENGINE_JS, DEMO_JSON, json.dumps(audited), IMAGERIE_INDEX_JSON, json.dumps(bridge_fiches)],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if res.returncode != 0:
        raise AssertionError(f"Tests fonctionnels Node FAILED:\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}")
    print(res.stdout.strip())


def main() -> int:
    run_node_check(ENGINE_JS, "fenetres-cliniques.js")
    check_lecteur_html()
    check_json_files()
    run_functional_node_tests()
    print("=== TOUS LES TESTS COMITE 3 PASSENT (EXIT 0) ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())
