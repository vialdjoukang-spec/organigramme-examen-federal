#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TEST D'ACTIVATION de la reprise de production QCMs_XAI.

Usage (depuis la racine décompressée, celle qui contient F/ G/ S/ O/ _outils/ _etat_des_lieux/) :
    python3 TEST_ACTIVATION.py
Variable facultative RACINE : chemin de la racine, si le script est lancé d'ailleurs.
Dépendances : python3 >= 3.9 et numpy. Aucun accès réseau. Seuls écrits : un dossier temporaire
(supprimé) et le cache d'anti_clone dans _outils/essaim/.
Sortie : une ligne OK/KO par contrôle, puis « ACTIVATION : OK » ou « ACTIVATION : KO (n) ».
"""
import os, sys, re, json, subprocess, tempfile, importlib.util
from pathlib import Path

ATTENDU = {"G": 800, "S": 2300, "F": 1400, "O": 1900}
TOURS_PUB = {"G": 8, "S": 23, "F": 14, "O": 19}   # TOURS_PUBLIES_MAX (relu dans le code, voir plus bas)
RES = []


def trouver_racine():
    cands = []
    if os.environ.get("RACINE"):
        cands.append(Path(os.environ["RACINE"]))
    cands += [Path.cwd(), Path(__file__).resolve().parent, Path.cwd() / "QCMs_XAI", Path(__file__).resolve().parent / "QCMs_XAI"]
    for c in cands:
        if (c / "_outils").is_dir() and (c / "_etat_des_lieux").is_dir() and (c / "G").is_dir():
            return c.resolve()
    return None


def ctl(nom):
    def deco(f):
        try:
            r = f()
            ok, detail = (r if isinstance(r, tuple) else (True, r))
        except Exception as e:  # un contrôle ne doit jamais interrompre le test
            ok, detail = False, f"exception {type(e).__name__}: {e}"
        RES.append(bool(ok))
        print(f"{'OK' if ok else 'KO'} | {nom}" + (f" | {detail}" if detail else ""))
        return f
    return deco


RACINE = trouver_racine()
if RACINE is None:
    print("KO | racine introuvable | lance le script depuis la racine décompressée (dossier contenant G/ S/ F/ O/ _outils/ _etat_des_lieux/) ou définis RACINE")
    print("ACTIVATION : KO (1)")
    sys.exit(1)
os.environ["RACINE"] = str(RACINE)
print(f"# racine = {RACINE}")


@ctl("python3 >= 3.9")
def _():
    v = sys.version_info
    return (v >= (3, 9)), f"{v.major}.{v.minor}.{v.micro}"


@ctl("zoneinfo + fuseau Europe/Zurich")
def _():
    from zoneinfo import ZoneInfo
    ZoneInfo("Europe/Zurich")
    return True, ""


@ctl("numpy importable")
def _():
    import numpy
    return True, f"numpy {numpy.__version__}"


CLES = [
    "_etat_des_lieux/PROMPT_REPRISE_PRODUCTION.md",
    "_etat_des_lieux/PROTOCOLE_DEUX_REDACTEURS.md",
    "_etat_des_lieux/_INDEX.md",
    "_etat_des_lieux/RESUME.md",
    "_outils/essaim/vagues/BRIEF_REDACTEUR.md",
    "_outils/essaim/vagues/BRIEF_NOUVEAU_TOUR.md",
    "_outils/essaim/vagues/vague20.py",
    "_outils/essaim/anti_clone.py",
    "_outils/essaim/equipe_zero/canon.py",
    "_outils/controle_autodesignation.py",
]
for s in ["regles-production-qcm-efmh", "strong-self-audit-every-20qcms", "contre-audit-integrite-agent",
          "conseil-pentagone", "distracteurs-chirurgicaux-efmh", "swiss-omni-specialist"]:
    CLES.append(f"_skills/{s}/SKILL.md")


@ctl("fichiers clés présents et non vides")
def _():
    manque = [c for c in CLES if not (RACINE / c).is_file() or (RACINE / c).stat().st_size == 0]
    return (not manque), (f"manquants : {manque}" if manque else f"{len(CLES)} fichiers")


@ctl("scripts sans chemin absolu /workspace/QCMs_XAI")
def _():
    mauvais = []
    for p in (RACINE / "_outils").rglob("*.py"):
        if "/workspace/QCMs_XAI" in p.read_text(encoding="utf-8", errors="ignore"):
            mauvais.append(str(p.relative_to(RACINE)))
    return (not mauvais), (f"{mauvais[:5]}" if mauvais else "")


@ctl("JSON de G/S/F/O : tous parsables")
def _():
    n, bad = 0, []
    for t in "GSFO":
        for p in (RACINE / t).rglob("*.json"):
            n += 1
            try:
                json.loads(p.read_text(encoding="utf-8"))
            except Exception as e:
                bad.append(f"{p.relative_to(RACINE)}: {e}")
    return (not bad), (f"{bad[:3]}" if bad else f"{n} fichiers JSON")


def charger_canon():
    spec = importlib.util.spec_from_file_location("canon", RACINE / "_outils/essaim/equipe_zero/canon.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.charger()


@ctl("TOURS_PUBLIES_MAX du code = G8 S23 F14 O19")
def _():
    src = (RACINE / "_outils/controle_autodesignation.py").read_text(encoding="utf-8")
    m = re.search(r"TOURS_PUBLIES_MAX\s*=\s*(\{[^}]*\})", src)
    d = eval(m.group(1), {}, {}) if m else None
    return d == TOURS_PUB, str(d)


@ctl("banque publiée = 6400 (G 800, S 2300, F 1400, O 1900) via canon.charger()")
def _():
    from collections import Counter
    c = charger_canon()
    ids = Counter(x[3]["id"] for x in c)
    dbl = [k for k, v in ids.items() if v > 1]

    def tour(f):
        m = re.search(r"[/\\]tour(\d+)[/\\]", f)
        return int(m.group(1)) if m else 1
    pub = Counter(x[0] for x in c if tour(x[1]) <= TOURS_PUB[x[0]])
    tot = Counter(x[0] for x in c)
    ok = (dict(pub) == ATTENDU and sum(pub.values()) == 6400 and dict(tot) == ATTENDU and not dbl)
    return ok, f"publiés={dict(pub)} total={sum(pub.values())} ; chargés={sum(tot.values())} ; ids en doublon={len(dbl)}"


def lire_json(p):
    return json.loads(p.read_text(encoding="utf-8"))


@ctl("reprise : F/tour15/vague05_qcm.json == []")
def _():
    p = RACINE / "F/tour15/vague05_qcm.json"
    return p.is_file() and lire_json(p) == [], str(p.relative_to(RACINE))


@ctl("reprise : G/tour10/vague05 absent ou []")
def _():
    p = RACINE / "G/tour10/vague05_qcm.json"
    return ((not p.exists()) or lire_json(p) == []), ("absent" if not p.exists() else "[]")


@ctl("reprise : verdicts V5c_OK (O20) et V5b_OK (S24) présents")
def _():
    a = RACINE / "_outils/essaim/vagues/redacteur_O20/V5c_OK"
    b = RACINE / "_outils/essaim/vagues/redacteur_S24/V5b_OK"
    return a.exists() and b.exists(), f"O20={a.exists()} S24={b.exists()}"


@ctl("reprise : F15 V4c_OK, G10 V4b_OK, O21 V3b_OK")
def _():
    v = RACINE / "_outils/essaim/vagues"
    r = {"F15": (v / "redacteur_F15/V4c_OK").exists(), "G10": (v / "redacteur_G10/V4b_OK").exists(),
         "O21": (v / "redacteur_TRANS/V3b_OK").exists()}
    return all(r.values()), str(r)


@ctl("vague20.py s'exécute à vide (usage)")
def _():
    r = subprocess.run([sys.executable, str(RACINE / "_outils/essaim/vagues/vague20.py")],
                       capture_output=True, text=True, timeout=60, cwd=str(RACINE))
    txt = r.stdout + r.stderr
    return (r.returncode == 2 and "contre_audit" in txt and "Traceback" not in txt), f"code={r.returncode}"


@ctl("vague20.py résout la racine du kit (pas /workspace)")
def _():
    spec = importlib.util.spec_from_file_location("vague20_test", RACINE / "_outils/essaim/vagues/vague20.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return Path(m.RACINE).resolve() == RACINE, str(m.RACINE)


@ctl("anti_clone.py importable, racine = kit")
def _():
    spec = importlib.util.spec_from_file_location("anti_clone_test", RACINE / "_outils/essaim/anti_clone.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return Path(m.ROOT).resolve() == RACINE and callable(getattr(m, "main", None)), ""


@ctl("anti_clone.py s'exécute sur une vague existante (F/tour15/vague04)")
def _():
    f = RACINE / "F/tour15/vague04_qcm.json"
    if not f.is_file():
        return False, "vague04 introuvable"
    r = subprocess.run([sys.executable, str(RACINE / "_outils/essaim/anti_clone.py"), str(f), "--quiet", "--out",
                        os.path.join(tempfile.gettempdir(), "_activation_anti_clone.json")],
                       capture_output=True, text=True, timeout=900, cwd=str(RACINE))
    ok = r.returncode in (0, 1) and "Traceback" not in r.stderr
    return ok, f"code={r.returncode}" + ("" if ok else " " + r.stderr[-300:])


@ctl("écriture possible dans un dossier temporaire")
def _():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "essai.txt"
        p.write_text("ok", encoding="utf-8")
        return p.read_text(encoding="utf-8") == "ok", ""


@ctl("écriture possible dans _outils/essaim/vagues (journal, photos)")
def _():
    p = RACINE / "_outils/essaim/vagues/.ecriture_test"
    p.write_text("ok", encoding="utf-8")
    p.unlink()
    return True, ""


@ctl("horloge Europe/Zurich lisible")
def _():
    from datetime import datetime
    from zoneinfo import ZoneInfo
    n = datetime.now(ZoneInfo("Europe/Zurich"))
    h = n.utcoffset().total_seconds() / 3600
    return h in (1.0, 2.0), n.strftime("%Y-%m-%d %H:%M:%S %Z (UTC%z)")


ko = RES.count(False)
print("ACTIVATION : OK" if ko == 0 else f"ACTIVATION : KO ({ko})")
sys.exit(0 if ko == 0 else 1)
