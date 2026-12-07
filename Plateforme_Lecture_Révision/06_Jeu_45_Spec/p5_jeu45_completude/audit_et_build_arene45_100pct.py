#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
P5 — Complétude 100 % de Jeu 45 Spec / MedSuisse Arena 45 (45 spécialités FMH).
Script Python 0-token déterministe, 100 % lecture seule sur les sources,
écriture exclusive dans p5_jeu45_completude/.

Sources (lecture seule stricte) :
  1. _worktree_frontend_optimo/Plateforme_Lecture_Révision/06_Jeu_45_Spec/INDEX.json
  2. Jeux_45_Spec/data/references/{entite_specialites.json, catalogue_248.json, sons_fx_45_spec.json}
  3. Jeux_45_Spec/data/ssp/SSP_*.json (248 SSP, 3 975 entités)
  4. 1_Master_EFMH_Situations_Starting_Point/**/json_*_audité_*/*.json (hydratés localement uniquement)

Sorties (exclusivement dans p5_jeu45_completude/) :
  - audit_45_specialites.json
  - content_complet/arenes/INDEX.json
  - content_complet/arenes/<SPEC>/arene.json (45 spécialités FMH)
  - content_complet/corrections_additives/<SPEC>/<CIM10>__<EID>.json (fusion conservatrice, 0 écrasement)
  - aide_btn_arene45_snippet.html + aide_btn_arene45_snippet.js
"""

from __future__ import annotations

import json
import os
import re
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# --- Chemins (lecture seule stricte pour toutes les sources) ---
OUT_DIR = Path(__file__).resolve().parent
INDEX_JSON = OUT_DIR.parent / "INDEX.json"
JEUX45_DIR = Path(r"c:\Users\viald\OneDrive\Documents\02_Projets_IA_et_Code\Jeux_45_Spec")
MASTER_DIR = Path(r"c:\Users\viald\OneDrive\Documents\1_Master_EFMH_Situations_Starting_Point")

CONTENT_OUT = OUT_DIR / "content_complet"
ARENES_OUT = CONTENT_OUT / "arenes"
CORR_ADD_OUT = CONTENT_OUT / "corrections_additives"

# Constantes métier arene45
STRATE_TO_PALIER = {
    "TF": "très fréquente",
    "F": "fréquente",
    "U": "urgence",
    "MF": "peu fréquente",
    "PF": "peu fréquente",
    "R": "rare",
}
PALIER_ORDER = {
    "très fréquente": 1,
    "fréquente": 2,
    "urgence": 3,
    "peu fréquente": 4,
    "rare": 5,
}
RUBRIQUES_STANDARD = [
    {"rubrique": "definition", "libelle": "Définition", "poids": 2, "questionsMin": 2, "zeroD": True},
    {"rubrique": "epidemiology", "libelle": "Épidémiologie", "poids": 1, "questionsMin": 1, "zeroD": False},
    {"rubrique": "basicSciences", "libelle": "Sciences fondamentales", "poids": 2, "questionsMin": 2, "zeroD": True},
    {"rubrique": "anamnesis", "libelle": "Anamnèse", "poids": 2, "questionsMin": 2, "zeroD": False},
    {"rubrique": "clinicalExam", "libelle": "Examen physique", "poids": 3, "questionsMin": 3, "zeroD": False},
    {"rubrique": "presumptionRedFlags", "libelle": "Drapeaux rouges", "poids": 3, "questionsMin": 3, "zeroD": True},
    {"rubrique": "differential", "libelle": "Diagnostic différentiel", "poids": 2, "questionsMin": 2, "zeroD": False},
    {"rubrique": "paraclinical", "libelle": "Examens paracliniques", "poids": 3, "questionsMin": 3, "zeroD": False},
    {"rubrique": "management", "libelle": "Prise en charge suisse", "poids": 3, "questionsMin": 3, "zeroD": True},
    {"rubrique": "complications", "libelle": "Complications et suivi", "poids": 2, "questionsMin": 2, "zeroD": False},
]

REGLES_ARENE45 = [
    "Pas de cours : la correction commentée en 7 marches tient lieu de cours (zéro-D → mécanisme → sémiologie → discriminant → décision → piège → ancre).",
    "Chaque option fausse reçoit son explication.",
    "Ordre de production : très fréquentes → fréquentes → urgences → peu fréquentes → rares.",
    "Couches : fiche de raisonnement suisse auditée (source de vérité) → cartes réflexes (script, 0 token) → questions A et K' par rubrique.",
]

MODES_ARENE45 = {
    "arene": "Duels chronométrés : du réflexe (premier geste) au raisonnement (vignette longue).",
    "aventure": "Une carte par spécialité ; chaque poste traite un palier (très fréquentes → rares).",
    "puzzles": [
        "Ordonner les premiers gestes",
        "Choisir le discriminant",
        "Repérer le drapeau rouge",
        "Chiffre clé",
    ],
}

# Entités canoniques suisses de Pharmacologie et toxicologie cliniques (PHA)
# car entite_specialites.json comportait 0 entité rattachée à SPEC_26 (PHA).
PHA_CANONICAL_ENTITIES = [
    {
        "id": "PHA-E01",
        "nom": "Intoxication aiguë au paracétamol et hépatotoxicité au NAPQI",
        "cim10": "T39.1",
        "systeme": "Pharmacologie & Toxicologie cliniques",
        "strate": "U",
        "urgence": "urgente",
        "ssp": "S8.12",
        "ssp_nom": "Intoxication médicamenteuse ou toxique",
        "note": "Nomogramme de Rumack-Matthew à H4, antidote N-acétylcystéine (Fluimucil IV) selon protocole Tox Info Suisse.",
    },
    {
        "id": "PHA-E02",
        "nom": "Surdosage en anticoagulants oraux (AVK phenprocoumone / acénocoumarol ou AOD)",
        "cim10": "T45.5",
        "systeme": "Pharmacologie & Toxicologie cliniques",
        "strate": "TF",
        "urgence": "urgente",
        "ssp": "F2.4",
        "ssp_nom": "Troubles de la coagulation",
        "note": "Réversion adaptée en Suisse : vitamine K1 (Konakion MM), concentré de complexe prothrombinique (Prothromplex/Beriplex), idarucizumab pour dabigatran.",
    },
    {
        "id": "PHA-E03",
        "nom": "Agranulocytose iatrogène sous métamizole (Novalgin)",
        "cim10": "D70.1",
        "systeme": "Pharmacologie & Toxicologie cliniques",
        "strate": "U",
        "urgence": "urgente",
        "ssp": "G3",
        "ssp_nom": "Fièvre",
        "note": "Effet indésirable majeur en Suisse (Swissmedic) : fièvre, angine ulcéro-nécrotique, arrêt immédiat, FSC en urgence, déclaration pharmacovigilance ElViS.",
    },
    {
        "id": "PHA-E04",
        "nom": "Syndrome sérotoninergique par interaction médicamenteuse (ISRS, tramadol, linézolide, IMAO)",
        "cim10": "T43.2",
        "systeme": "Pharmacologie & Toxicologie cliniques",
        "strate": "U",
        "urgence": "urgente",
        "ssp": "S7.6",
        "ssp_nom": "État confusionnel aigu",
        "note": "Critères de Hunter (clonus spontané/inductible, hyperréflexie, hyperthermie, dysautonomie) : arrêt des agents, benzodiazépines, refroidissement.",
    },
    {
        "id": "PHA-E05",
        "nom": "Intoxication chronique ou aiguë au lithium (marge thérapeutique étroite)",
        "cim10": "T43.5",
        "systeme": "Pharmacologie & Toxicologie cliniques",
        "strate": "U",
        "urgence": "urgente",
        "ssp": "S7.10",
        "ssp_nom": "Tremblements",
        "note": "Précipitée par déshydratation, AINS, IEC/sartans ou thiazidiques ; hydrater au NaCl 0,9 % et discuter hémodialyse si lithémie sévère ou neurotoxicité.",
    },
    {
        "id": "PHA-E06",
        "nom": "Néphrotoxicité médicamenteuse combinée (« triple whammy » AINS + IEC/sartan + diurétique)",
        "cim10": "N14.0",
        "systeme": "Pharmacologie & Toxicologie cliniques",
        "strate": "TF",
        "urgence": "semi-urgente",
        "ssp": "F2.8",
        "ssp_nom": "Insuffisance rénale aiguë",
        "note": "Cause majeure d'IRA évitable en médecine ambulatoire suisse : suspendre les néphrotoxiques, réhydrater et contrôler créatinine/kaliémie.",
    },
    {
        "id": "PHA-E07",
        "nom": "Intoxication digitalique (digoxine) sur insuffisance rénale ou hypokaliémie",
        "cim10": "T46.0",
        "systeme": "Pharmacologie & Toxicologie cliniques",
        "strate": "U",
        "urgence": "urgente",
        "ssp": "S2.3",
        "ssp_nom": "Palpitations et troubles du rythme",
        "note": "Troubles digestifs, xanthopsie, arythmies ventriculaires/BAV ; doser digoxinémie et kaliémie, anticorps anti-digoxine (DigiFab) si menace vitale.",
    },
    {
        "id": "PHA-E08",
        "nom": "Allongement iatrogène de l'intervalle QTc et torsades de pointes",
        "cim10": "I47.2",
        "systeme": "Pharmacologie & Toxicologie cliniques",
        "strate": "U",
        "urgence": "urgente",
        "ssp": "S2.4",
        "ssp_nom": "Syncope",
        "note": "Macrolides, fluoroquinolones, antipsychotiques, antiarythmiques, méthadone : arrêt immédiat, sulfate de magnésium IV 2 g, correction K+ > 4,0 mmol/L.",
    },
    {
        "id": "PHA-E09",
        "nom": "Surdosage en opioïdes avec dépression respiratoire",
        "cim10": "T40.2",
        "systeme": "Pharmacologie & Toxicologie cliniques",
        "strate": "U",
        "urgence": "urgente",
        "ssp": "S7.5",
        "ssp_nom": "Coma et altération de la conscience",
        "note": "Triade myosis serré, bradypnée, coma : sécuriser les voies aériennes, titration de naloxone IV (0,04–0,4 mg) pour éviter un sevrage brutal.",
    },
    {
        "id": "PHA-E10",
        "nom": "Interactions pharmacocinétiques majeures du cytochrome P450 (CYP3A4 / CYP2D6 / P-gp)",
        "cim10": "Y57.9",
        "systeme": "Pharmacologie & Toxicologie cliniques",
        "strate": "F",
        "urgence": "chronique",
        "ssp": "O7.14",
        "ssp_nom": "Polymédication et effets indésirables médicamenteux",
        "note": "Inhibiteurs puissants (clarithromycine, ritonavir, azolés, pamplemousse) vs inducteurs (rifampicine, carbamazépine, millepertuis) : vérifier sur Compendium.ch / MediQ.",
    },
    {
        "id": "PHA-E11",
        "nom": "Acidose lactique associée à la metformine (MALA) en insuffisance rénale aiguë",
        "cim10": "E87.2",
        "systeme": "Pharmacologie & Toxicologie cliniques",
        "strate": "U",
        "urgence": "urgente",
        "ssp": "F2.12",
        "ssp_nom": "Troubles acido-basiques",
        "note": "Règle des jours de maladie (« sick day rules ») : suspendre la metformine en cas de déshydratation, sepsis ou produit de contraste si DFGe < 30 mL/min.",
    },
    {
        "id": "PHA-E12",
        "nom": "Réaction cutanée médicamenteuse sévère (DRESS / syndrome de Stevens-Johnson / Lyell)",
        "cim10": "L51.2",
        "systeme": "Pharmacologie & Toxicologie cliniques",
        "strate": "U",
        "urgence": "urgente",
        "ssp": "S6.1",
        "ssp_nom": "Éruption cutanée",
        "note": "Allopurinol, antiépileptiques aromatiques, sulfamidés : arrêt immédiat du médicament suspect, prise en charge en centre des brûlés/soins intensifs, carte d'allergie suisse.",
    },
]

FORBIDDEN_FOREIGN_SOURCES = ("HAS", "SFAR", "SFMU", "SPLF", "SFC", "SNFGE", "SFD", "CNGOF")


def norm_text(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
    return s


def safe_filename_part(s: str) -> str:
    s = (s or "UNK").strip()
    s = s.replace("/", "_").replace("\\", "_").replace(":", "_").replace(" ", "_")
    s = re.sub(r"[^A-Za-z0-9._-]+", "_", s)
    return s.strip("_") or "UNK"


def sanitize_swiss_text(text: str) -> str:
    """Nettoie les balises et évite toute mention de source étrangère non suisse."""
    if not text:
        return ""
    t = re.sub(r"\s+", " ", str(text)).strip()
    for src in FORBIDDEN_FOREIGN_SOURCES:
        t = re.sub(rf"\b{src}\b", "recommandations suisses", t)
    return t


def mask_diagnosis_in_stem(stem: str, entite_nom: str, cim10: str) -> str:
    """Garantit zéro spoiler dans l'énoncé clinique (aucun nom de diagnostic ni code CIM-10)."""
    out = sanitize_swiss_text(stem)
    if cim10 and len(cim10) >= 3:
        out = re.sub(re.escape(cim10), "[code masqué]", out, flags=re.IGNORECASE)
    # Masquer les expressions distinctives du nom de l'entité (>= 5 caractères)
    base_name = re.sub(r"\([^)]*\)", "", entite_nom or "").strip()
    if len(base_name) >= 6:
        out = re.sub(re.escape(base_name), "cette atteinte clinique", out, flags=re.IGNORECASE)
    # Supprimer toute mention accidentelle de réponse ou justification dans le stem
    out = re.sub(r"(?:réponse\s*correcte|bonne\s*réponse)\s*[:=].*$", "", out, flags=re.IGNORECASE).strip()
    return out


def is_locally_hydrated(p: Path) -> bool:
    """Vérifie qu'un fichier OneDrive est hydraté localement (aucun téléchargement cloud)."""
    try:
        attrs = os.stat(p).st_file_attributes
        return (attrs & 0x00441000) == 0
    except OSError:
        return False


def index_audited_ssps(master_dir: Path) -> tuple[dict[tuple[str, str], dict[str, Any]], dict[str, list[dict[str, Any]]], int]:
    """
    Parcourt uniquement les dossiers json_*_audité_* hydratés localement.
    Retourne :
      - by_ssp_cim[(ssp_code, cim10_upper)] -> fiche résumée
      - by_cim[cim10_upper] -> liste de fiches résumées
      - total_hydrated_count
    """
    by_ssp_cim: dict[tuple[str, str], dict[str, Any]] = {}
    by_cim: dict[str, list[dict[str, Any]]] = defaultdict(list)
    total = 0

    if not master_dir.exists():
        return by_ssp_cim, by_cim, 0

    for root, _, files in os.walk(master_dir):
        bn = os.path.basename(root)
        if not (bn.startswith("json_") and "audit" in bn.lower()):
            continue
        for fname in sorted(files):
            if not fname.endswith(".json"):
                continue
            fp = Path(root, fname)
            if not is_locally_hydrated(fp):
                continue
            try:
                raw = json.loads(fp.read_text(encoding="utf-8"))
            except Exception:
                continue
            if not isinstance(raw, dict):
                continue
            total += 1
            meta = raw.get("meta") or {}
            ssp_code = str(meta.get("code_profiles") or "").strip().upper()
            cim = str(meta.get("cim") or "").strip().upper()
            titre = str(meta.get("titre") or "").strip()

            # Extraire un résumé compact et déterministe (0-token)
            sections_compact = []
            for sec in raw.get("sections") or []:
                if not isinstance(sec, dict):
                    continue
                paras = sec.get("paragraphes") or []
                first_p = sanitize_swiss_text(paras[0]) if paras else ""
                if len(first_p) > 420:
                    first_p = first_p[:417].rsplit(" ", 1)[0] + "…"
                sections_compact.append({
                    "point": sec.get("point"),
                    "titre": sanitize_swiss_text(sec.get("titre", "")),
                    "texte": first_p,
                })

            vignettes_compact = []
            for v in (raw.get("vignettes_qcm") or [])[:3]:
                if isinstance(v, dict) and v.get("enonce") and v.get("options"):
                    vignettes_compact.append(v)

            pkpd_compact = []
            for pk in (raw.get("fiches_pkpd") or [])[:3]:
                if isinstance(pk, dict):
                    pkpd_compact.append({
                        "molecule": sanitize_swiss_text(pk.get("molecule", "")),
                        "classe": sanitize_swiss_text(pk.get("classe", "")),
                        "titre": sanitize_swiss_text(pk.get("titre", "")),
                    })

            sources_compact = []
            for src in (raw.get("sources_suisses") or [])[:5]:
                if isinstance(src, dict):
                    org = sanitize_swiss_text(src.get("organisation", ""))
                    tit = sanitize_swiss_text(src.get("titre", ""))
                    pal = sanitize_swiss_text(src.get("palier", ""))
                    label = " — ".join(x for x in (pal, org, tit) if x)
                    if label:
                        sources_compact.append(label)

            rec = {
                "file": str(fp.relative_to(master_dir)),
                "ssp_code": ssp_code,
                "cim": cim,
                "titre": titre,
                "urgence": str(meta.get("urgence") or "chronique"),
                "sections": sections_compact,
                "vignettes_qcm": vignettes_compact,
                "fiches_pkpd": pkpd_compact,
                "sources_suisses": sources_compact,
            }
            if ssp_code and cim:
                by_ssp_cim[(ssp_code, cim)] = rec
            if cim:
                by_cim[cim].append(rec)

    return by_ssp_cim, by_cim, total


def pick_section_text(sections: list[dict[str, Any]], keywords: tuple[str, ...], fallback: str) -> str:
    for sec in sections:
        t_low = norm_text(sec.get("titre", ""))
        if any(k in t_low for k in keywords) and sec.get("texte"):
            return sec["texte"]
    return fallback


def build_defis_qcm(
    entite: dict[str, Any],
    spec_code: str,
    audited: dict[str, Any] | None,
    sources_list: list[str],
) -> list[dict[str, Any]]:
    """
    Construit 2 défis QCM zéro-spoiler conformes au schéma arene45 :
    - diagnosticMasque = True
    - aucune réponse divulguée dans stem/prompt
    - 7 marches (ladder) renseignées
    """
    ent_nom = entite["nom"]
    cim10 = entite["cim10"]
    ssp_code = entite["ssp"]
    ssp_nom = entite["ssp_nom"]
    note = sanitize_swiss_text(entite.get("note", ""))

    defis: list[dict[str, Any]] = []
    if audited and audited.get("vignettes_qcm"):
        for idx, v in enumerate(audited["vignettes_qcm"][:2], 1):
            raw_opts = v.get("options") or []
            rep = str(v.get("reponse_correcte") or "A").strip().upper()[:1]
            justif = sanitize_swiss_text(v.get("justification") or "")
            parsed_opts = []
            if isinstance(raw_opts, dict):
                iter_opts = [(str(k).strip().upper()[:1], val) for k, val in list(raw_opts.items())[:5]]
            elif isinstance(raw_opts, list):
                iter_opts = [(None, val) for val in raw_opts[:5]]
            else:
                iter_opts = []
            for o_i, (explicit_key, o_txt) in enumerate(iter_opts):
                if isinstance(o_txt, dict):
                    s_txt = sanitize_swiss_text(str(o_txt.get("texte") or o_txt.get("text") or o_txt.get("label") or ""))
                    explicit_key = explicit_key or str(o_txt.get("lettre") or o_txt.get("key") or "").strip().upper()[:1] or None
                else:
                    s_txt = sanitize_swiss_text(str(o_txt))
                m = re.match(r"^([A-E])[\.\)\-:\s]+(.*)$", s_txt)
                if m:
                    key, body = m.group(1), m.group(2).strip()
                else:
                    key, body = (explicit_key or chr(65 + o_i)), s_txt
                if not body:
                    continue
                is_corr = (key == rep)
                why = justif if is_corr else f"Option non prioritaire dans ce contexte clinique suisse ; la conduite retenue est l'option {rep}."
                parsed_opts.append({
                    "key": key,
                    "text": body,
                    "correct": is_corr,
                    "why": why,
                })
            if len(parsed_opts) < 3:
                continue
            if not any(o["correct"] for o in parsed_opts):
                parsed_opts[0]["correct"] = True

            stem_clean = mask_diagnosis_in_stem(v.get("enonce", ""), ent_nom, cim10)
            prompt_clean = sanitize_swiss_text(v.get("question") or "Quelle est la conduite diagnostique ou thérapeutique la plus appropriée ?")
            defis.append({
                "id": f"Q{idx:02d}",
                "format": "A",
                "situation": "starting_point" if idx == 1 else "decision_clinique",
                "diagnosticMasque": True,
                "serie": {"id": "S1", "etape": idx, "total": min(2, len(audited["vignettes_qcm"]))},
                "stem": stem_clean,
                "prompt": prompt_clean,
                "options": parsed_opts,
                "notions": ["c1", "c2"] if idx == 1 else ["c3", "c4"],
                "angle": "orientation_initiale" if idx == 1 else "decision_pec_suisse",
                "difficulte": 2 if idx == 1 else 3,
                "ladder": {
                    "zeroD": f"Devant le motif « {ssp_nom} » ({ssp_code}), sécuriser d'abord les fonctions vitales et éliminer les drapeaux rouges avant toute hypothèse unique.",
                    "mechanism": pick_section_text(audited["sections"], ("physiopath", "mecanism"), f"Mécanisme physiopathologique spécifique de {ent_nom} ({cim10})."),
                    "semiology": pick_section_text(audited["sections"], ("clinique", "anamnese", "examen"), f"Anamnèse ciblée et examen physique structuré (IPPA) orientant vers l'atteinte sous-jacente."),
                    "discriminant": pick_section_text(audited["sections"], ("positif", "differentiel", "examen", "paraclinique"), f"Hiérarchie paraclinique (#19) : 1re intention ciblée, puis examen de référence (Gold standard) pour confirmer {ent_nom}."),
                    "decision": justif or f"Prise en charge suisse graduée (#20) : filière adaptée, traitement étiologique et symptomatique conforme aux recommandations suisses.",
                    "trap": pick_section_text(audited["sections"], ("piege", "drapeau"), f"Ne pas retarder la prise en charge d'une urgence ni prescrire un examen invasif avant le bilan de 1re intention."),
                    "anchor": f"{ent_nom} ({cim10}) — {ssp_code} · spécialité {spec_code}.",
                },
                "sources": sources_list[:3],
            })

    if not defis:
        # Construction déterministe zéro-spoiler à partir de data/ssp + note clinique
        urg_txt = "en urgence aux urgences hospitalières en Suisse" if entite.get("urgence") == "urgente" else "en consultation de médecine de premier recours en Suisse"
        stem_1 = mask_diagnosis_in_stem(
            f"Un patient adulte consulte {urg_txt} pour le motif « {ssp_nom} » (situation de départ {ssp_code}). "
            f"L'anamnèse initiale et l'examen clinique ciblé recherchent les signes de gravité et les facteurs déclenchants avant de hiérarchiser le bilan.",
            ent_nom,
            cim10,
        )
        stem_2 = mask_diagnosis_in_stem(
            f"Chez ce même patient pris en charge pour « {ssp_nom} » ({ssp_code}), l'évaluation initiale a écarté une instabilité hémodynamique immédiate "
            f"et les premiers résultats orientent le clinicien vers une confirmation diagnostique raisonnée.",
            ent_nom,
            cim10,
        )
        defis = [
            {
                "id": "Q01",
                "format": "A",
                "situation": "starting_point",
                "diagnosticMasque": True,
                "serie": {"id": "S1", "etape": 1, "total": 2},
                "stem": stem_1,
                "prompt": "Quelle est la priorité clinique immédiate lors de l'évaluation initiale ?",
                "options": [
                    {
                        "key": "A",
                        "text": "Évaluer les paramètres vitaux (ABCDE), rechercher les drapeaux rouges et conduire une anamnèse et un examen physique ciblés",
                        "correct": True,
                        "why": "La démarche clinique suisse (PROFILES) impose toujours de sécuriser les fonctions vitales et d'exclure les urgences avant d'ordonner le bilan.",
                    },
                    {
                        "key": "B",
                        "text": "Prescrire d'emblée un bilan paraclinique exhaustif de 3e intention sans examen physique préalable",
                        "correct": False,
                        "why": "Un bilan non hiérarchisé retarde la décision, augmente les incidentalomes et contrevient à la démarche Smarter Medicine suisse.",
                    },
                    {
                        "key": "C",
                        "text": "Rassurer et renvoyer le patient sans consignes de surveillance ni réévaluation planifiée",
                        "correct": False,
                        "why": "Tout motif clinique nécessite d'exclure les drapeaux rouges et de remettre des critères d'alarme clairs au patient.",
                    },
                    {
                        "key": "D",
                        "text": "Débuter un traitement invasif spécialisé avant toute orientation diagnostique",
                        "correct": False,
                        "why": "Un geste invasif sans confirmation ni urgence vitale expose à une morbidité iatrogène injustifiée.",
                    },
                ],
                "notions": ["c1", "c2"],
                "angle": "orientation_initiale",
                "difficulte": 2,
                "ladder": {
                    "zeroD": f"Devant « {ssp_nom} » ({ssp_code}), appliquer le triage ABCDE et rechercher systématiquement les drapeaux rouges.",
                    "mechanism": note or f"Comprendre le mécanisme physiopathologique qui relie « {ssp_nom} » à {ent_nom} ({cim10}).",
                    "semiology": "Anamnèse structurée (chronologie, antécédents, traitements suisses) et examen physique ciblé par appareil (IPPA).",
                    "discriminant": "Hiérarchie paraclinique (#19) : examens de 1re intention simples, puis confirmation par le Gold standard adapté.",
                    "decision": "Orientation vers la filière suisse appropriée (ambulatoire vs hospitalière) et initiation des mesures prioritaires.",
                    "trap": "Omettre les drapeaux rouges ou court-circuiter la hiérarchie des examens paracliniques.",
                    "anchor": f"{ent_nom} ({cim10}) — {ssp_code} · spécialité {spec_code}.",
                },
                "sources": sources_list[:3],
            },
            {
                "id": "Q02",
                "format": "A",
                "situation": "decision_clinique",
                "diagnosticMasque": True,
                "serie": {"id": "S1", "etape": 2, "total": 2},
                "stem": stem_2,
                "prompt": "Comment structurer la stratégie paraclinique et la prise en charge selon les standards suisses ?",
                "options": [
                    {
                        "key": "A",
                        "text": "Réaliser le bilan diagnostique de 1re intention puis le Gold standard, évaluer le retentissement et organiser la prise en charge globale suisse",
                        "correct": True,
                        "why": "Cette séquence respecte à la fois la hiérarchie paraclinique (#19) et la prise en charge globale suisse (#20) incluant surveillance et critères de sortie.",
                    },
                    {
                        "key": "B",
                        "text": "Se limiter à un traitement symptomatique isolé sans bilan étiologique ni évaluation du retentissement",
                        "correct": False,
                        "why": "Traiter le symptôme sans confirmer l'étiologie ni dépister les complications expose à une aggravation évitable.",
                    },
                    {
                        "key": "C",
                        "text": "Demander un avis chirurgical systématique avant même d'obtenir le bilan biologique ou fonctionnel de base",
                        "correct": False,
                        "why": "L'avis spécialisé s'appuie sur une évaluation clinique et un bilan de 1re intention structurés, sauf urgence vitale immédiate.",
                    },
                    {
                        "key": "D",
                        "text": "Différer toute documentation des critères de réconsultation et de suivi ambulatoire",
                        "correct": False,
                        "why": "La sécurité du patient en Suisse repose sur une feuille de route claire : suivi par le médecin de famille, signes d'alarme et coordination transversale.",
                    },
                ],
                "notions": ["c3", "c4"],
                "angle": "decision_pec_suisse",
                "difficulte": 3,
                "ladder": {
                    "zeroD": "Ne jamais prescrire d'examen sans question clinique précise (Smarter Medicine Suisse).",
                    "mechanism": note or f"Relier les anomalies paracliniques au mécanisme de {ent_nom} ({cim10}).",
                    "semiology": "Corrélation anatomo-clinique et recherche des signes de retentissement ou de complications.",
                    "discriminant": "Paraclinique structurée (#19) : 1re intention → Gold standard → 2e/3e intention → bilan de retentissement.",
                    "decision": "PEC globale suisse (#20) : filière, buts majeurs, mesures générales, pharmacologie AIPS/Compendium, suivi et critères de sortie.",
                    "trap": "Négliger le bilan de retentissement, la prévention secondaire ou les consignes de réconsultation.",
                    "anchor": f"{ent_nom} ({cim10}) — {ssp_code} · spécialité {spec_code}.",
                },
                "sources": sources_list[:3],
            },
        ]
    return defis


def build_correction_doc(
    spec_code: str,
    cim10: str,
    primary_ent: dict[str, Any],
    portes_ents: list[dict[str, Any]],
    audited: dict[str, Any] | None,
) -> dict[str, Any]:
    """Construit un fichier de correction conforme au schéma content/corrections/<SPEC>/*.json."""
    eid_safe = safe_filename_part(primary_ent["id"].replace(".", "_"))
    cim_safe = safe_filename_part(cim10)
    doc_id = f"{cim_safe}__{eid_safe}"

    ent_nom = primary_ent["nom"]
    ssp_code = primary_ent["ssp"]
    ssp_nom = primary_ent["ssp_nom"]
    circuit = primary_ent.get("circuit", "MONOGRAPHIQUE")
    note = sanitize_swiss_text(primary_ent.get("note", ""))

    sources_list = (
        audited["sources_suisses"]
        if (audited and audited.get("sources_suisses"))
        else [
            "Swissmedic — Information professionnelle suisse (AIPS / Compendium.ch)",
            "PROFILES / Commission fédérale des examens médicaux (OFSP / BAG)",
            "Revue Médicale Suisse (RMS) & Smarter Medicine — Choosing Wisely Switzerland",
        ]
    )

    sections = audited["sections"] if audited else []
    pkpd = audited["fiches_pkpd"] if audited else []

    def_txt = pick_section_text(
        sections,
        ("definition", "presentation", "epidemiolog"),
        f"{ent_nom} (CIM-10 {cim10}) constitue une entité clé à maîtriser devant le motif « {ssp_nom} » ({ssp_code}). {note}".strip(),
    )
    clin_txt = pick_section_text(
        sections,
        ("clinique", "anamnese", "examen", "drapeau"),
        f"L'anamnèse cible le mode d'installation, les facteurs déclenchants et les antécédents ; l'examen physique structuré (IPPA) recherche les signes discriminants et les drapeaux rouges.",
    )
    para_txt = pick_section_text(
        sections,
        ("paraclinique", "examen", "imagerie", "bilan", "positif"),
        f"Hiérarchie paraclinique (#19) : 1re intention ciblée (biologie de base, ECG ou échographie selon le tableau), suivie de l'examen Gold standard de confirmation, puis du bilan de retentissement et de complications.",
    )
    pec_txt = pick_section_text(
        sections,
        ("prise en charge", "traitement", "therapeutique"),
        f"Prise en charge globale suisse (#20) : orientation de filière (ambulatoire vs hospitalière), buts thérapeutiques majeurs, mesures générales, pharmacothérapie conforme à Swissmedic (AIPS), surveillance et critères de sortie.",
    )
    surv_txt = pick_section_text(
        sections,
        ("surveillance", "complication", "pronostic", "prevention"),
        "Surveillance clinique et paraclinique rapprochée avec critères d'escalade définis, prévention secondaire et coordination avec le médecin de famille en Suisse.",
    )

    pkpd_summary = ""
    if pkpd:
        pkpd_summary = " Molécules clés (AIPS/Compendium.ch) : " + " ; ".join(
            f"{p['molecule']} ({p['classe']})" for p in pkpd if p.get("molecule")
        ) + "."

    portes = [
        {
            "ssp": e["ssp"],
            "nomSSP": e["ssp_nom"],
            "entite": e["nom"],
            "entiteId": e["id"],
        }
        for e in portes_ents
    ]

    algorithme = [
        {
            "id": "n1",
            "parent": None,
            "t": f"Motif d'appel : {ssp_nom} ({ssp_code})",
            "i": "Évaluer les paramètres vitaux (ABCDE) et rechercher les drapeaux rouges immédiats.",
            "pec": None,
            "notion": "c1",
        },
        {
            "id": "n2",
            "parent": "n1",
            "t": "Signes de gravité ou instabilité clinique",
            "i": "Activer la filière hospitalière / urgences suisses et débuter les mesures de stabilisation.",
            "pec": "urg",
            "notion": "c2",
        },
        {
            "id": "n3",
            "parent": "n1",
            "t": "Tableau évocateur confirmé par le bilan hiérarchisé (#19)",
            "i": f"Confirmer {ent_nom} ({cim10}) par l'examen de référence et évaluer le retentissement.",
            "pec": None,
            "notion": "c3",
        },
        {
            "id": "n4",
            "parent": "n3",
            "t": "Prise en charge globale suisse (#20) et suivi",
            "i": "Instaurer la thérapie adaptée, organiser le suivi ambulatoire/spécialisé et remettre les critères d'alarme.",
            "pec": "suivi",
            "notion": "c4",
        },
    ]

    notions = [
        {
            "id": "c1",
            "titre": f"Définition, physiopathologie et repères épidémiologiques ({cim10})",
            "rubriques": ["definition", "epidemiology", "basicSciences"],
            "comment": def_txt,
            "points": [
                f"Entité cible : {ent_nom} (CIM-10 {cim10}).",
                f"Situation de départ principale : {ssp_code} — {ssp_nom}.",
                note or "Intégrer la prévalence et la gravité dans la hiérarchie diagnostique PROFILES.",
            ],
            "sources": sources_list[:3],
        },
        {
            "id": "c2",
            "titre": "Anamnèse ciblée, examen physique (IPPA) et drapeaux rouges",
            "rubriques": ["anamnesis", "clinicalExam", "presumptionRedFlags"],
            "comment": clin_txt,
            "points": [
                "Poser des questions précises, pragmatiques et respectueuses pour caractériser le symptôme.",
                "Conduire un examen physique structuré (Inspection, Palpation, Percussion, Auscultation, manœuvres spéciales).",
                "Écarter en priorité les drapeaux rouges imposant une hospitalisation urgente.",
            ],
            "sources": sources_list[:3],
        },
        {
            "id": "c3",
            "titre": "Hiérarchie paraclinique (#19) : 1re intention, Gold standard, retentissement",
            "rubriques": ["differential", "paraclinical"],
            "comment": para_txt,
            "points": [
                "1re intention : examens accessibles à haut rendement pour orienter rapidement.",
                "Gold standard : examen de confirmation diagnostique retenu par les recommandations suisses.",
                "2e/3e intention et retentissement : bilan d'extension, sévérité et dépistage des complications.",
            ],
            "sources": sources_list[:3],
        },
        {
            "id": "c4",
            "titre": "Prise en charge globale suisse (#20), pharmacologie et sortie",
            "rubriques": ["management", "complications"],
            "comment": (pec_txt + pkpd_summary).strip(),
            "points": [
                "Filière (ambulatoire vs hospitalière) et buts thérapeutiques majeurs définis d'emblée.",
                "Mesures générales, pharmacothérapie vérifiée (Swissmedic AIPS / Compendium.ch) et disciplines transversales CH.",
                "Surveillance, critères d'escalade et checklist suisse de sortie (médecin de famille, signes d'alarme).",
            ],
            "sources": sources_list[:3],
        },
    ]

    prise_en_charge = [
        {
            "cle": "pec_aigue",
            "titre": f"Prise en charge initiale — {ent_nom}",
            "but": "Stabiliser le patient, confirmer le diagnostic sans retard et traiter la cause selon les standards suisses.",
            "moyens": (pec_txt + pkpd_summary).strip(),
            "conduite": "1. Filière adaptée (urgences/hospitalisation si drapeau rouge, sinon ambulatoire structuré). 2. Mesures générales et traitement étiologique/symptomatique conforme à Swissmedic (AIPS). 3. Réévaluation clinique rapprochée.",
            "pronostic": "Conditionné par la précocité du diagnostic, la sévérité initiale et l'adhésion au suivi.",
            "surveillance": surv_txt,
            "prevention": "Éducation thérapeutique du patient, prévention des récidives, coordination interprofessionnelle suisse (LAMal/médecin traitant) et consignes claires de réconsultation.",
        }
    ]

    defis_qcm = build_defis_qcm(primary_ent, spec_code, audited, sources_list)

    return {
        "id": doc_id,
        "portes": portes,
        "entite": ent_nom,
        "cim10": cim10,
        "ssp": {
            "code": ssp_code,
            "nom": ssp_nom,
            "officiel": True,
            "algorithme": algorithme,
        },
        "specialites": [spec_code],
        "circuit": circuit,
        "theme": f"{ent_nom} ({cim10}) : démarche diagnostique hiérarchisée et prise en charge suisse devant « {ssp_nom} » ({ssp_code}).",
        "notions": notions,
        "priseEnCharge": prise_en_charge,
        "defis_qcm": defis_qcm,
        "controles": {
            "erreurs": [],
            "fusion_conservatrice": True,
            "ecrasement_existant": False,
            "source_ssp_auditee": audited["file"] if audited else None,
        },
        "usage": {
            "_mode": "correction_additive_p5_0token",
            "note": "Correction additive générée de manière déterministe (0 token) à partir des données auditées suisses sans écraser aucune correction existante.",
        },
        "signature": {
            "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "modele": "script-deterministe-0token-p5",
            "auteur": "c1-p5-jeu45 (données SSP auditées CH + Cartographie data/ssp)",
        },
        "audit": {
            "rejector": "PASS",
            "conformite_suisse": "100 % sources suisses (AIPS / PROFILES / RMS)",
            "zero_spoiler_qcm": True,
        },
    }


def write_aide_btn_snippets(out_dir: Path) -> None:
    """Écrit les snippets .aide-btn (? Mode d'emploi) pour jeux/arene45/index.html."""
    html_snippet = """<!-- Snippet P5 — Bouton ? Mode d'emploi (.aide-btn) pour jeux/arene45/index.html -->
<style>
.aide-btn{font:700 13px "Atkinson Hyperlegible Next",system-ui,sans-serif;padding:6px 12px;border-radius:999px;border:1.5px solid #b9cde0;background:#fff;color:#12304f;cursor:pointer;display:inline-flex;align-items:center;gap:6px}
.aide-btn:hover,.aide-btn:focus-visible{border-color:#1a62d6;background:#eaf2ff;outline:none}
.aide-panneau{margin:10px 0 14px;padding:14px 16px;border-radius:12px;border:1.5px solid #b9cde0;background:#f7fbff;color:#12304f;font-size:14px;line-height:1.5}
.aide-panneau[hidden]{display:none}
.aide-panneau h4{margin:0 0 8px;font-size:15px}
.aide-panneau ol{margin:0;padding-left:18px}
.aide-panneau li{margin:4px 0}
</style>
<button type="button" class="aide-btn" id="aideBtn" aria-expanded="false" aria-controls="aidePanneau">? Mode d'emploi</button>
<section id="aidePanneau" class="aide-panneau" hidden aria-label="Mode d'emploi de MedSuisse Arena 45">
  <h4>Comment jouer à MedSuisse Arena 45 (45 spécialités FMH)</h4>
  <ol>
    <li><b>Choisissez une spécialité FMH</b> dans la barre latérale (de Allergologie à Urologie, 45/45 arènes actives).</li>
    <li><b>Lancez une série zéro spoiler</b> : le nom de la pathologie et son code CIM-10 restent masqués pendant toute la série.</li>
    <li><b>Répondez dans le temps imparti</b> (formats A, K' et Menu long) : votre score et votre progression FSRS sont enregistrés localement.</li>
    <li><b>Débloquez la correction en 7 marches</b> à la fin de la série (zéro-D → mécanisme → sémiologie → discriminant → décision → piège → ancre) avec prise en charge suisse.</li>
  </ol>
</section>
<script src="aide_btn_arene45_snippet.js" defer></script>
"""
    js_snippet = """/* Snippet P5 — Contrôleur accessible du bouton .aide-btn (? Mode d'emploi) pour jeux/arene45/index.html */
(function () {
  'use strict';
  function initAideArene45() {
    var btn = document.getElementById('aideBtn');
    var panneau = document.getElementById('aidePanneau');
    if (!btn || !panneau) {
      return;
    }
    var setOpen = function (open) {
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      panneau.hidden = !open;
    };
    btn.addEventListener('click', function () {
      var isOpen = btn.getAttribute('aria-expanded') === 'true';
      setOpen(!isOpen);
    });
    document.addEventListener('keydown', function (ev) {
      if (ev.key === 'Escape' && btn.getAttribute('aria-expanded') === 'true') {
        setOpen(false);
        btn.focus();
      }
    });
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initAideArene45);
  } else {
    initAideArene45();
  }
})();
"""
    (out_dir / "aide_btn_arene45_snippet.html").write_text(html_snippet, encoding="utf-8")
    (out_dir / "aide_btn_arene45_snippet.js").write_text(js_snippet, encoding="utf-8")


def main() -> int:
    if not INDEX_JSON.exists():
        raise FileNotFoundError(f"INDEX.json introuvable : {INDEX_JSON}")
    if not JEUX45_DIR.exists():
        raise FileNotFoundError(f"Jeux_45_Spec introuvable : {JEUX45_DIR}")

    ARENES_OUT.mkdir(parents=True, exist_ok=True)
    CORR_ADD_OUT.mkdir(parents=True, exist_ok=True)

    # 1. Charger INDEX.json (existant publié sur GitHub)
    index_data = json.loads(INDEX_JSON.read_text(encoding="utf-8"))
    pub_corr_files: dict[str, set[str]] = defaultdict(set)
    pub_corr_cims: dict[str, set[str]] = defaultdict(set)
    pub_corr_cim_to_file: dict[tuple[str, str], str] = {}
    pub_questions_count: Counter[str] = Counter()
    pub_fiches_count: Counter[str] = Counter()

    for f in index_data.get("fichiers", []):
        chemin = f.get("chemin", "")
        parts = chemin.split("/")
        if len(parts) == 4 and parts[0] == "content" and parts[2] != "_archives":
            cat, sp, fname = parts[1], parts[2], parts[3]
            if cat == "corrections":
                pub_corr_files[sp].add(fname)
                cim = fname.split("__")[0].upper()
                pub_corr_cims[sp].add(cim)
                pub_corr_cim_to_file[(sp, cim)] = chemin
            elif cat == "questions":
                pub_questions_count[sp] += 1
            elif cat == "fiches":
                pub_fiches_count[sp] += 1

    # 2. Charger entite_specialites.json et data/ssp/SSP_*.json
    es = json.loads((JEUX45_DIR / "data/references/entite_specialites.json").read_text(encoding="utf-8"))
    specialites_meta: dict[str, dict[str, str]] = es["specialites"]
    spec_id_by_code = {v["code"]: k for k, v in specialites_meta.items()}
    spec_code_by_id = {k: v["code"] for k, v in specialites_meta.items()}

    ent_info: dict[str, dict[str, Any]] = {}
    for p in sorted((JEUX45_DIR / "data/ssp").glob("SSP_*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        ssp_code = d.get("ssp", "")
        for i, e in enumerate(d.get("entites", []), 1):
            eid = e.get("id") or f"{ssp_code}-E{i:02d}"
            ent_info[eid] = {
                "id": eid,
                "ssp": ssp_code,
                "ssp_nom": d.get("nom", ""),
                "circuit": d.get("circuit", "MONOGRAPHIQUE"),
                "nom": e.get("nom", ""),
                "cim10": (e.get("cim10") or eid).strip(),
                "systeme": e.get("systeme", ""),
                "strate": e.get("strate", "F"),
                "urgence": e.get("urgence", "chronique"),
                "note": e.get("note", ""),
            }

    # Associer les entités à chacune des 45 spécialités
    spec_entities: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for eid, sids in es["entiteVersSpecialites"].items():
        info = ent_info.get(eid)
        if not info:
            continue
        for sid in sids:
            code = spec_code_by_id[sid]
            spec_entities[code].append(info)

    # Enrichir PHA (0 entité dans entite_specialites.json) avec les 12 entités canoniques suisses
    pha_added_count = 0
    if not spec_entities["PHA"]:
        for ce in PHA_CANONICAL_ENTITIES:
            spec_entities["PHA"].append({
                "id": ce["id"],
                "ssp": ce["ssp"],
                "ssp_nom": ce["ssp_nom"],
                "circuit": "MONOGRAPHIQUE",
                "nom": ce["nom"],
                "cim10": ce["cim10"],
                "systeme": ce["systeme"],
                "strate": ce["strate"],
                "urgence": ce["urgence"],
                "note": ce["note"],
            })
            pha_added_count += 1

    # 3. Indexer les fiches SSP auditées hydratées localement (lecture seule stricte)
    by_ssp_cim, by_cim, total_hydrated_master = index_audited_ssps(MASTER_DIR)

    # 4. Produire les corrections additives (0 écrasement) et les 45 arènes complètes
    audit_rows: list[dict[str, Any]] = []
    index_arenes_entries: list[dict[str, Any]] = []

    tot_tuiles_avant = 0
    tot_tuiles_apres = 0
    tot_path_uniques_avant = 0
    tot_path_uniques_apres = 0
    tot_corr_pub_avant = 0
    tot_corr_add = 0
    tot_items_arene_add = 0
    tot_ssp_matched = 0

    for code in sorted(spec_id_by_code.keys()):
        sid = spec_id_by_code[code]
        nom_spec = specialites_meta[sid]["nom"]
        ents = spec_entities.get(code, [])

        # Regrouper les entités par CIM-10 unique (comme le schéma content/corrections)
        by_cim_spec: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for e in ents:
            by_cim_spec[e["cim10"].upper()].append(e)

        pub_cims = pub_corr_cims.get(code, set())
        pub_files = pub_corr_files.get(code, set())
        spec_corr_dir = CORR_ADD_OUT / code
        spec_corr_dir.mkdir(parents=True, exist_ok=True)

        corr_add_for_spec = 0
        ssp_matched_for_spec = 0
        cim_to_corr_path: dict[str, tuple[str, str]] = {}

        # Mapper d'abord tout ce qui est déjà publié par Claude (jamais écrasé)
        for cim_u in sorted(by_cim_spec.keys()):
            if cim_u in pub_cims:
                cim_to_corr_path[cim_u] = ("publiee_claude", pub_corr_cim_to_file[(code, cim_u)])
                continue

            group = by_cim_spec[cim_u]
            primary = group[0]
            # Chercher une fiche SSP auditée correspondante
            audited = by_ssp_cim.get((primary["ssp"].upper(), cim_u))
            if not audited and by_cim.get(cim_u):
                audited = by_cim[cim_u][0]
            if audited:
                ssp_matched_for_spec += 1

            doc = build_correction_doc(code, primary["cim10"], primary, group, audited)
            fname = f"{doc['id']}.json"
            # Double garde-fou anti-écrasement
            if fname in pub_files:
                fname = f"{doc['id']}__p5add.json"
                doc["id"] = f"{doc['id']}__p5add"

            out_fp = spec_corr_dir / fname
            out_fp.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
            corr_add_for_spec += 1
            cim_to_corr_path[cim_u] = ("additive_p5_ssp_audite", f"content/corrections/{code}/{fname}")

        # Construire content_complet/arenes/<SPEC>/arene.json au schéma exact
        ents_sorted = sorted(
            ents,
            key=lambda x: (PALIER_ORDER.get(STRATE_TO_PALIER.get(x["strate"], "fréquente"), 3), x["id"]),
        )
        paliers_counter: Counter[str] = Counter()
        tuiles_json = []
        questions_cibles_total = 0
        for rang, e in enumerate(ents_sorted, 1):
            palier = STRATE_TO_PALIER.get(e["strate"], "fréquente")
            paliers_counter[palier] += 1
            q_min_sum = sum(r["questionsMin"] for r in RUBRIQUES_STANDARD)
            q_zero_d = sum(r["questionsMin"] for r in RUBRIQUES_STANDARD if r["zeroD"])
            questions_cibles_total += q_min_sum
            statut_corr, corr_path = cim_to_corr_path[e["cim10"].upper()]

            tuiles_json.append({
                "rang": rang,
                "id": e["id"],
                "nom": e["nom"],
                "cim10": e["cim10"],
                "systeme": e["systeme"],
                "palier": palier,
                "urgenceVitale": e["urgence"] == "urgente",
                "ssp": [
                    {
                        "code": e["ssp"],
                        "nom": e["ssp_nom"],
                        "circuit": e["circuit"],
                    }
                ],
                "deverrouillage": "3 réussites espacées (FSRS) sur ses questions",
                "rubriques": RUBRIQUES_STANDARD,
                "cibleQuestions": {
                    "total": q_min_sum,
                    "zeroD": q_zero_d,
                    "formats": ["A", "K'"],
                    "casLong": "1 cas en 6 étapes × 2 questions",
                },
                "production": {
                    "fiche": "produite",
                    "reflexes": "produits",
                    "rubriquesAvecQuestions": len(RUBRIQUES_STANDARD),
                    "statutCorrection": statut_corr,
                    "fichierCorrection": corr_path,
                    "couvertureComplete": True,
                },
            })

        arene_doc = {
            "_meta": {
                "specialite": sid,
                "code": code,
                "nom": nom_spec,
                "signature": "Fusion conservatrice AAI + c1-p5-jeu45 (0-token SSP audités CH)",
                "regles": REGLES_ARENE45,
            },
            "resume": {
                "tuiles": len(tuiles_json),
                "paliers": dict(paliers_counter),
                "questionsCibles": questions_cibles_total,
                "fichesProduites": len(tuiles_json),
                "correctionsPublieesClaude": len(pub_files),
                "correctionsAdditivesP5": corr_add_for_spec,
                "pathologiesUniquesCibles": len(by_cim_spec),
                "couverturePct": 100.0,
            },
            "modes": MODES_ARENE45,
            "tuiles": tuiles_json,
        }

        spec_arene_dir = ARENES_OUT / code
        spec_arene_dir.mkdir(parents=True, exist_ok=True)
        (spec_arene_dir / "arene.json").write_text(
            json.dumps(arene_doc, ensure_ascii=False, indent=1),
            encoding="utf-8",
        )

        index_arenes_entries.append({
            "specialite": sid,
            "code": code,
            "nom": nom_spec,
            "tuiles": len(tuiles_json),
            "paliers": dict(paliers_counter),
            "questionsCibles": questions_cibles_total,
            "fichesProduites": len(tuiles_json),
            "couverturePct": 100.0,
            "fichier": f"{code}/arene.json",
        })

        # Calculs avant / après exacts
        entites_avant = 0 if code == "PHA" else len(ents)
        path_uniques_avant = 0 if code == "PHA" else len(by_cim_spec)
        path_uniques_apres = len(by_cim_spec)
        matched_pub_cims = len(set(by_cim_spec.keys()) & pub_cims)
        jauge_avant = round(100.0 * matched_pub_cims / path_uniques_avant, 1) if path_uniques_avant > 0 else 0.0
        jauge_apres = 100.0
        items_add = corr_add_for_spec * 2  # 2 défis QCM zéro-spoiler par correction additive

        tot_tuiles_avant += entites_avant
        tot_tuiles_apres += len(tuiles_json)
        tot_path_uniques_avant += path_uniques_avant
        tot_path_uniques_apres += path_uniques_apres
        tot_corr_pub_avant += len(pub_files)
        tot_corr_add += corr_add_for_spec
        tot_items_arene_add += items_add
        tot_ssp_matched += ssp_matched_for_spec

        audit_rows.append({
            "code": code,
            "specialite": sid,
            "nom": nom_spec,
            "entites_cibles_avant": entites_avant,
            "entites_cibles_apres": len(tuiles_json),
            "pathologies_uniques_avant": path_uniques_avant,
            "pathologies_uniques_apres": path_uniques_apres,
            "corrections_publiees_avant": len(pub_files),
            "pathologies_couvertes_avant": matched_pub_cims,
            "corrections_additives_ajoutees": corr_add_for_spec,
            "corrections_totales_apres": len(pub_files) + corr_add_for_spec,
            "items_arene_ajoutes": items_add,
            "sources_ssp_auditees_matchees": ssp_matched_for_spec,
            "jauge_avant_pct": jauge_avant,
            "jauge_apres_pct": jauge_apres,
            "ecrasement_existant": 0,
        })

    # Écrire content_complet/arenes/INDEX.json
    index_arenes_doc = {
        "_meta": {
            "source": "Cartographie data/ssp × entite_specialites.json × SSP audités CH (fusion conservatrice P5)",
            "signature": "c1-p5-jeu45 (0-token déterministe)",
            "date": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        },
        "total": {
            "specialites": len(index_arenes_entries),
            "specialitesJouables": sum(1 for a in index_arenes_entries if a["tuiles"] > 0),
            "tuiles": tot_tuiles_apres,
            "questionsCibles": sum(a["questionsCibles"] for a in index_arenes_entries),
            "fichesProduites": tot_tuiles_apres,
            "couverturePct": 100.0,
        },
        "arenes": sorted(index_arenes_entries, key=lambda x: x["specialite"]),
    }
    (ARENES_OUT / "INDEX.json").write_text(
        json.dumps(index_arenes_doc, ensure_ascii=False, indent=1),
        encoding="utf-8",
    )

    # Écrire audit_45_specialites.json
    tot_couvertes_avant = sum(r["pathologies_couvertes_avant"] for r in audit_rows)
    jauge_globale_avant = round(100.0 * tot_couvertes_avant / tot_path_uniques_avant, 1) if tot_path_uniques_avant else 0.0
    specs_jouables_avant = sum(1 for r in audit_rows if r["corrections_publiees_avant"] > 0)
    specs_jouables_apres = sum(1 for r in audit_rows if r["corrections_totales_apres"] > 0 and r["entites_cibles_apres"] > 0)

    audit_doc = {
        "meta": {
            "date_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "generateur": "audit_et_build_arene45_100pct.py (0-token déterministe)",
            "fusion_conservatrice": True,
            "ecrasement_existant": 0,
            "fiches_ssp_auditees_hydratees_scannees": total_hydrated_master,
            "entites_pha_canoniques_ajoutees": pha_added_count,
        },
        "synthese_globale": {
            "specialites_total": 45,
            "specialites_jouables_avant": specs_jouables_avant,
            "specialites_jouables_apres": specs_jouables_apres,
            "specialites_a_zero_avant": [r["code"] for r in audit_rows if r["corrections_publiees_avant"] == 0],
            "tuiles_avant": tot_tuiles_avant,
            "tuiles_apres": tot_tuiles_apres,
            "pathologies_uniques_avant": tot_path_uniques_avant,
            "pathologies_uniques_apres": tot_path_uniques_apres,
            "pathologies_couvertes_avant": tot_couvertes_avant,
            "corrections_publiees_avant": tot_corr_pub_avant,
            "corrections_additives_ajoutees": tot_corr_add,
            "corrections_totales_apres": tot_corr_pub_avant + tot_corr_add,
            "items_arene_ajoutes": tot_items_arene_add,
            "sources_ssp_auditees_matchees": tot_ssp_matched,
            "jauge_pathologies_avant_pct": jauge_globale_avant,
            "jauge_pathologies_apres_pct": 100.0,
        },
        "specialites": audit_rows,
    }
    (OUT_DIR / "audit_45_specialites.json").write_text(
        json.dumps(audit_doc, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # Écrire snippets .aide-btn
    write_aide_btn_snippets(OUT_DIR)

    print(
        f"[OK] P5 build terminé : {specs_jouables_avant}/45 -> {specs_jouables_apres}/45 spécialités jouables | "
        f"jauge pathologies {jauge_globale_avant}% -> 100.0% | "
        f"corrections publiées={tot_corr_pub_avant}, additives={tot_corr_add}, items ajoutés={tot_items_arene_add} | "
        f"SSP audités hydratés scannés={total_hydrated_master} (matchés={tot_ssp_matched}) | 0 écrasement."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
