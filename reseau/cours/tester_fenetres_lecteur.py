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
REPO_ROOT = os.path.dirname(os.path.dirname(BASE_DIR))
CATALOG_248_JSON = os.path.join(REPO_ROOT, "Plateforme_Lecture_Révision", "03_Cours_SSP_Examen", "CATALOG_248.json")
COURS_INDIV_HTML = os.path.join(REPO_ROOT, "Plateforme_Lecture_Révision", "03_Cours_SSP_Examen", "cours_ssp_individuel.html")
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


def check_cours_individuel_html() -> None:
    assert os.path.exists(COURS_INDIV_HTML), f"Fichier manquant : {COURS_INDIV_HTML}"
    with open(COURS_INDIV_HTML, encoding="utf-8") as f:
        html = f.read()

    for marker in (
        "Atkinson Hyperlegible Next",
        "FENETRES_CLINIQUES_BASE_URL",
        "fenetres-cliniques.js",
        "FenetresCliniques.monter(d, dd)",
    ):
        assert marker in html, f"Marqueur obligatoire manquant dans cours_ssp_individuel.html : {marker}"

    scripts = re.findall(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", html, flags=re.S | re.I)
    assert len(scripts) >= 1, "Aucun <script> inline trouvé dans cours_ssp_individuel.html"

    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
        tf.write("\n;\n".join(scripts))
        tmp_js = tf.name
    try:
        run_node_check(tmp_js, "cours_ssp_individuel.html (<script> inline extrait)")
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
    assert '"fenetres_ssp"' in c_src and '"media_clinique_fenetres"' in c_src, "fenetres_ssp / media_clinique_fenetres absents de construire_cours_audites.py"
    print("[OK] construire_cours_audites.py publie imagerie_ssp_index.json + fenetres_ssp/ + media_clinique_fenetres/")

    if os.path.exists(CATALOG_248_JSON):
        cat = json.load(open(CATALOG_248_JSON, encoding="utf-8"))
        assert cat.get("schema") == "efmh-catalog-248-v2", f"Schema CATALOG_248 invalide: {cat.get('schema')}"
        ssp_list = cat.get("ssp") or []
        assert len(ssp_list) == 248, f"CATALOG_248 attendu 248 SSP, trouvé {len(ssp_list)}"
        null_codes = [s.get("num") for s in ssp_list if not s.get("code")]
        assert len(null_codes) == 0, f"CATALOG_248 contient {len(null_codes)} code: null ({null_codes[:5]})"
        stats = cat.get("stats") or {}
        assert stats.get("ssp_audites", 0) == 248, f"CATALOG_248 attendu 248 ssp_audites, trouvé {stats.get('ssp_audites')}"
        assert stats.get("ssp_clos_100", 0) == 248, f"CATALOG_248 attendu 248 ssp_clos_100, trouvé {stats.get('ssp_clos_100')}"
        assert stats.get("fiches_orange", 0) == 0, f"CATALOG_248 fiches_orange != 0: {stats.get('fiches_orange')}"
        assert stats.get("fiches_rouge", 0) == 0, f"CATALOG_248 fiches_rouge != 0: {stats.get('fiches_rouge')}"
        print(
            f"[OK] CATALOG_248.json valide (248/248 SSP audités & clos 100%, "
            f"{stats.get('fiches_vertes')}/{stats.get('fiches_total')} fiches VERTES, 0 ORANGE, 0 ROUGE, 0 code:null)"
        )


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


def load_head_newly_merged_fiches(limit: int = 24):
    """Charge un échantillon élargi de fiches SSP auditées depuis git HEAD via cat-file --batch (zéro hydratation OneDrive)."""
    try:
        out = subprocess.check_output(
            [
                "git", "-C", REPO_ROOT, "-c", "core.quotePath=false",
                "--no-optional-locks", "--no-lazy-fetch",
                "ls-tree", "-r", "HEAD", "--", "1_Master_EFMH_Situations_Starting_Point",
            ],
            text=True,
            encoding="utf-8",
            stderr=subprocess.DEVNULL,
        )
    except Exception:
        return []

    candidates = []
    for line in out.splitlines():
        if "\t" not in line:
            continue
        meta, path = line.split("\t", 1)
        if not path.endswith(".json") or "auditer" in path.lower() or "json_" not in path.lower():
            continue
        bn = path.rsplit("/", 1)[-1]
        if bn not in ("Phase_A.json", "DX.1.json"):
            continue
        m = re.search(r"/(\d+)_SSP_", path)
        if not m:
            continue
        ssp_num = int(m.group(1))
        oid = meta.split()[2]
        candidates.append((ssp_num, bn, path, oid))

    # Sélectionner en priorité les SSP finaux (040, 139, 141 + 234..248) puis les plus élevés parmi les blobs locaux
    priority_final = {40, 139, 141} | set(range(234, 249))
    candidates.sort(key=lambda x: (0 if x[0] in priority_final else 1, -x[0], 0 if x[1] == "Phase_A.json" else 1))
    # Filtrer d'abord les oids présents localement (partial clone --no-lazy-fetch)
    chk = subprocess.Popen(
        ["git", "-C", REPO_ROOT, "--no-optional-locks", "--no-lazy-fetch", "cat-file", "--batch-check"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    )
    chk_out, _ = chk.communicate("".join(f"{c[3]}\n" for c in candidates).encode("utf-8"))
    chk_lines = chk_out.decode("utf-8").splitlines()

    selected = []
    seen_ssp = set()
    for (ssp_num, bn, path, oid), status_line in zip(candidates, chk_lines):
        if status_line.endswith(" missing") or ssp_num in seen_ssp:
            continue
        seen_ssp.add(ssp_num)
        selected.append((ssp_num, path, oid))
        if len(selected) >= limit:
            break

    if not selected:
        return []

    proc = subprocess.Popen(
        ["git", "-C", REPO_ROOT, "--no-optional-locks", "--no-lazy-fetch", "cat-file", "--batch"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    )
    stdin_bytes = "".join(f"{oid}\n" for _, _, oid in selected).encode("utf-8")
    stdout_bytes, _ = proc.communicate(stdin_bytes)
    if proc.returncode != 0:
        return []

    loaded = []
    pos = 0
    for ssp_num, path, _oid in selected:
        nl = stdout_bytes.index(b"\n", pos)
        header = stdout_bytes[pos:nl].decode("utf-8")
        pos = nl + 1
        parts = header.split()
        if len(parts) < 3 or parts[1] == "missing":
            continue
        size = int(parts[2])
        raw = stdout_bytes[pos:pos + size]
        pos += size + 1
        try:
            loaded.append({"ssp_num": ssp_num, "path": path, "data": json.loads(raw.decode("utf-8"))})
        except Exception:
            continue
    return loaded


def run_functional_node_tests() -> None:
    audited = find_sample_audited_fiches(limit=5)
    assert len(audited) >= 2, f"Moins de 2 vraies fiches auditées trouvées dans {MASTER_SSP_DIR}"
    bridge_fiches = find_audited_fiches_for_bridge()
    assert len(bridge_fiches) >= 2, f"Fiches SSP auditées pour le pont C3<->C4 introuvables ({len(bridge_fiches)})"
    head_sample = load_head_newly_merged_fiches(limit=24)
    assert len(head_sample) >= 15, f"Échantillon HEAD insuffisant ({len(head_sample)} fiches)"

    with tempfile.NamedTemporaryFile("w", suffix=".json", encoding="utf-8", delete=False) as tf_head:
        json.dump(head_sample, tf_head, ensure_ascii=False)
        head_sample_path = tf_head.name

    node_script = r"""
const fs = require('fs');
const FC = require(process.argv[1]);
const demoPath = process.argv[2];
const auditedPaths = JSON.parse(process.argv[3]);
const indexPath = process.argv[4];
const bridgePaths = JSON.parse(process.argv[5]);
const headSamplePath = process.argv[6];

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
assert((hAnamn.match(/role="tab"/g) || []).length === 4, 'Anamnese v2 doit avoir 4 onglets symetriques');
assert(/«[^»]+\?\s*»/.test(hAnamn), 'Question patient ECOS manquante');
assert(hAnamn.includes('Variante atypique') && hAnamn.includes('Gériatrie'), 'Onglet 2 formes atypiques/terrains manquant');
assert(hAnamn.includes('Syndrome de condensation'), 'Synthese syndromique manquante');
assert(!/<(i|em|svg)[\s>]/i.test(hAnamn), 'Balise interdite dans #17');

const hIppa = FC.renderIPPAModal(mDemo.ippa);
assert((hIppa.match(/role="tab"/g) || []).length === 5, 'IPPA doit avoir 5 onglets symetriques');
assert(hIppa.includes('1. Inspection') && hIppa.includes('5. Manœuvres spéciales'), 'Labels IPPA incomplets');
assert(hIppa.includes('data-fc-zoom') && hIppa.includes('fc-galerie-grid'), 'Galerie multi-cliches + lightbox #18 manquante');
assert(!/<(i|em|svg)[\s>]/i.test(hIppa), 'Balise interdite dans #18');

const hBut = FC.renderBilanParButModal(mDemo.explorations);
assert(hBut.includes('1re intention') && hBut.includes('Gold standard') && hBut.includes('2e intention'), 'Hierarchie diagnostique incomplete');

const hMod6 = FC.renderExplorationsModalitesV2Modal(mDemo.explorations);
assert((hMod6.match(/role="tab"/g) || []).length === 6, '#19 v2 doit avoir 6 onglets de modalites symetriques');
assert(hMod6.includes('Biologie sanguine') && hMod6.includes('Liquide pleural') && hMod6.includes('TEP-FDG') && hMod6.includes('Bronchoscopie') && hMod6.includes('ECG 12') && hMod6.includes('LAGH'), '#19 v2 6 domaines incomplets');
assert(!/<(i|em|svg)[\s>]/i.test(hMod6), 'Balise interdite dans #19 v2 6 modalites');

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
assert(hPec.includes('data-fc-disc-filter') && hPec.includes('data-fc-freq-filter') && hPec.includes('rare_haut_rendement'), 'Tableau filtrable 19 disciplines A->S manquant dans #20');
assert(hPec.includes('type="checkbox"'), 'Checklist interactive de sortie manquante');
assert(!/<(i|em|svg)[\s>]/i.test(hPec), 'Balise interdite dans #20');

// 1b) Test shard lazy-loaded v2 (setShardCache + resolveMediaUrl)
FC.setShardCache('G1', {
  schema: 'efmh-fenetres-ssp-v2',
  code: 'G1',
  fiches: {
    Phase_A: {
      anamnese_syndromes: {
        triplets_questions: [{ signe: 'Asthénie', question_patient: '« Depuis quand ressentez-vous cette fatigue ? »', mecanisme: 'Test shard v2', justification: 'Orientation' }],
        variantes_atypiques_terrains: [{ terrain: 'Pédiatrie', presentation_atypique: 'Irritabilité', piege_raisonnement: 'Banalisation', element_discriminant: 'Cassure pondérale', mecanisme: 'Métabolique' }]
      },
      examen_physique_ippa: {
        onglets: {
          inspection: {
            position_patient: 'Assis',
            signes_positifs_negatifs: [{ signe: 'Pâleur conjonctivale', type: 'positif' }],
            galerie_lesions: [{ url: './media_clinique_fenetres/test_ia.png', titre_signe: 'Pâleur', source_type: 'ia_photorealiste' }]
          }
        }
      }
    }
  }
});
const mShard = FC.preparerModele({ meta: { code_profiles: 'G1', titre: 'Fatigue' }, sections: [] }, { id: 'Phase_A' });
assert(mShard.anamnese._source === 'shard_v2', 'Shard v2 non charge pour anamnese');
assert(mShard.ippa._source === 'shard_v2', 'Shard v2 non charge pour ippa');
const hShardIppa = FC.renderIPPAModal(mShard.ippa);
assert(hShardIppa.includes('./media_clinique_fenetres/test_ia.png') && hShardIppa.includes('Illustration photoréaliste IA'), 'Resolution media_clinique_fenetres ou badge IA manquant');
FC.setShardCache('G1', null);

console.log('[OK] Mode natif v2 + shard v2 (sample_fenetres_demo.json) : 100% des assertions #17-#20 passees');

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
  if (hIppa.includes('fc-lesion-box') && (hIppa.includes('https://') || hIppa.includes('media_clinique_fenetres/'))) {
    assert(!/\.svg(\?|"|')/i.test(hIppa), 'SVG interdit dans #18 pont C3<->C4: ' + fp);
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
    if ((hImg.includes('https://') || hImg.includes('media_clinique_fenetres/')) && hImg.includes('fc-repere')) {
      checkedPair = true;
    }
  }
}
assert(checkedPair, 'Aucune paire comparative #19 annotee injectee avec URL valide sur les fiches SSP auditees');
assert(checkedLesion, 'Aucune photographie clinique de lesion #18 injectee avec URL valide sur les fiches SSP auditees');
console.log('[OK] Pont C3<->C4 verifie via setImagerieIndex : paire comparative #19 annotee + lesion #18 injectees (0 <svg>, 0 <i>, 0 git:HEAD:)');

// 4) Validation élargie sur échantillon des SSP nouvellement fusionnés dans git HEAD
const headSample = JSON.parse(fs.readFileSync(headSamplePath, 'utf8'));
let headPairs = 0;
let headLesions = 0;
for (const item of headSample) {
  const m = FC.preparerModele(item.data);
  const hAnamn = FC.renderAnamneseModal(m.anamnese);
  const hIppa = FC.renderIPPAModal(m.ippa);
  const hBut = FC.renderBilanParButModal(m.explorations);
  const hPec = FC.renderPECModal(m.pec, 'HEAD_' + item.ssp_num);

  assert(hAnamn.includes('role="tablist"') && !/<svg[\s>]/i.test(hAnamn) && !hAnamn.includes('git:HEAD:'), '#17 invalide sur HEAD ' + item.path);
  assert((hIppa.match(/role="tab"/g) || []).length === 5 && !/<svg[\s>]/i.test(hIppa) && !/<(i|em)[\s>]/i.test(hIppa) && !hIppa.includes('git:HEAD:'), '#18 invalide sur HEAD ' + item.path);
  assert(hBut.includes('role="tablist"') && !/<svg[\s>]/i.test(hBut) && !hBut.includes('git:HEAD:'), '#19 bilan par but invalide sur HEAD ' + item.path);
  assert((hPec.match(/role="tab"/g) || []).length === 5 && hPec.includes('type="checkbox"') && !/<svg[\s>]/i.test(hPec) && !hPec.includes('git:HEAD:'), '#20 invalide sur HEAD ' + item.path);

  if (hIppa.includes('fc-lesion-box')) headLesions++;
  for (const mod of (m.explorations.fenetres_modalites || [])) {
    const hm = FC.renderModaliteModal(mod);
    assert(!/<svg[\s>]/i.test(hm) && !/<(i|em)[\s>]/i.test(hm) && !hm.includes('git:HEAD:'), '#19 modalite invalide sur HEAD ' + item.path);
    if (mod.type_modalite === 'imagerie' && hm.includes('fc-repere')) {
      assert(hm.includes("Observer puis voir l'annotation") && hm.includes('#b00020'), '#19 imagerie comparee incomplete sur HEAD ' + item.path);
      headPairs++;
    }
  }
}
const nums = headSample.map(x => x.ssp_num).sort((a,b) => a - b);
console.log('[OK] Échantillon élargi git HEAD validé : ' + headSample.length + ' SSP fusionnés (SSP_' + nums[0] + '..SSP_' + nums[nums.length-1] + '), #17-#20 100% PASS, ' + headLesions + ' lésions #18 + ' + headPairs + ' paires annotées #19 injectées');
"""

    try:
        res = subprocess.run(
            ["node", "-e", node_script, ENGINE_JS, DEMO_JSON, json.dumps(audited), IMAGERIE_INDEX_JSON, json.dumps(bridge_fiches), head_sample_path],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
    finally:
        if os.path.exists(head_sample_path):
            os.remove(head_sample_path)
    if res.returncode != 0:
        raise AssertionError(f"Tests fonctionnels Node FAILED:\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}")
    print(res.stdout.strip())


def main() -> int:
    run_node_check(ENGINE_JS, "fenetres-cliniques.js")
    check_lecteur_html()
    check_cours_individuel_html()
    check_json_files()
    run_functional_node_tests()
    print("=== TOUS LES TESTS COMITE 3 v2.0 PASSENT (EXIT 0) ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())
