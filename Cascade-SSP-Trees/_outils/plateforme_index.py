#!/usr/bin/env python3
"""plateforme_index.py — construit le dossier unifié « Plateforme_Lecture_Révision » : un sous-dossier par plateforme,
dans l'ordre des onglets, avec l'index de TOUS ses fichiers JSON (chemin, taille, empreinte, lien direct GitHub).

Les données restent dans leur dépôt d'origine (aucune copie de 390 Mo) ; l'index est régénéré à chaque appel
(cache haché : un domaine dont aucun fichier n'a changé n'est pas réécrit).
  python3 plateforme_index.py            -> écrit Plateforme_Lecture_Révision/0N_<plateforme>/INDEX.{json,md}
"""
import hashlib, json, os, pathlib, sys, urllib.parse

DEPOTS = {"organigramme-examen-federal": pathlib.Path("/home/claude/organigramme-examen-federal"),
          "Jeux_45_Spec": pathlib.Path("/home/claude/Jeux_45_Spec")}
CIBLE = DEPOTS["organigramme-examen-federal"] / "Plateforme_Lecture_Révision"
DOMAINES = [
 ("01_Sciences_fondamentales_Pentade", "🧬", [("Jeux_45_Spec", "projets/lots/1_Tetrade_Fondation"), ("Jeux_45_Spec", "conception/donnees/tetrade")], ["transversales"]),
 ("02_Pharmacologie_systemique", "💊", [("Jeux_45_Spec", "conception/donnees/pharmaco"), ("Jeux_45_Spec", "conception/prototypes/pharmaco-reseau"), ("Jeux_45_Spec", "pipeline_pharmaco_gemini")], []),
 ("03_Cours_SSP_Examen", "🩺", [("organigramme-examen-federal", "1_Master_EFMH_Situations_Starting_Point"), ("organigramme-examen-federal", "Cascade-SSP-Trees"), ("organigramme-examen-federal", "Clinical_Skills_CS_by_Gemini_Extrem_Training")], ["_outils", "_pilotes", "concordance", "staging_cs"]),
 ("04_Paraclinique", "🔬", [("Jeux_45_Spec", "projets/lots/2_Paraclinique"), ("Jeux_45_Spec", "conception/donnees/paraclinique")], []),
 ("05_Sciences_transversales", "⚖️", [("Jeux_45_Spec", "projets/lots/3_Transversal_Discip"), ("Jeux_45_Spec", "conception/donnees/tetrade/transversales")], []),
 ("07_Espace_QCMs", "📝", [("organigramme-examen-federal", "QCM_Espace_IA"), ("organigramme-examen-federal", "reseau/qcm"), ("Jeux_45_Spec", "pipeline_qcm_gemini/sorties_claude"), ("Jeux_45_Spec", "pipeline_qcm_gemini/sorties_valides")], []),
 ("06_Jeu_45_Spec", "🎮", [("Jeux_45_Spec", "projets/lots/4_Jeux_45_Spec"), ("Jeux_45_Spec", "content")], []),
]
lien = lambda d, r: f"https://github.com/vialdjoukang-spec/{d}/blob/main/{urllib.parse.quote(r)}"
dossier = lambda d, r: f"https://github.com/vialdjoukang-spec/{d}/tree/main/{urllib.parse.quote(r)}"

def main():
    for nom, ico, sources, exclus in DOMAINES:
        fichiers, groupes = [], {}
        for depot, base in sources:
            racine = DEPOTS[depot] / base
            if not racine.exists():
                continue
            for f in sorted(racine.rglob("*.json")):
                r = f.relative_to(DEPOTS[depot]).as_posix()
                if any(f"/{e}/" in f"/{r}" for e in exclus) or "/.porte/" in r:
                    continue
                b = f.read_bytes()
                fichiers.append({"depot": depot, "chemin": r, "octets": len(b), "sha": hashlib.sha256(b).hexdigest()[:12], "url": lien(depot, r)})
                g = (depot, f.parent.relative_to(DEPOTS[depot]).as_posix()); groupes[g] = groupes.get(g, 0) + 1
        empreinte = hashlib.sha256("".join(x["sha"] + x["chemin"] for x in fichiers).encode()).hexdigest()[:16]
        out = CIBLE / nom; out.mkdir(parents=True, exist_ok=True); ij = out / "INDEX.json"
        if ij.exists() and json.loads(ij.read_text(encoding="utf-8")).get("empreinte") == empreinte:
            print(f"{nom} : inchangé ({len(fichiers)} JSON) — saut"); continue
        ij.write_text(json.dumps({"plateforme": nom, "empreinte": empreinte, "nombre": len(fichiers),
                                  "sources": [dossier(d, b) for d, b in sources], "fichiers": fichiers}, ensure_ascii=False, indent=0), encoding="utf-8")
        md = [f"# {ico} {nom.split('_', 1)[1].replace('_', ' ')} — tous les JSON ({len(fichiers)})", "",
              "Les fichiers restent dans leur dépôt d'origine ; chaque ligne ouvre le dossier sur GitHub. La liste complète, fichier par fichier, est dans `INDEX.json`.", "",
              "| Dépôt | Dossier | JSON |", "|---|---|---|"]
        md += [f"| {d} | [{r}]({dossier(d, r)}) | {n} |" for (d, r), n in sorted(groupes.items())]
        (out / "INDEX.md").write_text("\n".join(md) + "\n", encoding="utf-8")
        print(f"{nom} : {len(fichiers)} JSON indexés dans {len(groupes)} dossiers")

if __name__ == "__main__":
    main()
