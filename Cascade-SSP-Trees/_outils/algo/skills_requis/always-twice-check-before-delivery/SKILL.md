---
name: "always-twice-check-before-delivery"
description: "OBLIGATOIRE et BLOQUANT juste avant toute livraison (courriel, brouillon, pièce jointe, PDF, adresse, chiffre, lien) : double contrôle sur la source primaire, verrou codé ; renforcé en situation à haut risque."
---

# Always-twice-check-before-delivery

Une erreur livrée coûte plus qu'une minute de vérification : elle fait perdre la confiance, déclenche des corrections en chaîne et peut faire partir un dossier incomplet. Une fausse alerte coûte autant : le 25.11.2026, un affichage de recherche Gmail a montré « danieldiaz@ » et « lucarampa@ » sans point, alors que les en-têtes réels portaient bien le point. Ce skill impose deux passes avant de livrer **ou d'alerter**, et un verrou codé qui bloque la livraison tant qu'elles ne sont pas vertes.

## Verrou obligatoire (règle de blocage interne)
Ce skill est **obligatoire** juste avant toute livraison, et il est **bloquant** : sans verrou vert, rien ne part, rien n'est annoncé comme prêt, aucune alerte n'est émise. Le risque est **élevé** dès qu'une erreur peut coûter cher à l'utilisateur ou le blesser : candidature, courriel à un tiers, document officiel, chiffre médical ou financier, décision qui l'engage, message lu dans un moment de stress. Raison : une erreur dans ces situations abîme la confiance et la sérénité de l'utilisateur, bien au-delà de la minute qu'aurait coûté le contrôle.

Procédure :
1. Écris le script ci-dessous dans `/tmp/verrou_livraison.py` (s'il n'y est pas déjà).
2. Remplis un `controle.json` : exigences cochées (passe 1), contrôles avec `attendu`, `passe1`, `passe2` et `source_passe2` (la source primaire réellement lue), fichiers avec leur sha256 attendu, et pour un brouillon Gmail le fichier `get_draft` RAW avec les destinataires et pièces attendus.
3. Lance `python3 /tmp/verrou_livraison.py controle.json`.
4. Code 1 (🟥 LIVRAISON BLOQUÉE) : corrige, puis relance. Code 0 (🟩) : livre, et mets le tableau d'audit dans la réponse.

Le script refuse une passe 2 fondée sur un affichage (`search_threads`, aperçu, snippet, mémoire, capture) : c'est exactement l'erreur du 25.11.2026. Il refuse aussi une pièce manquante, différente ou inattendue dans un brouillon. Testé le 25.11.2026 sur le vrai brouillon de complément RDA : vert quand tout concorde, bloqué quand l'adresse vient de l'aperçu de recherche.

```python
#!/usr/bin/env python3
"""Verrou de livraison : bloque toute remise tant que le double contrôle n'est pas vert.
Usage : python3 verrou_livraison.py controle.json
Sortie 0 = LIVRAISON AUTORISÉE ; sortie 1 = LIVRAISON BLOQUÉE (motifs listés).

controle.json :
{
  "livrable": "Brouillon complément RDA",
  "risque": "eleve" | "normal",
  "exigences": [ {"texte": "...", "passe1": true} ],
  "controles": [ {"element": "Destinataire", "attendu": "a@b.ch",
                  "passe1": "a@b.ch", "passe2": "a@b.ch",
                  "source_passe2": "get_message en-tête To"} ],
  "fichiers": [ {"nom": "x.pdf", "chemin": "/abs/x.pdf", "sha256_attendu": "..."} ],
  "brouillon_raw": "/chemin/get_draft_RAW.txt",   (optionnel)
  "brouillon_attendu": {"to": ["a@b.ch"], "cc": [], "pieces": {"x.pdf": "sha256"}}
}
"""
import base64, email, hashlib, json, sys
from email.header import decode_header, make_header

AFFICHAGES_INTERDITS = ("search_threads", "aperçu", "apercu", "snippet", "mémoire", "memoire", "capture")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def norm(v):
    return sorted(x.strip().lower() for x in v) if isinstance(v, list) else str(v).strip().lower()


def lire_brouillon(raw_path):
    raw = json.loads(open(raw_path, encoding="utf-8").read())["raw"]
    m = email.message_from_bytes(base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4)))
    adr = lambda h: [a.strip().lower() for a in (m.get(h) or "").replace(";", ",").split(",") if a.strip()]
    pieces = {}
    for p in m.walk():
        fn = p.get_filename()
        if fn:
            pieces[str(make_header(decode_header(fn)))] = hashlib.sha256(p.get_payload(decode=True)).hexdigest()
    return {"to": adr("To"), "cc": adr("Cc"), "pieces": pieces}


def main(path):
    c = json.load(open(path, encoding="utf-8"))
    motifs, lignes = [], []
    eleve = c.get("risque", "normal") == "eleve"

    for e in c.get("exigences", []):
        ok = e.get("passe1") is True
        lignes.append(("Exigence", e["texte"], ok))
        if not ok:
            motifs.append(f"Exigence non cochée : {e['texte']}")

    for k in c.get("controles", []):
        a, p1, p2 = norm(k["attendu"]), norm(k.get("passe1", "")), norm(k.get("passe2", ""))
        src = (k.get("source_passe2") or "").lower()
        ok = a == p1 == p2 and p2 != ""
        if not src:
            ok = False; motifs.append(f"{k['element']} : source de la passe 2 absente")
        elif any(w in src for w in AFFICHAGES_INTERDITS):
            ok = False; motifs.append(f"{k['element']} : passe 2 faite sur un affichage ({src}), pas sur la source primaire")
        if a != p1 or a != p2:
            motifs.append(f"{k['element']} : attendu {a} / passe1 {p1} / passe2 {p2}")
        lignes.append(("Contrôle", k["element"], ok))

    for f in c.get("fichiers", []):
        try:
            got = sha(f["chemin"]); ok = got == f["sha256_attendu"]
        except OSError:
            got, ok = "introuvable", False
        lignes.append(("Fichier", f["nom"], ok))
        if not ok:
            motifs.append(f"Fichier {f['nom']} : sha256 {got[:16]} ≠ attendu {f['sha256_attendu'][:16]}")

    if c.get("brouillon_raw"):
        try:
            b = lire_brouillon(c["brouillon_raw"]); att = c.get("brouillon_attendu", {})
            for champ in ("to", "cc"):
                if champ in att:
                    ok = norm(att[champ]) == norm(b[champ]); lignes.append(("Brouillon", champ, ok))
                    if not ok:
                        motifs.append(f"Brouillon {champ} : {b[champ]} ≠ {att[champ]}")
            for nom, h in att.get("pieces", {}).items():
                ok = b["pieces"].get(nom) == h; lignes.append(("Pièce", nom, ok))
                if not ok:
                    motifs.append(f"Pièce {nom} absente ou différente dans le brouillon")
            extra = set(b["pieces"]) - set(att.get("pieces", {}))
            if extra:
                motifs.append(f"Pièces inattendues dans le brouillon : {sorted(extra)}")
        except Exception as ex:
            motifs.append(f"Brouillon illisible : {ex}")

    if eleve and not c.get("controles") and not c.get("brouillon_raw"):
        motifs.append("Risque élevé : aucun contrôle sur source primaire déclaré")

    print(f"Livrable : {c.get('livrable','?')} · risque {c.get('risque','normal')}")
    for t, n, ok in lignes:
        print(f"  {'✅' if ok else '❌'} {t} · {n}")
    if motifs:
        print("🟥 LIVRAISON BLOQUÉE")
        for m in motifs:
            print("  - " + m)
        return 1
    print("🟩 LIVRAISON AUTORISÉE (double contrôle vert)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
```

## Règle d'or : la source primaire, jamais l'affichage
| À vérifier | Source primaire | Affichage trompeur à ne pas croire seul |
|---|---|---|
| Destinataire d'un courriel envoyé | `get_message` (en-tête To/Cc) | aperçu de `search_threads` |
| Pièces d'un brouillon | `get_draft` en RAW, MIME décodé : nom, taille, sha256 | `get_draft` PLAIN_TEXT (ne liste pas toujours les pièces) |
| Identité d'un fichier | empreinte sha256 | nom du fichier |
| Adresse, nom, titre d'un contact | annonce officielle, annuaire, données du projet | mémoire, capture d'une autre session |
| Lien | ouverture ou source qui l'a fourni | lien reconstruit de mémoire |
| Rendu d'un PDF ou d'une page | rendu en image puis lecture visuelle | code source |

## Passe 1 — conformité à la demande
Liste chaque exigence de l'utilisateur (ce qu'il faut changer, et ce qu'il ne faut **pas** toucher), puis coche-la sur le livrable réel. Une exigence non cochée bloque la livraison.

## Passe 2 — contre-vérification indépendante
Relis le livrable par un autre chemin que celui qui l'a produit : relecture du brouillon depuis Gmail, recalcul d'empreinte, rendu du PDF, comparaison avec la version envoyée ou la source officielle. Raison : la même méthode reproduit la même erreur.

## Avant une alerte
Une anomalie détectée se confirme d'abord sur la source primaire. Si elle ne se confirme pas, il n'y a pas d'alerte. Si elle se confirme, l'alerte cite la preuve (en-tête, empreinte, extrait).

## Livraison (format)
1. Verdict en une phrase.
2. Tableau d'audit : élément · source primaire · résultat ✅/❌.
3. Ce qui a été corrigé, et ce qui ne l'a pas été (avec la raison).
4. Erreur reconnue sans détour si une affirmation précédente était fausse.

## Garde-fous
- Ne jamais écrire « vérifié » pour ce qui n'a pas été ouvert.
- Ne rien envoyer à la place de l'utilisateur ; il presse lui-même le bouton final.
- Supprimer les doublons de brouillons qui risquent un double envoi, après accord.

## Relais
Chiffres et probabilités → `hard-math-statistician` ; faits médicaux → `medical-accuracy-100` ; conversions de fichiers → `ultra-fast-file-converter`.

Signature : AAI (Anthropic AI)