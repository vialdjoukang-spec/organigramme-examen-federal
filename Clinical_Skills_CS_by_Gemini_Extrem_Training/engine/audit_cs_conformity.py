#!/usr/bin/env python3
"""
official-and-cs-conformity-checker (BLOQUANT)
Audite et assainit :
1) Toutes les stations JSON de data/stations_master.json (0 fuite de discipline/spécialité ou de diagnostic dans consigne_candidat)
2) Le frontend app/index.html (étiquetage strict 'Station numéro_XXX' avant déblocage, aucun spoiler discipline/diagnostic/prompts avant la fin)
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATIONS_PATH = ROOT / "data" / "stations_master.json"
HTML_PATH = ROOT / "app" / "index.html"

FORBIDDEN_SPEC_RE = re.compile(
    r"\b("
    r"cardiolog\w*|chirurg\w*|gyn[eé]colog\w*|obst[eé]tri\w*|psychiatri\w*|p[eé]diatri\w*|"
    r"neurolog\w*|neurochirurg\w*|pneumolog\w*|urolog\w*|orthop[eé]di\w*|traumatolog\w*|"
    r"ophtalmolog\w*|otorhinolaryngolog\w*|orl|endocrinolog\w*|diab[eé]tolog\w*|g[eé]riatri\w*|"
    r"dermatolog\w*|rhumatolog\w*|h[eé]matolog\w*|n[eé]phrolog\w*|gastro[- ]?ent[eé]rolog\w*|"
    r"h[eé]patolog\w*|infectiolog\w*|oncolog\w*|p[eé]dopsychiatri\w*|neuro[- ]?p[eé]diatri\w*|"
    r"ang[eé]iolog\w*|angiolog\w*|allergolog\w*|immunolog\w*|m[eé]decine\s+interne|"
    r"m[eé]decine\s+de\s+famille"
    r")\b",
    re.IGNORECASE,
)

# Mots anatomiques / descripteurs généraux autorisés s'ils décrivent le symptôme d'appel
SAFE_SYMPTOM_TOKENS = {
    "douleur", "douleurs", "aigue", "aiguë", "chronique", "syndrome", "patient", "patiente",
    "adulte", "enfant", "femme", "homme", "suisse", "urgence", "urgences", "station",
    "crise", "fievre", "fièvre", "toux", "dyspnee", "dyspnée", "fievreux", "chute",
    "chutes", "vertige", "vertiges", "cephalee", "céphalée", "cephalees", "céphalées",
    "fatigue", "asthenie", "asthénie", "fievres", "brutale", "brutal", "thoracique",
    "thoraco", "abdominale", "abdominal", "pelvienne", "pelvien", "lombaire", "dorsale",
    "dorsal", "membre", "inferieur", "inférieur", "superieur", "supérieur", "droit",
    "droite", "gauche", "bilaterale", "bilatérale", "malaise", "syncope", "oedeme",
    "œdème", "prurit", "eruption", "éruption", "saignement", "hemorragie", "hémorragie",
    "trouble", "troubles", "bilan", "suivi", "depistage", "dépistage",
    "prevention", "prévention", "annonce", "consultation", "motif", "prise", "charge",
    "controle", "contrôle", "post", "apres", "après", "chez", "avec", "sans", "dans",
    "pour", "etat", "état", "generale", "général", "general", "agitation", "confusion",
    "delire", "délire", "perte", "connaissance", "boiterie", "diarrhee", "diarrhée",
    "vomissements", "vomissement", "ictere", "ictère", "palpitations", "asthenique",
    "detresse", "détresse", "respiratoire", "metrorragies", "métrorragies", "nourrisson",
    "hematemese", "hématémèse", "genou", "mollet", "flanc", "acuite", "acuité",
    "visuelle", "diplopie", "douloureuse", "epigastrique", "épigastrique", "febrile",
    "fébrile", "rapide", "risque", "evolution", "évolution", "heures", "heure",
    "cadre", "legal", "légal", "somnolence", "continu", "continue", "organique",
    "decision", "décision", "partagee", "partagée", "severite", "severe", "sévère",
    "simple", "compliquee", "compliquée", "aigus", "aigues", "aiguës", "primaire",
    "secondaire", "initiale", "recente", "récente", "chroniques", "parentale",
    "diagnostics", "diagnostic", "diagnostique", "medical", "médical", "baisse", "poids",
    "abcde", "chronometree", "chronométrée", "therapeutique", "thérapeutique", "vitale",
    "directives", "anticipees", "anticipées", "erreur", "medicamenteuse", "médicamenteuse",
    "methotrexate", "méthotrexate", "renale", "rénale", "contraception", "demande",
    "pilule", "capacite", "capacité", "discernement", "medico", "médico", "mammaire",
    "moleculaire", "moléculaire", "profilage", "evaluation", "évaluation", "transitoire",
    "conseil", "alimentation", "allaitement", "grossesse", "nutritionnel", "generalisee",
    "généralisée", "medecine", "médecine", "recurrente", "récurrente", "stress",
    "professionnel", "partum", "complications", "etiologique", "étiologique",
    "immunohistochimique", "tumefaction", "tuméfaction", "machoire", "mâchoire",
}


def check_station_conformity(st: dict, sid: str | None = None) -> list[str]:
    errs: list[str] = []
    label = sid or st.get("id") or f"Station#{st.get('numero', '?')}"
    cc = st.get("consigne_candidat") or {}
    ctx = str(cc.get("contexte") or "")
    donnees = str(cc.get("donnees_initiales") or "")
    taches = " ".join(str(x) for x in (cc.get("taches_exactes") or []))

    # 1. Zéro fuite de discipline / spécialité dans contexte ou tâches (ou données initiales hors antécédents médicaux)
    for field_name, txt in (("consigne_candidat.contexte", ctx), ("consigne_candidat.taches_exactes", taches), ("consigne_candidat.donnees_initiales", donnees)):
        matches = FORBIDDEN_SPEC_RE.findall(txt)
        if matches:
            uniq = sorted({m.lower() for m in matches})
            errs.append(f"[{label}] Fuite discipline dans {field_name}: {uniq}")

    # 2. Zéro fuite du diagnostic (partie diagnostique après ':' s'il existe, sinon titre complet) dans consigne_candidat
    titre = str(st.get("titre") or "").strip()
    diag_part = titre.split(":", 1)[1].strip() if ":" in titre else titre
    door_full = f"{ctx} {donnees} {taches}".lower()
    raw_tokens = re.findall(r"[a-zA-ZÀ-ÿ]{5,}", diag_part.lower())
    leaked_diag = []
    for tok in raw_tokens:
        if tok in SAFE_SYMPTOM_TOKENS:
            continue
        if re.search(rf"\b{re.escape(tok)}\b", door_full):
            leaked_diag.append(tok)
    if leaked_diag:
        errs.append(f"[{label}] Fuite mot-clé diagnostic ('{titre}') dans consigne_candidat: {sorted(set(leaked_diag))}")

    # 3. Paramètres IML officiels
    if int(st.get("duree_lecture_sec") or 0) != 120:
        errs.append(f"[{label}] duree_lecture_sec != 120")
    if int(st.get("duree_station_sec") or 0) != 780:
        errs.append(f"[{label}] duree_station_sec != 780")

    return errs


def sanitize_context_and_tasks(st: dict) -> bool:
    """Assainit de façon déterministe les mentions de discipline/spécialité dans consigne_candidat.contexte et taches_exactes."""
    cc = st.get("consigne_candidat")
    if not isinstance(cc, dict):
        return False
    changed = False

    ctx = str(cc.get("contexte") or "")
    new_ctx = ctx
    # Remplacements structurés de contextes hospitaliers/ambulatoires orientés vers un cadre neutre IML
    replacements = [
        (r"Consultation\s+(?:ambulatoire\s+|spécialisée\s+)?(?:d['’]|de\s+)(?:cardiologie|chirurgie|gyn[eé]cologie(?:\s+et\s+obst[eé]trique)?|obst[eé]trique|p[eé]diatrie|psychiatrie|neurologie|neurochirurgie|pneumologie|urologie|orthop[eé]die|traumatologie|ophtalmologie|ORL|endocrinologie|diab[eé]tologie|g[eé]riatrie|dermatologie|rhumatologie|h[eé]matologie|n[eé]phrologie|gastro[- ]?ent[eé]rologie|h[eé]patologie|infectiologie|oncologie|allergologie|m[eé]decine\s+interne(?:\s+g[eé]n[eé]rale)?)",
         "Consultation ambulatoire générale"),
        (r"(?:Unité|Service|Département)\s+(?:d['’]hospitalisation\s+)?(?:d['’]|de\s+)(?:cardiologie|chirurgie|gyn[eé]cologie(?:\s+et\s+obst[eé]trique)?|obst[eé]trique|p[eé]diatrie|psychiatrie|neurologie|neurochirurgie|pneumologie|urologie|orthop[eé]die|traumatologie|ophtalmologie|ORL|endocrinologie|diab[eé]tologie|g[eé]riatrie|dermatologie|rhumatologie|h[eé]matologie|n[eé]phrologie|gastro[- ]?ent[eé]rologie|h[eé]patologie|infectiologie|oncologie|allergologie|m[eé]decine\s+interne(?:\s+g[eé]n[eé]rale)?)",
         "Unité hospitalière de soins généraux"),
        (r"m[eé]decin\s+assistant(?:\(e\))?\s+en\s+(?:cardiologie|chirurgie|gyn[eé]cologie|obst[eé]trique|p[eé]diatrie|psychiatrie|neurologie|neurochirurgie|pneumologie|urologie|orthop[eé]die|traumatologie|ophtalmologie|ORL|endocrinologie|diab[eé]tologie|g[eé]riatrie|dermatologie|rhumatologie|h[eé]matologie|n[eé]phrologie|gastro[- ]?ent[eé]rologie|h[eé]patologie|infectiologie|oncologie|m[eé]decine\s+interne(?:\s+g[eé]n[eé]rale)?|m[eé]decine\s+de\s+famille)",
         "médecin assistant"),
        (r"Urgences\s+(?:chirurgicales|gyn[eé]cologiques(?:\s+et\s+obst[eé]tricales)?|p[eé]diatriques|psychiatriques|ophtalmologiques|neurologiques|cardiologiques|urologiques|orthop[eé]diques|traumatologiques|ORL)\s+d['’](?:un|une)\s+h[oô]pital\s+(?:cantonal|universitaire|r[eé]gional)(?:\s*\([^)]*\))?",
         "Service des urgences d'un hôpital cantonal"),
        (r"Service\s+des\s+urgences\s+g[eé]n[eé]rales\s*/\s*psychiatriques\s+d['’]un\s+h[oô]pital\s+cantonal(?:\s*\([^)]*\))?",
         "Service des urgences d'un hôpital cantonal"),
        (r"Cabinet\s+de\s+(?:m[eé]decine\s+(?:de\s+famille|interne(?:\s+g[eé]n[eé]rale)?)|gyn[eé]cologie|p[eé]diatrie|psychiatrie|cardiologie|dermatologie|neurologie|ophtalmologie|urologie|rhumatologie|endocrinologie|g[eé]riatrie|pneumologie|ORL)",
         "Cabinet médical de premier recours"),
        (r"Permanence\s+m[eé]dico[- ]chirurgicale",
         "Permanence médicale"),
        (r"\b(?:urgences\s+)?(?:g[eé]n[eé]rales\s*/\s*)?(?:cardiologiques?|chirurgicales?|gyn[eé]cologiques?|obst[eé]tricales?|p[eé]diatriques?|psychiatriques?|neurologiques?|pneumologiques?|urologiques?|orthop[eé]diques?|traumatologiques?|ophtalmologiques?|endocrinologiques?|g[eé]riatriques?|dermatologiques?|rhumatologiques?|h[eé]matologiques?|n[eé]phrologiques?|h[eé]patologiques?|infectiologiques?)\b",
         "médicales"),
        (r"\b(?:de\s+|d['’])?(?:cardiologie|chirurgie|gyn[eé]cologie|obst[eé]trique|p[eé]diatrie|psychiatrie|neurologie|neurochirurgie|pneumologie|urologie|orthop[eé]die|traumatologie|ophtalmologie|otorhinolaryngologie|ORL|endocrinologie|diab[eé]tologie|g[eé]riatrie|dermatologie|rhumatologie|h[eé]matologie|n[eé]phrologie|gastro[- ]?ent[eé]rologie|h[eé]patologie|infectiologie|oncologie|m[eé]decine\s+interne|m[eé]decine\s+de\s+famille)\b",
         "médecine générale"),
    ]
    for pat, rep in replacements:
        new_ctx = re.sub(pat, rep, new_ctx, flags=re.IGNORECASE)
    new_ctx = re.sub(r"\(\s*\)", "", new_ctx)
    new_ctx = re.sub(r"\s{2,}", " ", new_ctx).strip()
    if new_ctx != ctx:
        cc["contexte"] = new_ctx
        changed = True

    if isinstance(cc.get("taches_exactes"), list):
        new_tasks = []
        t_changed = False
        for t in cc["taches_exactes"]:
            nt = FORBIDDEN_SPEC_RE.sub("clinique", str(t))
            nt = re.sub(r"\bneuro-?vestibulaire\b", "ciblé", nt, flags=re.IGNORECASE)
            nt = re.sub(r"\bsyndrome\s+vestibulaire\b", "tableau clinique", nt, flags=re.IGNORECASE)
            nt = re.sub(r"\bclinique\s+cibl[eé]\s+cibl[eé]", "clinique ciblé", nt, flags=re.IGNORECASE)
            if nt != str(t):
                t_changed = True
            new_tasks.append(nt)
        if t_changed:
            cc["taches_exactes"] = new_tasks
            changed = True

    return changed


def check_frontend_conformity(html_path: Path) -> list[str]:
    errs: list[str] = []
    if not html_path.exists():
        return [f"Frontend introuvable: {html_path}"]
    src = html_path.read_text(encoding="utf-8")

    if "Station numéro_" not in src:
        errs.append("[Frontend] Étiquette obligatoire 'Station numéro_' absente de app/index.html")
    if "getBlindMotif(" in src:
        errs.append("[Frontend] Fonction interdite 'getBlindMotif' encore présente dans app/index.html")
    if re.search(r"Poste\s*#\$\{s\.numero\}\s*·\s*\$\{esc\(s\.specialite\)\}", src):
        errs.append("[Frontend] Sidebar simulateur affiche encore 'Poste # · specialite' en mode verrouillé")
    if re.search(r"Poste\s*#\$\{st\.numero\}\s*·\s*\$\{esc\(st\.specialite\)\}", src):
        errs.append("[Frontend] En-tête simulateur affiche encore 'Poste # · specialite' en mode verrouillé")
    if re.search(r"`\$\{s\.id\}.*getBlindMotif|unl\s*\?\s*esc\(s\.titre\)\s*:\s*esc\(getBlindMotif", src):
        errs.append("[Frontend] Liste Épreuves Blanches divulgue encore getBlindMotif avant déblocage")
    # Vérifier que renderEpreuves masque s.specialite quand !unl
    m_ep = re.search(r"function renderEpreuves\(\).*?document\.getElementById\(\"v-epreuves\"\)", src, re.DOTALL)
    if m_ep and re.search(r"<td><span class=\"badge-sys\">\$\{esc\(s\.specialite\)\}</span>", m_ep.group(0)):
        errs.append("[Frontend] renderEpreuves affiche s.specialite sans vérifier !unl")
    # Vérifier que Prompts 4 IA vérifie !isUnlocked avant d'afficher les prompts complets (<pre id="p1">)
    m_ia = re.search(r"\} else \{\s*if \(!isUnlocked\) \{.*?cpBlindPrompt.*?document\.getElementById\(\"simDetail\"\)", src, re.DOTALL)
    if not m_ia:
        errs.append("[Frontend] Onglet Prompts 4 IA ne protège pas ses prompts avec !isUnlocked + cpBlindPrompt")

    return errs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--audit-only", action="store_true", help="Vérifie 100% stations + frontend sans modifier")
    ap.add_argument("--sanitize-stations", action="store_true", help="Assainit les fuites de discipline dans consigne_candidat puis re-audite")
    args = ap.parse_args()

    data = json.loads(STATIONS_PATH.read_text(encoding="utf-8"))
    stations = data.get("stations", [])

    if args.sanitize_stations:
        fixed = 0
        for st in stations:
            if sanitize_context_and_tasks(st):
                fixed += 1
        if fixed:
            tmp = STATIONS_PATH.with_suffix(".tmp")
            tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
            tmp.replace(STATIONS_PATH)
        print(f"[SANITIZE] {fixed} station(s) assainie(s) sur {len(stations)}.")

    all_errs: list[str] = []
    for st in stations:
        all_errs.extend(check_station_conformity(st))
    all_errs.extend(check_frontend_conformity(HTML_PATH))

    print(f"[AUDIT CS CONFORMITY] {len(stations)} stations contrôlées + frontend | {len(all_errs)} faille(s) détectée(s)")
    for e in all_errs[:50]:
        print("  -", e)
    if len(all_errs) > 50:
        print(f"  ... et {len(all_errs) - 50} autres.")

    return 0 if not all_errs else 1


if __name__ == "__main__":
    raise SystemExit(main())
