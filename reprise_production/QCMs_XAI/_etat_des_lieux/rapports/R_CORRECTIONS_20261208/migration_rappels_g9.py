# Étape 2 (08.12.2026) : migration des rappels G/tour9 du format liste [terme, survol, [sources]] vers le format du schéma
# {terme, survol, fenetre, sources}. Contenu inchangé ; fenetre = copie de survol (aucun texte nouveau).
# Idempotent : repart des sauvegardes avant_migration_rappels_20261208_vagueNN_qcm.json.
import json, sys
for n in ("02", "03", "04", "05"):
    src = f"G/tour9/avant_migration_rappels_20261208_vague{n}_qcm.json"; dst = f"G/tour9/vague{n}_qcm.json"
    d = json.load(open(src, encoding="utf-8")); k = 0
    for it in d:
        r = it.get("rappels")
        if isinstance(r, list) and r and all(isinstance(x, list) for x in r):
            new = []
            for t, sv, so in r:
                new.append({"terme": t, "survol": sv, "fenetre": sv, "sources": so}); 
            it["rappels"] = new; k += 1
    open(dst, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1) + "\n"); print(n, "items migrés", k)
