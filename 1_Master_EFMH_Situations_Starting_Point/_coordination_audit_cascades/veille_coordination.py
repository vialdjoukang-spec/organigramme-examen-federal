"""veille_coordination.py — signale tout texte nouveau dans le fichier de coordination Orcha_1 ↔ Orcha_2 (0 jeton).

  python veille_coordination.py --qui Orcha_1      (ou --qui Orcha_2)

À chaque appel, le script compare le fichier à l'état vu la dernière fois par CET orchestrateur
(fichier caché .veille_<qui>.json, propre à chacun) :
  - il affiche en entier chaque NOUVEAU message (en-tête « ### date — X → Y — objet ») ;
  - il signale aussi tout texte modifié ou ajouté HORS des messages (règles, tableaux) ;
  - code de sortie 0 = rien de neuf ; 2 = nouveau message adressé à <qui> ; 1 = autre changement.
Chaque orchestrateur le lance au début de chaque cycle et avant chaque cascade ou SSP.
"""
import hashlib, json, pathlib, re, sys

ICI = pathlib.Path(__file__).resolve().parent
FICHIER = ICI / "Cowork - Claude Code - coordination.md"
qui = sys.argv[sys.argv.index("--qui") + 1] if "--qui" in sys.argv else "Orcha_1"
ETAT = ICI / f".veille_{qui}.json"

texte = FICHIER.read_text(encoding="utf-8")
corps, _, bloc_msg = texte.partition("## Messages")
messages = re.split(r"(?m)^(?=### )", bloc_msg)
messages = [m.strip() for m in messages if m.strip().startswith("### ")]
empreinte = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()

etat = json.loads(ETAT.read_text(encoding="utf-8")) if ETAT.exists() else {"corps": None, "messages": []}
vus = set(etat["messages"])
nouveaux = [m for m in messages if empreinte(m) not in vus]
corps_change = etat["corps"] is not None and etat["corps"] != empreinte(corps)

code = 0
if corps_change:
    print("⚠ Texte modifié ou ajouté HORS des messages (règles, tableaux) : relis le haut du fichier.")
    code = 1
for m in nouveaux:
    entete = m.splitlines()[0]
    pour_moi = f"→ {qui}" in entete
    print(("📨 NOUVEAU POUR " + qui if pour_moi else "🆕 nouveau message") + "\n" + m + "\n")
    if pour_moi: code = 2
    elif code == 0: code = 1
if not nouveaux and not corps_change:
    print(f"Rien de neuf pour {qui} ({len(messages)} messages déjà lus).")
ETAT.write_text(json.dumps({"corps": empreinte(corps), "messages": [empreinte(m) for m in messages]}, indent=1), encoding="utf-8")
sys.exit(code)
