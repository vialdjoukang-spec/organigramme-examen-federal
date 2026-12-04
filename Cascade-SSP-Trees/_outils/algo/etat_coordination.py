"""etat_coordination.py <racine_master> [--sortie DOSSIER]
Écrit, sans jeton, le tableau de coordination entre les cascades/algorithmes et l'audit de Claude Code :
pour chaque SSP qui a une cascade, les fiches utilisées, leur statut d'audit, l'éventuel gabarit caché,
et s'il faut reconstruire la cascade et l'algorithme (fiches plus récentes que le JSON compilé)."""
import json, pathlib, re, sys, time
R = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[sys.argv.index("--sortie") + 1]) if "--sortie" in sys.argv else R / "_coordination_audit_cascades"
OUT.mkdir(exist_ok=True)
# SSP à gabarit caché relevés par l'audit (REPRISE_AUDIT_ETAT_COURANT.md, 2026-12-04)
GABARIT = {35, 36, 37, 38, 39, 133, 156, 157, 195, 208, 211, 213, 214, 215, 216, 217, 218, 222, 223, 224, 225, 226, 227, 228, 248, 221, 229}
reprise = R / "REPRISE_AUDIT_ETAT_COURANT.md"
if reprise.exists():
    m = re.search(r"gabarit caché.*?:(.*?)\.\s", reprise.read_text(encoding="utf-8"), re.S)
    if m: GABARIT |= {int(x) for x in re.findall(r"\b(\d{3})\b", m.group(1))}
SIGNAL = {248: "S-014 ligne L1 générique (charbon activé pour tout toxique)", 133: "S-015 fiches DX.8–DX.17 de gabarit",
          136: "S-016 DX.17 sans tableau Protocole", 137: "S-016 fiches sans Protocole", 138: "S-016 fiches sans Protocole", 139: "S-016 aucune fiche avec Protocole",
          92: "S-004 DX.13–14 sans Protocole", 99: "S-005 DX.13–14 sans Protocole", 39: "S-013 points clés de gabarit, aura"}
lignes = []
for arb in sorted(list(R.glob("*/*/arbre_decisionnel_*")) + list(R.glob("*/*/*/arbre_decisionnel_*"))):
    ssp = arb.parent; m = re.match(r"(\d+)_SSP_", ssp.name)
    if not m or not arb.is_dir(): continue
    num, code = int(m.group(1)), arb.name.replace("arbre_decisionnel_", "")
    fd = sorted(ssp.glob("json_*")); fa = [x for x in fd if "audit" in x.name.lower() and "à_Auditer" not in x.name]
    audite = bool(fa); fd = (fa or fd or [None])[0]
    comp = arb / f"{code}_arbre_decisionnel.json"; algo = arb / f"{code}_algorithme.html"
    t_fiches = max((f.stat().st_mtime for f in fd.glob("*.json")), default=0) if fd else 0
    perime = comp.exists() and t_fiches > comp.stat().st_mtime
    source = ""
    if comp.exists():
        try: source = json.loads(comp.read_text(encoding="utf-8"))["ssp"].get("source_dossier", "")
        except Exception: source = "?"
    mauvaise_source = audite and "à_Auditer" in source
    lignes.append({"ssp": num, "code": code, "fiches": fd.name if fd else None, "audite": audite, "gabarit_cache": num in GABARIT,
                   "algorithme": algo.exists(), "a_reconstruire": perime or mauvaise_source, "signalement": SIGNAL.get(num, "")})
(OUT / "etat_cascades.json").write_text(json.dumps(lignes, ensure_ascii=False, indent=1), encoding="utf-8")
def liste(f): return ", ".join(f"{x['ssp']:03d}" for x in lignes if f(x)) or "aucun"
md = f"""# État des cascades et algorithmes pour l'audit · {time.strftime('%Y-%m-%d %H:%M')}

Ce tableau est produit sans jeton par `etat_coordination.py`. Relance-le après chaque SSP audité.

| Indicateur | SSP |
|---|---|
| Cascade et algorithme bâtis sur des fiches **auditées** | {liste(lambda x: x['audite'])} |
| Bâtis sur des fiches **non auditées** (contenu provisoire) | {liste(lambda x: not x['audite'])} |
| **Gabarit caché** selon l'audit : la cascade repose sur des fiches creuses | {liste(lambda x: x['gabarit_cache'])} |
| **À reconstruire maintenant** (fiches modifiées après la compilation, ou fiches auditées non utilisées) | {liste(lambda x: x['a_reconstruire'])} |
| Signalements ouverts (SIGNALEMENTS_CASCADES.md) | {"; ".join(f"{x['ssp']:03d} : {x['signalement']}" for x in lignes if x['signalement']) or "aucun"} |
"""
(OUT / "ETAT_CASCADES_POUR_AUDIT.md").write_text(md, encoding="utf-8")
print(f"{len(lignes)} SSP · auditées {sum(x['audite'] for x in lignes)} · gabarit {sum(x['gabarit_cache'] for x in lignes)} · à reconstruire {sum(x['a_reconstruire'] for x in lignes)} -> {OUT}")
