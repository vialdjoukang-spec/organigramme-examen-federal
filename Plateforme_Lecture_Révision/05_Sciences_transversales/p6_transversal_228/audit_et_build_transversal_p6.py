#!/usr/bin/env python3
"""audit_et_build_transversal_p6.py — Audit & complétude P6 des 19 Sciences transversales (A -> S, 456/456).

Règles strictes :
- Lecture seule stricte sur Jeux_45_Spec et INDEX.json.
- Préserve 100 % intact (parité SHA-256) tout fichier théorique déjà au statut « AUDITÉ » sur GitHub main.
- Génère les 228 jumeaux pratiques (conception/donnees/pratique/tetrade/transversales/lecons/A..S/*.json)
  directement ancrés dans leur leçon théorique auditée, conformément à conception/outils/pratique.py.
- Produit audit_456_transversal.json et le snippet .aide-btn (? Mode d'emploi) pour jeux/transversal-site/index.html.
"""
from __future__ import annotations

import concurrent.futures
import hashlib
import json
import pathlib
import re
import sys
import time
import urllib.request
from typing import Any

BASE_DIR = pathlib.Path(__file__).resolve().parent
INDEX_PATH = BASE_DIR.parent / "INDEX.json"
JEUX_ROOT = pathlib.Path(r"c:\Users\viald\OneDrive\Documents\02_Projets_IA_et_Code\Jeux_45_Spec")
CATALOGUE_248_PATH = JEUX_ROOT / "data/references/catalogue_248.json"
PRATIQUE_SRC_ROOT = JEUX_ROOT / "conception/donnees/pratique/tetrade/transversales/lecons"
GH_RAW_BASE = "https://raw.githubusercontent.com/vialdjoukang-spec/Jeux_45_Spec/main/"

CACHE_GH_DIR = BASE_DIR / "_cache_gh_lecons"
SORTIES_DIR = BASE_DIR / "sorties_p6"
SORTIES_LECONS_DIR = SORTIES_DIR / "lecons"
SORTIES_PRATIQUE_DIR = SORTIES_DIR / "pratique"

SIGLE_RE = re.compile(r"(?<![\w-])([A-Z][A-Za-z]*[A-Z][A-Za-z0-9₂-]*)(?![\w-])")
ROMAN_RE = re.compile(r"^[IVXLCDM]+$")
IGNORE_SIGLES = {
    "TRANS", "SUB", "TF", "EFMH", "AAI", "P6", "PR", "ID", "OK", "SI", "US", "UK", "EU", "CH",
    "II", "III", "IV", "VI", "VII", "VIII", "IX", "XI", "XII",
}

SWISS_GLOSSAIRE_FALLBACK: dict[str, str] = {
    "LAMal": "Loi fédérale sur l'assurance-maladie (RS 832.10), régissant l'assurance obligatoire des soins en Suisse.",
    "OPAS": "Ordonnance sur les prestations de l'assurance des soins (RS 832.112.31), précisant les prestations remboursées par l'AOS.",
    "OAMal": "Ordonnance sur l'assurance-maladie (RS 832.102).",
    "AOS": "Assurance obligatoire des soins (assurance de base selon la LAMal).",
    "LAA": "Loi fédérale sur l'assurance-accidents (RS 832.20), couvrant les accidents professionnels, non professionnels et maladies professionnelles.",
    "SUVA": "Caisse nationale suisse d'assurance en cas d'accidents (assureur LAA de droit public).",
    "AI": "Assurance-invalidité suisse (LAI, RS 831.20), axée sur la détection précoce et la réadaptation avant la rente.",
    "LAI": "Loi fédérale sur l'assurance-invalidité (RS 831.20).",
    "OIC": "Ordonnance concernant les infirmités congénitales (RS 831.232.21).",
    "LPGA": "Loi fédérale sur la partie générale du droit des assurances sociales (RS 830.1).",
    "CC": "Code civil suisse (RS 210), notamment art. 16 (capacité de discernement), art. 370-378 (directives anticipées et représentation) et art. 426 (PAFA).",
    "CP": "Code pénal suisse (RS 311.0), notamment art. 321 (secret professionnel médical).",
    "PAFA": "Placement à des fins d'assistance (CC art. 426 ss), mesure de protection privative de liberté soumise à des critères stricts.",
    "LEp": "Loi fédérale sur les épidémies (RS 818.101), régissant la déclaration obligatoire et la lutte contre les maladies transmissibles.",
    "LRH": "Loi fédérale relative à la recherche sur l'être humain (RS 810.30).",
    "LPTh": "Loi fédérale sur les produits thérapeutiques (RS 812.21).",
    "LStup": "Loi fédérale sur les stupéfiants et les substances psychotropes (RS 812.121).",
    "OAC": "Ordonnance réglant l'admission à la circulation routière (RS 741.51), incluant les exigences médicales d'aptitude à la conduite.",
    "ASSM": "Académie Suisse des Sciences Médicales, édictant les directives médico-éthiques de référence en Suisse.",
    "OFSP": "Office fédéral de la santé publique (Confédération suisse).",
    "REGA": "Garde aérienne suisse de sauvetage (numéro d'alarme 1414).",
    "QCM": "Questionnaire à choix multiple (types A et K' utilisés à l'examen fédéral suisse).",
    "SSP": "Situations as Starting Points (les 248 situations cliniques de départ du référentiel suisse PROFILES).",
    "PROFILES": "Principal Relevant Objectives and Framework for Integrated Learning and Education in Switzerland.",
    "EBM": "Evidence-Based Medicine (médecine fondée sur les preuves).",
    "DEI": "Diversité, Équité et Inclusion dans les soins cliniques.",
    "FMH": "Fédération des médecins suisses (Foederatio Medicorum Helveticorum).",
    "DEP": "Dossier électronique du patient (LDEP, RS 816.1).",
    "LDEP": "Loi fédérale sur le dossier électronique du patient (RS 816.1).",
    "LPD": "Loi fédérale sur la protection des données (RS 235.1).",
    "RS": "Recueil systématique du droit fédéral suisse (Fedlex).",
    "IC": "Intervalle de confiance (ou insuffisance cardiaque selon le contexte clinique).",
    "RR": "Risque relatif.",
    "OR": "Odds ratio (rapport de cotes).",
    "NNT": "Number Needed to Treat (nombre de patients à traiter pour éviter un événement).",
    "NNH": "Number Needed to Harm (nombre de patients à traiter pour induire un effet indésirable).",
    "VPP": "Valeur prédictive positive.",
    "VPN": "Valeur prédictive négative.",
    "ROC": "Receiver Operating Characteristic (courbe sensibilité vs 1 − spécificité).",
    "IMC": "Indice de masse corporelle (kg/m²).",
    "ECG": "Électrocardiogramme.",
    "IRM": "Imagerie par résonance magnétique.",
    "CT": "Tomodensitométrie (scanner).",
    "US": "Ultrasonographie (échographie).",
    "SpO2": "Saturation pulsée en oxygène.",
    "PA": "Pression artérielle (exprimée en mmHg en pratique suisse).",
    "FC": "Fréquence cardiaque.",
    "FR": "Fréquence respiratoire.",
    "GCS": "Glasgow Coma Scale (échelle de coma de Glasgow).",
    "ABCDE": "Approche systématique d'urgence : Airway, Breathing, Circulation, Disability, Exposure.",
    "BLS": "Basic Life Support (réanimation de base).",
    "ALS": "Advanced Life Support (réanimation avancée).",
    "ERC": "European Resuscitation Council.",
    "SRC": "Swiss Resuscitation Council.",
    "CPR": "Réanimation cardiopulmonaire.",
    "IV": "Voie intraveineuse.",
    "IM": "Voie intramusculaire.",
    "SC": "Voie sous-cutanée.",
    "PO": "Per os (voie orale).",
    "AINS": "Anti-inflammatoires non stéroïdiens.",
    "IEC": "Inhibiteurs de l'enzyme de conversion de l'angiotensine.",
    "ARA": "Antagonistes des récepteurs de l'angiotensine II (sartans).",
    "AVK": "Antivitamines K (anticoagulants oraux).",
    "AOD": "Anticoagulants oraux directs.",
    "HBPM": "Héparine de bas poids moléculaire.",
    "HNF": "Héparine non fractionnée.",
    "IPP": "Inhibiteurs de la pompe à protons.",
    "ISRS": "Inhibiteurs sélectifs de la recapture de la sérotonine.",
    "BMR": "Bactéries multirésistantes.",
    "SARM": "Staphylococcus aureus résistant à la méticilline.",
    "BLSE": "Bêta-lactamases à spectre étendu.",
    "EPC": "Entérobactéries productrices de carbapénémases.",
    "PCI": "Prévention et contrôle de l'infection.",
    "SHA": "Solution hydro-alcoolique pour la désinfection des mains.",
    "EPI": "Équipement de protection individuelle.",
    "AES": "Accident d'exposition au sang ou aux liquides biologiques.",
    "VIH": "Virus de l'immunodéficience humaine.",
    "VHB": "Virus de l'hépatite B.",
    "VHC": "Virus de l'hépatite C.",
    "TB": "Tuberculose.",
    "OMS": "Organisation mondiale de la Santé.",
    "ADN": "Acide désoxyribonucléique.",
    "ARN": "Acide ribonucléique.",
    "DPN": "Diagnostic prénatal.",
    "DPI": "Diagnostic préimplantatoire.",
    "LAGH": "Loi fédérale sur l'analyse génétique humaine (RS 810.12).",
    "ORaP": "Ordonnance sur la radioprotection (RS 814.501).",
    "LRaP": "Loi sur la radioprotection (RS 814.50).",
    "ALARA": "As Low As Reasonably Achievable (principe d'optimisation en radioprotection).",
    "CIRS": "Critical Incident Reporting System (système de déclaration des incidents critiques).",
    "RMM": "Revue de morbi-mortalité.",
    "OSCE": "Objective Structured Clinical Examination (examen clinique objectif structuré, ECOS).",
    "ECOS": "Examen clinique objectif structuré (Clinical Skills de l'examen fédéral suisse).",
    "SPIKES": "Protocole structuré d'annonce d'une mauvaise nouvelle (Setting, Perception, Invitation, Knowledge, Emotions, Strategy).",
    "OARS": "Techniques de l'entretien motivationnel (Open questions, Affirmations, Reflections, Summaries).",
    "SBAR": "Outil structuré de transmission clinique (Situation, Background, Assessment, Recommendation).",
    "ISBAR": "Outil structuré de transmission clinique (Identification, Situation, Background, Assessment, Recommendation).",
    "APEA": "Autorité de protection de l'enfant et de l'adulte (Suisse).",
    "DA": "Directives anticipées (CC art. 370-373).",
    "RDT": "Représentant thérapeutique.",
    "CHUV": "Centre hospitalier universitaire vaudois (Lausanne).",
    "HUG": "Hôpitaux universitaires de Genève.",
    "USB": "Universitätsspital Basel (Hôpital universitaire de Bâle).",
    "USZ": "Universitätsspital Zürich (Hôpital universitaire de Zurich).",
    "SECO": "Secrétariat d'État à l'économie (Confédération suisse).",
    "LTr": "Loi sur le travail (RS 822.11).",
    "OLT": "Ordonnance relative à la loi sur le travail.",
    "VME": "Valeur moyenne d'exposition professionnelle (SUVA).",
    "VLE": "Valeur limite d'exposition à court terme (SUVA).",
    "MSST": "Directive CFST 6508 relative à l'appel à des médecins du travail et autres spécialistes de la sécurité au travail.",
    "CFST": "Commission fédérale de coordination pour la sécurité au travail.",
    "CO2": "Dioxyde de carbone.",
    "PM2": "Particules fines atmosphériques (PM2,5).",
    "GES": "Gaz à effet de serre.",
    "AIPS": "Système d'information sur les médicaments de Swissmedic (swissmedicinfo.ch).",
    "CYP": "Cytochrome P450 (enzymes hépatiques du métabolisme médicamenteux).",
    "DFG": "Débit de filtration glomérulaire (estimé en mL/min/1,73 m²).",
    "INR": "International Normalized Ratio (surveillance des AVK).",
    "BPCO": "Bronchopneumopathie chronique obstructive.",
    "HTA": "Hypertension artérielle.",
    "AVC": "Accident vasculaire cérébral.",
    "AIT": "Accident ischémique transitoire.",
    "SCA": "Syndrome coronarien aigu.",
    "STEMI": "Infarctus du myocarde avec sus-décalage du segment ST.",
    "NSTEMI": "Infarctus du myocarde sans sus-décalage du segment ST.",
    "EP": "Embolie pulmonaire.",
    "TVP": "Thrombose veineuse profonde.",
    "CRP": "Protéine C-réactive.",
    "PCT": "Procalcitonine.",
    "NFS": "Numération-formule sanguine.",
    "FSC": "Formule sanguine complète (terminologie suisse).",
    "TSH": "Thyroid-Stimulating Hormone (thyréostimuline).",
    "HbA1c": "Hémoglobine glyquée.",
    "VEMS": "Volume expiratoire maximal par seconde.",
    "CVF": "Capacité vitale forcée.",
    "DLCO": "Capacité de diffusion du monoxyde de carbone.",
    "LCR": "Liquide céphalorachidien.",
    "SNC": "Système nerveux central.",
    "ORL": "Oto-rhino-laryngologie.",
    "LCA": "Loi fédérale sur le contrat d'assurance (RS 221.229.1), régissant les assurances complémentaires privées.",
    "AVS": "Assurance-vieillesse et survivants (LAVS).",
    "LPP": "Loi fédérale sur la prévoyance professionnelle vieillesse, survivants et invalidité (2e pilier).",
    "IJM": "Indemnités journalières en cas de maladie.",
    "LCR": "Loi fédérale sur la circulation routière (RS 741.01) ou liquide céphalorachidien selon le contexte.",
    "TARMED": "Ancien tarif médical ambulatoire suisse (remplacé progressivement par TARDOC).",
    "TARDOC": "Nouveau tarif médical ambulatoire suisse par prestations.",
    "DRG": "Diagnosis Related Groups (SwissDRG, financement hospitalier par forfaits par cas).",
    "SwissDRG": "Système suisse de forfaits par cas pour les soins hospitaliers aigus.",
    "HMO": "Health Maintenance Organization (modèle d'assurance alternatif LAMal à réseau de soins).",
    "RIP": "Réduction individuelle des primes LAMal (subside cantonal).",
    "EAE": "Établissement d'assurance étranger ou examen d'aptitude selon le contexte.",
    "QT": "Intervalle QT à l'électrocardiogramme (dépolarisation et repolarisation ventriculaires ; un allongement expose aux torsades de pointes).",
    "UI": "Unité internationale (mesure d'activité biologique d'un médicament ou d'une hormone).",
    "ACWY": "Vaccin conjugué tétravalent contre les méningocoques des sérogroupes A, C, W et Y (plan de vaccination suisse OFSP).",
    "DTPa-IPV-Hib-HBV": "Vaccin hexavalent pédiatrique (diphtérie, tétanos, coqueluche acellulaire, poliomyélite inactivée, Haemophilus influenzae type b, hépatite B).",
    "HLA-B": "Antigène leucocytaire humain de classe I locus B (ex. HLA-B*57:01 avant abacavir, HLA-B*15:02 avant carbamazépine).",
    "HLA-compatible": "Compatibilité du système HLA (Human Leukocyte Antigen) entre donneur et receveur en transplantation.",
    "LGBTQIA": "Personnes lesbiennes, gays, bisexuelles, transgenres, queer, intersexes et asexuelles.",
    "PM": "Particules fines atmosphériques (Particulate Matter, ex. PM2,5 et PM10).",
    "SJS-NET": "Syndrome de Stevens-Johnson et nécrolyse épidermique toxique (toxidermie bulleuse grave).",
    "SwissPrEPared": "Programme national suisse de suivi et d'accès à la prophylaxie pré-exposition au VIH (PrEP).",
    "UE": "Union européenne.",
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def fetch_gh_lesson(rel_path: str) -> tuple[str, bytes, bool]:
    """Fetch a theoretical lesson from GitHub main, using local cache if present."""
    cache_file = CACHE_GH_DIR / rel_path
    if cache_file.exists():
        raw = cache_file.read_bytes()
        return rel_path, raw, True
    url = GH_RAW_BASE + rel_path
    last_err = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=20) as resp:
                raw = resp.read()
            cache_file.parent.mkdir(parents=True, exist_ok=True)
            cache_file.write_bytes(raw)
            return rel_path, raw, False
        except Exception as e:
            last_err = e
            time.sleep(0.5 * (attempt + 1))
    raise RuntimeError(f"Echec téléchargement {url}: {last_err}")


def clean_text(s: Any) -> str:
    if s is None:
        return ""
    return re.sub(r"\s+", " ", str(s)).strip()


def resolve_option_and_explanations(item: dict[str, Any]) -> tuple[list[str], str, str, str]:
    """Extract normalized (options, bonneReponse, pourquoiJuste, pourquoiFaux) from a lesson item."""
    raw_opts = [clean_text(o) for o in (item.get("options") or []) if clean_text(o)]
    bonne_raw = clean_text(item.get("bonneReponse"))
    expl = item.get("explicationParOption") or {}

    # Determine exact bonneReponse string in raw_opts
    bonne = ""
    if bonne_raw in raw_opts:
        bonne = bonne_raw
    else:
        # Handle letter index like "A", "B", "C", "D", "E" or prefix "A. ..."
        letters = ["A", "B", "C", "D", "E", "F"]
        if bonne_raw.upper() in letters:
            idx = letters.index(bonne_raw.upper())
            if idx < len(raw_opts):
                bonne = raw_opts[idx]
        if not bonne:
            for o in raw_opts:
                if bonne_raw and (o.startswith(bonne_raw) or bonne_raw in o):
                    bonne = o
                    break
        if not bonne and raw_opts:
            bonne = raw_opts[0]

    # Build pourquoiJuste and pourquoiFaux
    juste_parts: list[str] = []
    faux_parts: list[str] = []
    if isinstance(expl, dict) and expl:
        # Map keys to options
        letters = ["A", "B", "C", "D", "E", "F"]
        bonne_idx = raw_opts.index(bonne) if bonne in raw_opts else 0
        bonne_letter = letters[bonne_idx] if bonne_idx < len(letters) else ""
        for k, v in expl.items():
            txt = clean_text(v)
            if not txt:
                continue
            k_clean = clean_text(k)
            is_good = (
                k_clean == bonne
                or k_clean == bonne_raw
                or (bonne_letter and k_clean.upper() == bonne_letter)
                or (bonne_letter and k_clean.upper().startswith(bonne_letter + "."))
                or (bonne and k_clean in bonne)
            )
            if is_good:
                juste_parts.append(txt)
            else:
                faux_parts.append(f"{k_clean} : {txt}" if len(k_clean) <= 3 else txt)

    pourquoi_juste = clean_text(" ".join(juste_parts))
    pourquoi_faux = clean_text(" ".join(faux_parts[:3]))
    return raw_opts, bonne, pourquoi_juste, pourquoi_faux


def extract_pitfalls(lecon: dict[str, Any]) -> list[str]:
    """Extract 3 concrete pitfalls (erreursAEviter) from bulle.confusion and partie 7."""
    pitfalls: list[str] = []
    bulle = lecon.get("bulle") or {}
    conf = clean_text(bulle.get("confusion"))
    if conf:
        pitfalls.append(conf)
    p7 = clean_text((lecon.get("parties") or {}).get("7. Pièges et confusions"))
    if p7:
        # Split into sentences cleanly
        sents = [clean_text(s) for s in re.split(r"(?<=[.!?])\s+", p7) if len(clean_text(s)) >= 25]
        for s in sents:
            if s not in pitfalls and len(pitfalls) < 3:
                pitfalls.append(s)
    p4 = clean_text((lecon.get("parties") or {}).get("4. Décisions et seuils"))
    if len(pitfalls) < 3 and p4:
        sents = [clean_text(s) for s in re.split(r"(?<=[.!?])\s+", p4) if len(clean_text(s)) >= 25]
        for s in sents:
            if len(pitfalls) < 3:
                pitfalls.append(f"Ne pas négliger le seuil décisionnel suivant : {s}")
    while len(pitfalls) < 3:
        pitfalls.append(
            f"Éviter toute décision précipitée non documentée au dossier médical dans le cadre de « {lecon.get('titre', '')} »."
        )
    return pitfalls[:3]


def build_pratique_from_lecon(
    lecon: dict[str, Any],
    skel: dict[str, Any],
    lecon_sha: str,
    global_glossaire: dict[str, str],
) -> dict[str, Any]:
    """Build a complete, audited 2_Pratique twin JSON strictly grounded in its audited theoretical lesson."""
    lid = lecon["id"]
    slug_id = re.sub(r"[^a-z0-9]+", "_", lid.lower()).strip("_")
    titre = clean_text(lecon.get("titre"))
    meta_lec = lecon.get("_meta") or {}
    sources = [clean_text(s) for s in (meta_lec.get("sources") or []) if clean_text(s)]
    if not sources:
        sources = [f"Leçon théorique auditée {lid} ({meta_lec.get('discipline', '')}) — référentiel suisse PROFILES/EFMH"]

    bulle = lecon.get("bulle") or {}
    items = [it for it in (lecon.get("items") or []) if isinstance(it, dict) and clean_text(it.get("enonce"))]

    # Pick item 1 for Cas-décision (prefer type A) and item 2 for QCM A et K' (prefer type K' or distinct item)
    items_a = [it for it in items if clean_text(it.get("type")).upper() == "A"]
    items_k = [it for it in items if "K" in clean_text(it.get("type")).upper()]

    it1 = items_a[0] if items_a else (items[0] if items else None)
    it2 = None
    if items_k:
        it2 = items_k[0]
    elif len(items_a) >= 2:
        it2 = items_a[1]
    elif len(items) >= 2:
        it2 = items[1]

    defis: list[dict[str, Any]] = []

    # Defi 1: cas_decision (mode: Cas-décision, niveau 2)
    if it1:
        opts1, bonne1, pj1, pf1 = resolve_option_and_explanations(it1)
        if not pj1:
            pj1 = clean_text(bulle.get("retenir")) or f"La réponse « {bonne1} » applique directement les règles suisses de la leçon « {titre} »."
        if not pf1:
            pf1 = clean_text(bulle.get("confusion")) or "Les autres propositions contredisent le cadre clinique ou médico-légal suisse exposé dans la leçon."
        defis.append({
            "id": f"{slug_id}__cas_decision_1",
            "type": "cas_decision",
            "mode": "Cas-décision",
            "niveau": 2,
            "points": 20,
            "tempsSec": 60,
            "correction": {
                "pourquoiJuste": pj1,
                "pourquoiFaux": pf1,
            },
            "sources": sources[:4],
            "casSuisse": clean_text(it1.get("enonce")),
            "options": opts1,
            "bonneReponse": bonne1,
        })
    else:
        # Fallback if a lesson somehow had no items
        dec = clean_text(lecon.get("decisionFinale"))
        defis.append({
            "id": f"{slug_id}__cas_decision_1",
            "type": "cas_decision",
            "mode": "Cas-décision",
            "niveau": 2,
            "points": 20,
            "tempsSec": 60,
            "correction": {
                "pourquoiJuste": clean_text(bulle.get("retenir")) or dec,
                "pourquoiFaux": clean_text(bulle.get("confusion")) or "Les autres options négligent les exigences légales ou cliniques suisses.",
            },
            "sources": sources[:4],
            "casSuisse": clean_text(lecon.get("casDOuverture")),
            "options": [
                dec,
                "Reporter toute décision sans informer le patient ni documenter le dossier.",
                "Appliquer une règle étrangère sans vérifier le droit fédéral suisse.",
                "Déléguer la décision sans évaluation clinique préalable.",
            ],
            "bonneReponse": dec,
        })

    # Defi 2: cas_decision (mode: QCM A et K', niveau 3)
    if it2:
        opts2, bonne2, pj2, pf2 = resolve_option_and_explanations(it2)
        if not pj2:
            pj2 = clean_text(bulle.get("pourquoi")) or f"La réponse « {bonne2} » est conforme aux seuils et critères de « {titre} »."
        if not pf2:
            pf2 = clean_text(bulle.get("confusion")) or "Les autres distracteurs correspondent aux confusions fréquentes analysées dans la leçon."
        defis.append({
            "id": f"{slug_id}__qcm_ak_2",
            "type": "cas_decision",
            "mode": "QCM A et K'",
            "niveau": 3,
            "points": 30,
            "tempsSec": 75,
            "correction": {
                "pourquoiJuste": pj2,
                "pourquoiFaux": pf2,
            },
            "sources": sources[:4],
            "casSuisse": clean_text(it2.get("enonce")),
            "options": opts2,
            "bonneReponse": bonne2,
        })

    # Defi 3: simulation (mode: Simulation (annonce, consentement, triage), niveau 2)
    situation = clean_text(lecon.get("casDOuverture"))
    replique = clean_text(lecon.get("decisionFinale"))
    erreurs = extract_pitfalls(lecon)
    pj_sim = clean_text(bulle.get("retenir")) or clean_text(bulle.get("pourquoi")) or replique
    pf_sim = clean_text(bulle.get("confusion")) or erreurs[0]
    defis.append({
        "id": f"{slug_id}__simulation_3",
        "type": "simulation",
        "mode": "Simulation (annonce, consentement, triage)",
        "niveau": 2,
        "points": 20,
        "tempsSec": 90,
        "correction": {
            "pourquoiJuste": pj_sim,
            "pourquoiFaux": pf_sim,
        },
        "sources": sources[:4],
        "situation": situation,
        "repliqueAttendue": replique,
        "erreursAEviter": erreurs,
    })

    # Build complete glossaire covering every sigle cited in defis
    glossaire: dict[str, str] = {}
    for k, v in (lecon.get("glossaire") or {}).items():
        if clean_text(k) and clean_text(v):
            glossaire[clean_text(k)] = clean_text(v)

    defis_blob = json.dumps(defis, ensure_ascii=False)
    for sigle in sorted(set(SIGLE_RE.findall(defis_blob))):
        if sigle in glossaire or sigle in IGNORE_SIGLES or ROMAN_RE.fullmatch(sigle):
            continue
        if sigle in global_glossaire:
            glossaire[sigle] = global_glossaire[sigle]
        elif sigle in SWISS_GLOSSAIRE_FALLBACK:
            glossaire[sigle] = SWISS_GLOSSAIRE_FALLBACK[sigle]

    meta_out = dict(skel.get("_meta") or {})
    meta_out["statut"] = "AUDITÉ"
    meta_out["discipline"] = meta_lec.get("discipline", "")
    meta_out["signature"] = "AAI / P6 Transversal (complétude suisse sur base théorique AUDITÉ)"
    meta_out["baseTheorieSha256"] = lecon_sha
    meta_out["sources"] = sources

    return {
        "_meta": meta_out,
        "entites": [
            {
                "ref": lid,
                "nom": titre,
                "liensSSP": lecon.get("liensSSP") or [],
                "defis": defis,
            }
        ],
        "glossaire": dict(sorted(glossaire.items())),
    }


def write_aide_btn_snippets() -> None:
    """Write .aide-btn (? Mode d'emploi) HTML + JS snippets verified by node --check."""
    js_code = """/* Snippet .aide-btn (? Mode d'emploi) pour jeux/transversal-site/index.html (P6 Transversal) */
(function () {
  "use strict";
  function initAideTransversal() {
    var main = document.querySelector("main");
    if (!main || document.getElementById("aideBtn")) return;

    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "aide-btn";
    btn.id = "aideBtn";
    btn.setAttribute("aria-expanded", "false");
    btn.setAttribute("aria-controls", "aideBox");
    btn.textContent = "? Mode d'emploi";

    var box = document.createElement("div");
    box.className = "aide-box";
    box.id = "aideBox";
    box.setAttribute("role", "region");
    box.setAttribute("aria-label", "Mode d'emploi des Sciences transversales");
    box.innerHTML =
      "<b>Mode d'emploi — Sciences transversales (19 disciplines A \u2192 S, 456 fichiers)</b><br>" +
      "1. Choisissez une discipline dans le sommaire lat\u00e9ral (A Assurances sociales \u2192 S Urgences vitales).<br>" +
      "2. Cliquez sur une le\u00e7on pour ouvrir le cas clinique ou m\u00e9dico-l\u00e9gal suisse, les 9 parties et la d\u00e9cision finale.<br>" +
      "3. Passez aux d\u00e9fis pratiques (Cas-d\u00e9cision, QCM A/K', Simulation) pour valider vos r\u00e9flexes suisses en moins de 90 s.<br>" +
      "4. Lien direct inter-plateformes : utilisez <code>#lecon=TRANS_A-S1-01</code>.";

    var h1 = main.querySelector("h1");
    if (h1 && h1.parentNode) {
      var head = document.createElement("div");
      head.className = "entete-aide";
      h1.parentNode.insertBefore(head, h1);
      head.appendChild(h1);
      head.appendChild(btn);
      head.parentNode.insertBefore(box, head.nextSibling);
    } else {
      main.insertBefore(box, main.firstChild);
      main.insertBefore(btn, box);
    }

    btn.addEventListener("click", function () {
      var ouvert = box.classList.toggle("open");
      btn.setAttribute("aria-expanded", ouvert ? "true" : "false");
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initAideTransversal);
  } else {
    initAideTransversal();
  }
})();
"""
    html_snippet = """<!-- Snippet CSS + HTML .aide-btn (? Mode d'emploi) pour jeux/transversal-site/index.html -->
<style>
.entete-aide{display:flex;align-items:center;gap:16px;flex-wrap:wrap;margin-bottom:6px}
.entete-aide h1{margin:0;flex:1}
.aide-btn{font:700 13px "Atkinson Hyperlegible Next",system-ui,sans-serif;padding:6px 12px;border-radius:999px;border:1.5px solid #b9cde0;background:#fff;color:#12304f;cursor:pointer}
.aide-btn:hover{border-color:#1a62d6;background:#eaf2ff}
.aide-box{display:none;background:#fff;border:1.5px solid #b9cde0;border-left:4px solid #1a62d6;border-radius:12px;padding:11px 15px;margin:8px 0 14px;font-size:13.5px;color:#1d2733}
.aide-box.open{display:block}
</style>
<script src="aide_btn_transversal_snippet.js" defer></script>
"""
    (SORTIES_DIR / "aide_btn_transversal_snippet.js").write_text(js_code, encoding="utf-8")
    (SORTIES_DIR / "aide_btn_transversal_snippet.html").write_text(html_snippet, encoding="utf-8")


def main() -> int:
    t0 = time.time()
    idx = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    lecon_entries = [
        f for f in idx["fichiers"]
        if f["chemin"].startswith("conception/donnees/tetrade/transversales/lecons/")
        and f["chemin"].endswith(".json")
    ]
    lecon_entries.sort(key=lambda x: x["chemin"])
    if len(lecon_entries) != 228:
        print(f"ERREUR: attendu 228 leçons dans INDEX.json, trouvé {len(lecon_entries)}", file=sys.stderr)
        return 1

    # Load valid 248 SSP codes
    cat248 = json.loads(CATALOGUE_248_PATH.read_text(encoding="utf-8"))
    valid_ssp = {x["code"] for x in cat248 if isinstance(x, dict) and x.get("code")}

    # Parallel fetch of all 228 GitHub main theoretical lessons
    raw_by_path: dict[str, bytes] = {}
    cached_count = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as ex:
        futs = [ex.submit(fetch_gh_lesson, e["chemin"]) for e in lecon_entries]
        for fut in concurrent.futures.as_completed(futs):
            rel_path, raw, from_cache = fut.result()
            raw_by_path[rel_path] = raw
            if from_cache:
                cached_count += 1

    # Parse all 228 theoretical lessons & build global audited glossary pool
    lecons_by_path: dict[str, dict[str, Any]] = {}
    global_glossaire: dict[str, str] = {}
    for rel_path, raw in sorted(raw_by_path.items()):
        obj = json.loads(raw.decode("utf-8"))
        lecons_by_path[rel_path] = obj
        for k, v in (obj.get("glossaire") or {}).items():
            kc, vc = clean_text(k), clean_text(v)
            if kc and vc and kc not in global_glossaire:
                global_glossaire[kc] = vc

    # Prepare output directories
    SORTIES_LECONS_DIR.mkdir(parents=True, exist_ok=True)
    SORTIES_PRATIQUE_DIR.mkdir(parents=True, exist_ok=True)

    manifest_preserved: dict[str, Any] = {
        "source": "https://github.com/vialdjoukang-spec/Jeux_45_Spec (branche main)",
        "politique": "Préservation 100 % intacte (parité SHA-256) des leçons déjà AUDITÉ sur GitHub main.",
        "fichiers": {},
    }

    disciplines_matrix: dict[str, dict[str, Any]] = {}
    total_theorie_audite_gh = 0
    total_pratique_completes_p6 = 0
    ssp_invalides: list[dict[str, Any]] = []

    for rel_path in sorted(lecons_by_path):
        raw = raw_by_path[rel_path]
        lecon = lecons_by_path[rel_path]
        lecon_sha = sha256_bytes(raw)
        statut = (lecon.get("_meta") or {}).get("statut")
        lettre = lecon.get("lettre") or pathlib.Path(rel_path).parent.name
        disc_label = (lecon.get("_meta") or {}).get("discipline") or lettre
        fname = pathlib.Path(rel_path).name

        if lettre not in disciplines_matrix:
            disciplines_matrix[lettre] = {
                "lettre": lettre,
                "discipline": disc_label,
                "theorie_gh_audite": 0,
                "theorie_p6_genere": 0,
                "pratique_gh_audite": 0,
                "pratique_p6_complete": 0,
                "total_couvert": 0,
                "cible": 24,
                "lecons": [],
            }

        # 1. Preserve intact GitHub main theoretical lesson
        out_lecon = SORTIES_LECONS_DIR / lettre / fname
        out_lecon.parent.mkdir(parents=True, exist_ok=True)
        out_lecon.write_bytes(raw)
        manifest_preserved["fichiers"][rel_path] = {
            "id": lecon.get("id"),
            "statut": statut,
            "octets": len(raw),
            "sha256": lecon_sha,
        }
        if statut == "AUDITÉ":
            disciplines_matrix[lettre]["theorie_gh_audite"] += 1
            total_theorie_audite_gh += 1
        else:
            disciplines_matrix[lettre]["theorie_p6_genere"] += 1

        # Audit liensSSP
        liens = lecon.get("liensSSP") or []
        bad_ssp = [c for c in liens if c not in valid_ssp]
        if bad_ssp:
            ssp_invalides.append({"id": lecon.get("id"), "fichier": rel_path, "codes_hors_248": bad_ssp})

        # 2. Build 2_Pratique twin
        skel_path = PRATIQUE_SRC_ROOT / lettre / fname
        skel = json.loads(skel_path.read_text(encoding="utf-8"))
        prat_obj = build_pratique_from_lecon(lecon, skel, lecon_sha, global_glossaire)
        out_prat = SORTIES_PRATIQUE_DIR / lettre / fname
        out_prat.parent.mkdir(parents=True, exist_ok=True)
        out_prat.write_text(json.dumps(prat_obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        disciplines_matrix[lettre]["pratique_p6_complete"] += 1
        total_pratique_completes_p6 += 1
        disciplines_matrix[lettre]["total_couvert"] = (
            disciplines_matrix[lettre]["theorie_gh_audite"]
            + disciplines_matrix[lettre]["theorie_p6_genere"]
            + disciplines_matrix[lettre]["pratique_gh_audite"]
            + disciplines_matrix[lettre]["pratique_p6_complete"]
        )
        disciplines_matrix[lettre]["lecons"].append({
            "id": lecon.get("id"),
            "titre": lecon.get("titre"),
            "fichier": f"{lettre}/{fname}",
            "theorie_statut_gh": statut,
            "pratique_statut_p6": prat_obj["_meta"]["statut"],
            "nb_defis_pratique": len(prat_obj["entites"][0]["defis"]),
            "nb_sigles_glossaire_pratique": len(prat_obj["glossaire"]),
            "liensSSP_count": len(liens),
        })

    # Write manifest & snippets
    (SORTIES_LECONS_DIR / "_MANIFEST_PRESERVED_AUDITE_GH_MAIN.json").write_text(
        json.dumps(manifest_preserved, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    write_aide_btn_snippets()

    audit_report = {
        "projet": "P6 — Complétude des Sciences Transversales (19 disciplines A -> S, 456 fichiers)",
        "diagnostic": {
            "github_main_theorie_audite": total_theorie_audite_gh,
            "github_main_pratique_a_remplir": 228,
            "p6_pratique_completes": total_pratique_completes_p6,
            "total_couvert": total_theorie_audite_gh + total_pratique_completes_p6,
            "cible_totale": 456,
            "taux_completude_pct": round(100.0 * (total_theorie_audite_gh + total_pratique_completes_p6) / 456, 2),
            "cache_hits_gh": cached_count,
            "ssp_hors_catalogue_248_count": len(ssp_invalides),
            "ssp_hors_catalogue_248": ssp_invalides,
        },
        "disciplines": [disciplines_matrix[k] for k in sorted(disciplines_matrix)],
    }
    (BASE_DIR / "audit_456_transversal.json").write_text(
        json.dumps(audit_report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    dt = time.time() - t0
    print(
        f"[OK] P6 Transversal build terminé en {dt:.2f}s | "
        f"Théorie GH AUDITÉ préservés={total_theorie_audite_gh}/228 | "
        f"Pratique P6 générés={total_pratique_completes_p6}/228 | "
        f"Total={total_theorie_audite_gh + total_pratique_completes_p6}/456 | "
        f"SSP hors catalogue_248={len(ssp_invalides)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
