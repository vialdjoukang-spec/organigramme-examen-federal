#!/usr/bin/env python3
"""Contrôle des 75 caractéristiques EFMH sur une tranche de QCM.

Usage : python3 _outils/controle_75.py G            (tous les qcm.json de G/)
        python3 _outils/controle_75.py G --ids G01-001,G01-002
        python3 _outils/controle_75.py G --json      (rapport machine)

Code retour 0 : schéma valide, règles universelles respectées, chaque
caractéristique d'item (1 à 71) incarnée par au moins un item vérifié,
contrôles de banque passés. Code retour 1 sinon, avec la liste précise.
Les n° 72 à 75 sont des exigences de PROCESSUS (voir PROCESSUS_IML.md) :
elles ne sont jamais comptées comme couvertes par un item.
"""
import json, re, sys, glob, os
from collections import Counter, defaultdict

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(RACINE, "_referentiels")
PROCESSUS = {72: "sélectivité point-bisériale ≥ 0,20 (statistique après passation)",
             73: "items d'ancrage (Ankerfragen) mêlés aux items neufs",
             74: "révision quinquennale des items en banque",
             75: "consensus national interfacultaire de validation"}

def txt(*xs):
    return " ".join(x for x in xs if isinstance(x, str))

def opt_texts(it):
    return [o.get("texte", "") for o in it.get("options", [])]

def correct_text(it):
    f = it.get("sous_format") if it["format"] == "Sequence" else it["format"]
    if f == "A":
        for o in it["options"]:
            if o["lettre"] == it["correct"]:
                return o["texte"]
        return ""
    if f == "LongMenu":
        return (it.get("long_menu") or {}).get("reponse_attendue", it.get("correct", ""))
    return ""

def fmt(it):
    return it.get("sous_format") if it["format"] == "Sequence" else it["format"]

def all_text(it):
    c = it.get("correction", {})
    return txt(it["vignette"], it["question"], *opt_texts(it), c.get("reponse"), c.get("pourquoi_juste"),
               c.get("mecanisme"), c.get("piege"), c.get("conduite_suisse"), c.get("epidemiologie_clinique"),
               *[str(v) for v in c.get("pourquoi_pas", {}).values()])

R = lambda p, s: re.search(p, s or "", re.I) is not None
RED = lambda it, k: bool((it.get("redaction") or {}).get(k))

MARQUES = r"\b(dafalgan|panadol|voltaren|ponstan|brufen|algifor|novalgin|tramal|xanax|temesta|stilnox|seresta|dormicum|inderal|beloc|concor|lasix|torem|aldactone|coversum|norvasc|zestril|sortis|xarelto|eliquis|marcoumar|sintrom|glucophage|lantus|euthyrox|eltroxin|augmentin|co-amoxi|rocephin|ciproxin|zithromax|klacid|tavanic|bactrim|nexium|pantozol|zyprexa|seroquel|cipralex|deroxat|zoloft|remeron|trittico|lyrica|neurontin|spiricort|solu-cortef|solu-medrol|konakion|anexate|narcan|axhidrox|glucagen|quilonorm|priadel|tegretol|depakine|keppra|rivotril|haldol|distraneurin|valium|aspégic|aspirine?|plavix|brilique|ozempic|saxenda|wegovy|mounjaro|victoza|tamiflu|malarone|riamet|coartem|lariam|epipen|jext|fluimucil|cordarone|privigen|kiovig|ursofalk|imodium|motilium|primperan|mydocalm|sirdalud|zolpidem mepha|triatec|entresto|forxiga|jardiance|brevibloc|vitarubin|tardyferon|ferinject|zyloric|xolair|firazyr|n[ée]o-mercazole|shingrix|efient|benerva|actilyse|valtrex|monofer|prolastin|sandostatin|jakavi|qaialdo|ankermann|saroten|zometa|synacthen|aclasta|actonel|adalat|advil|aerius|amaryl|anafranil|androcur|antra|aprovel|arcoxia|aricept|arimidex|aromasin|arixtra|atacand|atarax|atrovent|avastin|avelox|avodart|baraclude|betaserc|bilol|biltricide|blopress|bonviva|bricanyl|buscopan|calcimagon|capoten|cardura|catapresan|celebrex|cellcept|cialis|claritine|clarityn|clexane|clomid|copaxone|cozaar|crestor|cymbalta|cytotec|daflon|deltacortril|dermovate|diamicron|diflucan|dilatrend|diovan|dipiperon|disflatyl|dostinex|duspatalin|ebrantil|edronax|efexor|entocort|epanutin|esidrex|eutirox|evista|exforge|exelon|femara|femoston|fenistil|fosamax|fragmin|fucidin|frisium|gardasil|gaviscon|gilenya|glucobay|glivec|humalog|humira|hydrocortone|hygroton|imigran|imurek|inegy|invega|isoptin|janumet|januvia|kaletra|lamictal|lanoxin|levemir|levitra|lexotanil|lioresal|lipitor|lopresor|losec|lucrin|madopar|maxalt|medrol|mestinon|micardis|mimpara|minirin|minocin|mirena|mobic|movicol|mucosolvan|myfortic|nasonex|nebilet|neupogen|nolvadex|novorapid|nurofen|omnic|oxycontin|pentasa|persantin|plaquenil|pradaxa|pravasin|prolia|provera|prozac|pulmicort|rapamune|reminyl|renitec|requip|revlimid|risperdal|ritalin|rocaltrol|rulid|sandimmun|sanomigran|seretide|singulair|spiriva|stalevo|strattera|subutex|surmontil|symbicort|synthroid|tagamet|tenormin|tobradex|topamax|toujeo|tracleer|trajenta|trandate|trileptal|truvada|ultracet|urbason|velcade|ventolin|viagra|vimpat|votrient|xalatan|xeloda|xenical|xyzal|zanidip|zantic|zeffix|zelboraf|zofran|zoladex|zytiga|zyrtec|irfen|spedifen|dolo-spedifen|sinecod|lorano|sudafed|otrivin|nasivin|merfen|betadine|hextril|neocitran|burgerstein|floradix|maltofer|venofer|resonium|calcium sandoz|vi-de 3|dedrogyl|fortimel|nutridrink|rimactan|myambutol|pyrafat|rifadin|isoniaz-tb|isoniaz|lixiana|savaysa|trulicity|metalyse|forxiga|jardiance|entresto|eliquis|xarelto|ozempic|mounjaro|actilyse|monofer|ferinject|tardyferon|jakavi|sandostatin|prolastin|efient|brilique|zyloric|xolair|firazyr|shingrix|benerva|valtrex|triatec|brevibloc|vitarubin|temesta|konakion|dafalgan|solu-cortef|solu-medrol)\b"
SUISSE = r"(fedlex|Suva|OFSP|BAG|Swissmedic|AIPS|compendium|SSI|SGInf|SGAIM|SSMI|smarter medicine|HUG|CHUV|Insel|USZ|Universit(é|ä)tsspital|Suisse|suisse|Swiss|SSC|SSED|SGED|SGP|pédiatrie suisse|mediX|Tox Info|ASSM|SAMW|CDS|LAMal|Code civil|CC\b|CP\b|LCR|SSGO|gynécologie suisse|Unisanté|PMU|Kantonsspital|SSMUS|Swiss Resuscitation|SRC|SSMG|FMH|CPS|OPAS|Bâle|Berne|Zurich|Lausanne|Genève)"
TERMES_CH = r"(status|EMS|médecin de famille|LAMal|assurance de base|curatelle|curateur|APEA|Spitex|permanence|cabinet|natel|soins à domicile|AI\b|SUVA|policlinique|Rega|144\b|Tox Info|ministère public|médecin cantonal|EXIT)"
VIDE_CLE = r"\b(toujours|jamais|uniquement|systématiquement|exclusivement|en aucun cas)\b"
FOURRE = r"(toutes les (réponses|propositions)|aucune des (réponses|propositions)|ci-dessus|\b[A-E] et [A-E]\b)"

def v_age_sexe_lieu(it):
    v = it["vignette"]
    a = R(r"\b\d{1,3}[\s\u202f-]?(ans|mois|semaines|jours)\b", v[:120])
    s = R(r"\b(homme|femme|garçon|fille|nourrisson|nouveau-né|patiente?|adolescente?|étudiante?|enfant)\b", v[:160])
    l = R(r"(cabinet|urgences|EMS|service|hôpital|domicile|permanence|maternité|consultation|policlinique|centre|piste|cabane|ambulance|SMUR|appartement|médecin de famille|unité|chambre|salle|lieu|Rega|hélicoptère)", v)
    return a and s and l

CHK = {
 1: lambda it: len(it["vignette"]) >= 150 and R(r"\b\d{1,3}[\s\u202f-]?(ans|mois|semaines|jours)\b", it["vignette"][:120]),
 2: v_age_sexe_lieu,
 3: lambda it: R(r"(status|examen clinique|à l'examen|l'examen|auscultation|palpation|signes vitaux|température|pression artérielle|fréquence cardiaque)", it["vignette"][max(60, len(it["vignette"])//4):]),
 4: lambda it: not R(r"\b(était|étaient|avait|avaient|présentait|consultait|se plaignait|fut|eut|semblait)\b", it["vignette"]),
 5: lambda it: bool(it.get("ssp")) and not (correct_text(it) and it.get("classe_options") == "diagnostic" and correct_text(it).lower() in it["vignette"].lower()),
 6: lambda it: RED(it, "bruit"),
 7: lambda it: not R(r"(\*\*|__|<b>|<strong>|<u>|<em>)", it["vignette"]),
 8: lambda it: R(r"(depuis|il y a|\b\d+\s?(heures?|jours?|semaines?|mois|ans)\b|ce matin|cette nuit|hier|brutalement|soudain|en quelques)", " ".join(re.split(r"(?<=[.!?])\s", it["vignette"])[:3])),
 9: lambda it: RED(it, "role_setting"),
 10: lambda it: RED(it, "variable_contextuelle"),
 11: lambda it: it["question"].count("?") <= 1,
 12: lambda it: not R(r"(question précédente|item précédent|question \d+)", it["vignette"] + it["question"]) or bool(it.get("sequence")),
 13: lambda it: it["format"] == "Sequence" and bool(it.get("sequence")),
 14: lambda it: RED(it, "polypathologie"),
 15: lambda it: RED(it, "non_mentionne"),
 16: lambda it: R(r"«[^»]{3,}»", it["vignette"]),
 17: lambda it: not R(r"(concernant|à propos de|au sujet de)", it["question"]) and len(it["question"]) >= 25,
 18: lambda it: R(r"(le plus|la plus|les plus|prioritaire|première intention|meilleur|de choix|en premier)", it["question"]),
 19: lambda it: R(r"(prochaine étape|étape suivante|immédiatement|en premier|d'abord|à ce stade|maintenant|à présent|sans délai|première (mesure|étape|action))", it["question"]),
 20: lambda it: R(r"(confirmer|exclure|écarter|sévérité|gravité|traitement empirique|initier|débuter|instaurer)", it["question"]),
 21: lambda it: R(r"(mécanisme|explique|physiopatholog|pourquoi)", it["question"]),
 22: lambda it: fmt(it) == "Kprime",
 23: lambda it: not (R(r"\b(ne|n')\b.*\b(pas|aucun|jamais)\b", it["question"]) and any(R(r"\b(pas|non|aucun|sans|jamais)\b", o) for o in opt_texts(it))),
 24: lambda it: not R(r"(concernant|à propos de|au sujet de).{0,80}(exacte|vraie|juste|correcte)", it["question"]),
 25: lambda it: RED(it, "red_flag"),
 26: lambda it: R(r"(sensibilit|spécificit|valeur prédictive|NNT|nombre de sujets à traiter|risque relatif|rapport de cotes|odds ratio|rapport de vraisemblance|probabilité pré-test|prévalence)", all_text(it)),  # contre-audit G 30.11.2026 : « rapport de cotes / odds ratio » ajouté (même principe : mesure biostatistique présente)
 27: lambda it: R(r"(discernement|secret (médical|professionnel)|directives anticipées|curatelle|curateur|représentant thérapeutique|mesures? de contrainte|placement à des fins d'assistance|consentement|assistance au suicide|suicide assisté|ministère public|autorité|levée du secret|annonce|déclar|certificat|aptitude à la conduite|police)", it["vignette"] + it["question"] + " ".join(opt_texts(it))),
 28: lambda it: R(r"(interaction|effets? indésirables?|iatrog|contre-indiqu|toxicité|surdosage|médicamenteu)", all_text(it)),
 29: lambda it: bool(it.get("biologie")) and any(b.get("unite") for b in it["biologie"]),
 30: lambda it: bool(it.get("biologie")) and any(("valeur" in b) and not b.get("norme") and not b.get("qualitatif") for b in it["biologie"]),
 31: lambda it: bool(it.get("biologie")) and any(b.get("qualitatif") for b in it["biologie"]),
 32: lambda it: bool(it.get("calcul")) and it["calcul"].get("resultat", "x") not in it["vignette"] + it["question"],
 33: lambda it: bool(it.get("media")) and it["media"]["type"] in ("photo_clinique","radiographie","ct","irm","ecg","fond_oeil","frottis","histologie","echographie","bandelette"),
 34: lambda it: bool(it.get("media")) and bool(it["media"].get("lisibilite")),
 35: lambda it: bool(it.get("media")) and bool(it["media"].get("complementarite")) and R(r"(ci-contre|ci-dessous|document|image|tracé|figure|vidéo|cliché|courbe|photographie)", it["vignette"] + it["question"]),
 36: lambda it: bool(it.get("media")) and it["media"]["type"] in ("courbe_croissance","spirometrie","audiogramme","ctg"),
 37: lambda it: bool(it.get("media")) and it["media"]["type"] == "video",
 38: lambda it: bool(it.get("score_eclate")) and it["score_eclate"]["nom"].split()[0].lower() not in (it["vignette"] + it["question"]).lower(),
 39: lambda it: bool(it.get("media")) and it["media"]["type"] in ("ecg","radiographie","bandelette","echographie","spirometrie"),
 40: lambda it: fmt(it) in ("A","Kprime","LongMenu"),
 41: lambda it: fmt(it) == "A" and len(it["options"]) in (3, 4),
 42: lambda it: fmt(it) == "A" and len(it["correction"].get("pourquoi_pas", {})) >= 2,
 43: lambda it: fmt(it) == "Kprime" and len(it["options"]) == 4 and all("vrai" in o for o in it["options"]),
 44: lambda it: fmt(it) == "Kprime",
 45: lambda it: fmt(it) == "Kprime",
 46: lambda it: fmt(it) == "LongMenu" and bool(it.get("long_menu")),
 47: lambda it: fmt(it) == "LongMenu" and it["options"] == [],
 48: lambda it: fmt(it) == "LongMenu" and len((it.get("long_menu") or {}).get("voisins", [])) >= 2,
 49: lambda it: fmt(it) == "A" and bool(it.get("classe_options")),
 50: lambda it: fmt(it) != "A" or longueurs_ok(it),
 51: lambda it: not any(R(FOURRE, o) for o in opt_texts(it)),
 52: lambda it: fmt(it) not in ("A",) or len(it["correction"].get("pourquoi_pas", {})) >= len(it["options"]) - 1,
 53: lambda it: (it.get("redaction") or {}).get("sauts", 1) >= 2,
 54: lambda it: (it.get("redaction") or {}).get("sauts", 1) == 3 and R(r"(mécanisme|effet indésirable|cible|explique)", it["question"]),
 55: lambda it: RED(it, "erreur_grave"),
 56: lambda it: len(it["correction"].get("piege", "")) >= 30,
 57: lambda it: "premier jour" in it["qualite"].get("niveau", ""),
 58: lambda it: RED(it, "primaute_epidemiologique"),
 59: lambda it: R(r"(stabilis|voies aériennes|oxyg|remplissage|perfusion|antidote|réanimation|RCP|massage|défibrill|adrénaline|hydrocortisone|glucose|réchauff|refroidi|ceftriaxone|antibiothérapie|sulfate de magnésium|NaCl|cristalloïde|thiamine|naloxone)", correct_text(it) + " " + it["correction"].get("reponse", "")),
 60: lambda it: RED(it, "ancrage"),
 61: lambda it: R(r"(rassur|surveill|observ|attendre|renonc|sans |pas d'|aucun|abstention|réévalu|contrôle|arrêt|émollient|expectative)", correct_text(it) + " " + it["correction"].get("reponse", "")),
 62: lambda it: RED(it, "contre_indication_cachee"),
 63: lambda it: any(R(SUISSE, s) for s in it["correction"].get("sources", [])),
 64: lambda it: not any(k in it for k in ("specialite", "discipline", "bandeau")),
 65: lambda it: it.get("classe_options") == "examen" or (fmt(it) == "LongMenu" and (it.get("long_menu") or {}).get("liste") == "examens"),
 66: lambda it: len(it["vignette"].split(".")) >= 3,
 67: lambda it: not R(MARQUES, all_text(it) + " " + txt(it.get("correction", {}).get("lecture_examen"), it.get("correction", {}).get("plus_fausse"))) and not R(r"(\[[A-ZÉ][A-Za-zéèêà\-]{3,}\]|[®™])", all_text(it)),
 68: lambda it: R(TERMES_CH, it["vignette"] + " " + it["question"]),
 69: lambda it: not R(VIDE_CLE, correct_text(it)),
 70: lambda it: not echo_lexical(it),
 71: lambda it: bool(it["qualite"].get("difficulte_cible")),
}
UNIVERSELS = [7, 11, 12, 23, 24, 50, 51, 52, 64, 67, 69]  # erreur si violés par n'importe quel item

def longueurs_ok(it):
    ls = [len(o) for o in opt_texts(it)]
    if not ls:
        return False
    c = len(correct_text(it)); autres = [l for l in ls]; autres.remove(c) if c in autres else None
    moy = sum(autres) / max(1, len(autres))
    return max(ls) <= 2.6 * min(ls) and c <= 1.6 * moy + 8

COMMUNS = set("patient patiente consultation examen traitement médecin diagnostic douleur semaines depuis présente".split())
def echo_lexical(it):
    ct = correct_text(it)
    if not ct:
        return False
    mots = {m.lower() for m in re.findall(r"[A-Za-zÀ-ÿ\-]{9,}", ct)} - COMMUNS
    vig = it["vignette"].lower()
    rares = [m for m in mots if m in vig and not any(m in o.lower() for o in opt_texts(it) if o != ct)]
    return bool(rares)

def charger(cat, ids=None):
    items = []
    for f in sorted(glob.glob(os.path.join(RACINE, cat, "*", "qcm.json"))):
        for it in json.load(open(f, encoding="utf-8")):
            it["_fichier"] = os.path.relpath(f, RACINE)
            items.append(it)
    if ids:
        items = [i for i in items if i["id"] in ids]
    return items

def valider_schema(items, erreurs):
    try:
        import jsonschema
    except ImportError:
        erreurs.append("AVERTISSEMENT : module jsonschema absent, validation de schéma minimale seulement")
        return
    sch = json.load(open(os.path.join(REF, "question.schema.json"), encoding="utf-8"))
    v = jsonschema.Draft202012Validator(sch)
    for it in items:
        d = {k: x for k, x in it.items() if not k.startswith("_")}
        for e in v.iter_errors(d):
            erreurs.append(f"{it['id']} schéma : {'/'.join(map(str, e.path))} : {e.message[:160]}")

def coherence(it, erreurs, listes):
    f = fmt(it)
    if it["format"] == "Sequence" and (not it.get("sous_format") or not it.get("sequence")):
        erreurs.append(f"{it['id']} : Sequence sans sous_format ou sans bloc sequence")
    if f == "A":
        n = len(it["options"])
        if not 3 <= n <= 5: erreurs.append(f"{it['id']} : Type A avec {n} options (3 à 5 exigées)")
        if it["correct"] not in [o["lettre"] for o in it["options"]]: erreurs.append(f"{it['id']} : clé absente des options")
        if any("vrai" in o for o in it["options"]): erreurs.append(f"{it['id']} : champ vrai interdit en Type A")
        manq = [o["lettre"] for o in it["options"] if o["lettre"] != it["correct"] and o["lettre"] not in it["correction"]["pourquoi_pas"]]
        if manq: erreurs.append(f"{it['id']} : pourquoi_pas manquant pour {manq}")
    elif f == "Kprime":
        if len(it["options"]) != 4: erreurs.append(f"{it['id']} : K′ sans 4 affirmations")
        signes = ["+" if o.get("vrai") else "-" for o in it["options"]]
        if signes != it["correct"]: erreurs.append(f"{it['id']} : K′ correct {it['correct']} ≠ champs vrai {signes}")
        manq = [o["lettre"] for o in it["options"] if o["lettre"] not in it["correction"]["pourquoi_pas"]]
        if manq: erreurs.append(f"{it['id']} : K′ justification manquante pour {manq}")
    elif f == "LongMenu":
        lm = it.get("long_menu") or {}
        if it["options"]: erreurs.append(f"{it['id']} : Menu long avec options affichées")
        liste = listes.get(lm.get("liste"), [])
        if not liste: erreurs.append(f"{it['id']} : liste de menu long inconnue {lm.get('liste')}")
        else:
            if lm.get("reponse_attendue") not in liste: erreurs.append(f"{it['id']} : réponse attendue absente de la liste {lm.get('liste')}")
            for x in lm.get("voisins", []):
                if x not in liste: erreurs.append(f"{it['id']} : voisin « {x} » absent de la liste")
        if it["correct"] != lm.get("reponse_attendue"): erreurs.append(f"{it['id']} : correct ≠ reponse_attendue")
    if it.get("media"):
        m = it["media"]
        if m.get("fichier") is None and not m.get("a_completer"):
            erreurs.append(f"{it['id']} : média sans fichier et non marqué a_completer")
    interdits = r"\b(LOT|Phase [AB]|V0|XAi|xAI|Grok|Athéna|agent|IA\b|intelligence artificielle|relus? ici|aVerifier|Claude)\b"
    if R(interdits, all_text(it)):
        m = re.search(interdits, all_text(it))
        erreurs.append(f"{it['id']} : mention de production interdite « {m.group(0)} »")
    if it["polarite"] == "positive" and fmt(it) != "Kprime" and R(r"(n'est pas|ne .{1,30} pas|sauf|exception|fausse|incorrecte|la moins)", it["question"]):
        erreurs.append(f"{it['id']} : question négative marquée positive")

def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__); sys.exit(2)
    cat = args[0]
    ids = None
    if "--ids" in args:
        ids = set(args[args.index("--ids") + 1].split(","))
    items = charger(cat, ids)
    erreurs, avert = [], []
    if not items:
        print(f"ÉCHEC : aucun item trouvé dans {cat}/*/qcm.json"); sys.exit(1)
    listes = json.load(open(os.path.join(REF, "longmenu_listes.json"), encoding="utf-8"))
    vus = Counter(i["id"] for i in items)
    for k, n in vus.items():
        if n > 1: erreurs.append(f"id en double : {k} ×{n}")
    valider_schema(items, erreurs)
    couverture = defaultdict(list)
    for it in items:
        coherence(it, erreurs, listes)
        for n in UNIVERSELS:
            if not CHK[n](it):
                erreurs.append(f"{it['id']} : règle universelle n° {n} violée")
        for n in it.get("caracteristiques", []):
            if n in PROCESSUS:
                erreurs.append(f"{it['id']} : n° {n} est une exigence de processus, pas d'item"); continue
            f = CHK.get(n)
            if f and f(it):
                couverture[n].append(it["id"])
            else:
                erreurs.append(f"{it['id']} : déclare n° {n} mais la vérification échoue")
        if not CHK[2](it):
            avert.append(f"{it['id']} : ouverture âge-sexe-lieu incomplète")
    # contrôles de banque
    neg = sum(1 for i in items if i["polarite"] == "negative")
    if neg > 0.05 * len(items): erreurs.append(f"banque n° 22 : {neg} items négatifs (> 5 %)")
    formats = Counter(fmt(i) for i in items)
    for f in ("A", "Kprime", "LongMenu"):
        if not formats[f]: erreurs.append(f"banque n° 40 : aucun item {f}")
    nopt = Counter(len(i["options"]) for i in items if fmt(i) == "A")
    if len(nopt) < 2: erreurs.append(f"banque n° 41 : un seul nombre d'options en Type A {dict(nopt)}")
    kplus = Counter(i["correct"].count("+") for i in items if fmt(i) == "Kprime")
    if len(kplus) < 3: erreurs.append(f"banque n° 43 : combinaisons K′ peu variées {dict(kplus)}")
    unites = defaultdict(set)
    for i in items:
        for b in i.get("biologie") or []:
            if b.get("unite"): unites[b["parametre"].split(" (")[0].lower()].add(b["unite"])
    multi = {p: u for p, u in unites.items() if len(u) >= 2}
    if not multi: erreurs.append("banque n° 29 : aucune grandeur présentée en deux unités différentes")
    cles = Counter(i["correct"] for i in items if fmt(i) == "A")
    suite = [(i["id"], i["correct"]) for i in sorted(items, key=lambda x: x["id"]) if fmt(i) == "A"]
    for k in range(2, len(suite)):
        if suite[k][1] == suite[k-1][1] == suite[k-2][1]:
            erreurs.append(f"banque n° 69 : trois clés identiques consécutives ({suite[k-2][0]}–{suite[k][0]} = {suite[k][1]})")
    if cles and max(cles.values()) > 0.4 * sum(cles.values()):
        erreurs.append(f"banque n° 69 : clés Type A déséquilibrées {dict(cles)}")
    seq = Counter(i["sequence"]["id"] for i in items if i.get("sequence"))
    for s, n in seq.items():
        tot = next(i["sequence"]["total"] for i in items if i.get("sequence") and i["sequence"]["id"] == s)
        if n != tot: erreurs.append(f"séquence {s} : {n} étapes présentes sur {tot}")
    manquantes = [n for n in range(1, 72) if not couverture.get(n)]
    for n in manquantes:
        erreurs.append(f"COUVERTURE : caractéristique n° {n} incarnée par aucun item vérifié")
    media = [i["id"] for i in items if i.get("media")]
    rapport = {
        "categorie": cat, "n_items": len(items),
        "par_ssp": dict(sorted(Counter(i["ssp"] for i in items).items(), key=lambda x: int(x[0][1:]))),
        "par_format": dict(Counter(i["format"] if i["format"] != "Sequence" else "Sequence/" + i["sous_format"] for i in items)),
        "options_type_A": dict(nopt), "kprime_nb_plus": dict(kplus), "cles_A": dict(sorted(cles.items())),
        "media_a_completer": [i for i in media if items[[x["id"] for x in items].index(i)]["media"].get("a_completer")],
        "unites_multiples": {p: sorted(u) for p, u in multi.items()},
        "couverture": {str(n): len(couverture.get(n, [])) for n in range(1, 72)},
        "processus_non_redigeables": {str(k): v for k, v in PROCESSUS.items()},
        "manquantes": manquantes, "erreurs": erreurs, "avertissements": avert,
    }
    if "--json" in args:
        print(json.dumps(rapport, ensure_ascii=False, indent=1))
    else:
        print(f"== Contrôle 75 · catégorie {cat} · {len(items)} items")
        print("Par SSP :", rapport["par_ssp"]); print("Par format :", rapport["par_format"])
        print("Options Type A :", dict(nopt), "· K′ nb de + :", dict(kplus), "· clés A :", rapport["cles_A"])
        print("Médias à compléter :", len(rapport["media_a_completer"]))
        print("Unités multiples :", rapport["unites_multiples"])
        print("Couverture 1–71 :", " ".join(f"{n}:{len(couverture.get(n, []))}" for n in range(1, 72)))
        print("72–75 : exigences de processus IML, non rédigeables (PROCESSUS_IML.md)")
        for a in avert: print("  avert.", a)
        for e in erreurs: print("  ERREUR", e)
    out = os.path.join(RACINE, "_outils", f"rapport_controle_{cat}.json")
    if not ids:
        json.dump(rapport, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    vraies = [e for e in erreurs if not e.startswith("AVERTISSEMENT")]
    print(("ÉCHEC : %d erreur(s)" % len(vraies)) if vraies else "OK : toutes les caractéristiques d'item 1–71 sont incarnées et vérifiées",
          file=sys.stderr if "--json" in args else sys.stdout)
    sys.exit(1 if vraies else 0)

if __name__ == "__main__":
    main()
