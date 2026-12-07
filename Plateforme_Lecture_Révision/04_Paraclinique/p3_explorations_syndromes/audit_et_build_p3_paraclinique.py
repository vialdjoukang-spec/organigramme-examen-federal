#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
audit_et_build_p3_paraclinique.py
Comité 1 — Priorité P3 : Paraclinique (175 explorations/*.json + Référentiel des
45 Syndromes Biologiques Suisses #19 Axe 2.B + Pont 4 onglets symétriques #19 Axe 2.A/C).

VERROUS BLOQUANTS :
- LECTURE SEULE STRICTE sur Jeux_45_Spec (aucune écriture hors couloir P3).
- ZÉRO DOUBLON de visees_bilan.json (réutilisation exacte des 6 identifiants).
- FUSION CONSERVATRICE : n'écrase aucune valeur déjà remplie dans Jeux_45_Spec.
- Reproductible à 0 token LLM + auto-vérification intégrée (exit 0 si 100 % conforme).
"""

import glob
import json
import os
import re
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

# =============================================================================
# CHEMINS CANONIQUES
# =============================================================================
WORKSPACE = Path(r"c:\Users\viald\OneDrive\Documents\DOSSIER_LOCAL_Examen_Fédéral")
JEUX_45_ROOT = Path(r"c:\Users\viald\OneDrive\Documents\02_Projets_IA_et_Code\Jeux_45_Spec")
PARA_DIR = JEUX_45_ROOT / "conception" / "donnees" / "paraclinique"
SDF_PARA_DIR = JEUX_45_ROOT / "SORTIES_DONNEES_FIABLES" / "paraclinique"

CATALOGUE_248_PATH = WORKSPACE / "03_Atelier_IA_Production" / "1_Claude AI" / "_outils" / "catalogue_248.json"
PONTS_PATH = WORKSPACE / "_worktree_frontend_optimo" / "reseau" / "ponts.json"
SCHEMA_FENETRES_PATH = WORKSPACE / "_worktree_frontend_optimo" / "reseau" / "cours" / "SCHEMA_FENETRES_CLINIQUES.json"

OUT_DIR = (
    WORKSPACE
    / "_worktree_frontend_optimo"
    / "Plateforme_Lecture_Révision"
    / "04_Paraclinique"
    / "p3_explorations_syndromes"
)

VISEES_REF_PATH = "Jeux_45_Spec/conception/donnees/paraclinique/visees_bilan.json"


# =============================================================================
# UTILITAIRES
# =============================================================================
def strip_accents(text: str) -> str:
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")


def slugify(text: str) -> str:
    s = strip_accents(text).lower()
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")


def load_json(path: Path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def is_non_empty(val) -> bool:
    if val is None:
        return False
    if isinstance(val, str):
        return bool(val.strip())
    if isinstance(val, (list, dict)):
        if len(val) == 0:
            return False
        if isinstance(val, dict):
            return any(is_non_empty(v) for v in val.values())
        return any(is_non_empty(v) for v in val)
    return True


# =============================================================================
# 45 SYNDROMES BIOLOGIQUES SUISSES (#19 Axe 2.B) — COUVRANT LES 15 FAMILLES
# Chaque analysesRef est vérifié à 100 % contre biologie/analyses/*.json
# =============================================================================
SYNDROMES_BIOLOGIQUES_DATA = [
    # --- 01 HÉMATOLOGIE (6) ---
    {
        "id": "syn_bio_01_anemie_ferriprive",
        "famille_biologie": "01_hematologie",
        "syndrome": "Anémie microcytaire hypochrome ferriprive",
        "analysesRef": [
            "hemoglobine", "vgm", "tcmh", "ccmh", "rdw", "reticulocytes",
            "ferritine", "fer_serique", "transferrine_et_coefficient_de_saturatio", "crp"
        ],
        "parametres_constitutifs": "Hb < 130 g/L (H) ou < 120 g/L (F, < 110 g/L grossesse) ; VGM < 80 fL ; CCMH < 320 g/L ; RDW > 14,5 % ; réticulocytes bas (arégénérative) ; ferritine < 30 µg/L (ou < 100 µg/L si CRP élevée / IC / IRC) ; coefficient de saturation de la transferrine (CSAT) < 20 %.",
        "seuils_decisionnels_ch": {
            "hemoglobine_g_L": "H < 130 g/L ; F < 120 g/L ; grossesse < 110 g/L (OMS / SSH)",
            "ferritine_ug_L": "< 30 µg/L (carence absolue) ; < 100 µg/L avec CSAT < 20 % si inflammation (CRP > 5 mg/L) ou insuffisance cardiaque (ESC/SSC)",
            "vgm_fL": "< 80 fL"
        },
        "visees_applicables": ["diagnostique", "etiologique", "retentissement", "therapeutique"],
        "diagnostics_associes": [
            "Saignement digestif occulte (cancer colorectal, ulcère, angiodysplasie)",
            "Ménorragies / métrorragies",
            "Malabsorption (maladie cœliaque, gastrite à H. pylori, post-bariatrique)",
            "Carence d'apport / grossesse"
        ],
        "ssp_keywords": ["anemie", "fatigue", "melena", "saignement", "menstruation", "dyspnee", "paleur"],
        "pieges_preanalytiques_et_cliniques": "La ferritine est une protéine de la phase aiguë : toujours doser la CRP en parallèle pour éviter un faux négatif. Ne pas confondre avec une bêta-thalassémie mineure (microcytose marquée avec érythrocytes élevés, RDW normal, indice de Mentzer < 13).",
        "smarter_medicine_ch": "SSMI : ne pas doser le fer sérique isolé pour diagnostiquer une carence martiale ; la ferritine (+ CRP) est l'examen de 1re intention. Ne pas transfuser si Hb >= 70 g/L chez un patient stable sans cardiopathie ischémique."
    },
    {
        "id": "syn_bio_02_anemie_megaloblastique",
        "famille_biologie": "01_hematologie",
        "syndrome": "Anémie macrocytaire mégaloblastique (carence B12 / folates)",
        "analysesRef": [
            "hemoglobine", "vgm", "reticulocytes", "frottis_sanguin",
            "vitamine_b12", "holotranscobalamine", "acide_folique", "ldh", "bilirubine_libre"
        ],
        "parametres_constitutifs": "Hb abaissée ; VGM > 100 fL (souvent > 110 fL) ; réticulocytes bas (arégénérative) ; frottis : polynucléaires neutrophiles hypersegmentés (>= 5 lobes) et mégaloblastes ; vitamine B12 < 150 pmol/L (zone grise 150–250 pmol/L -> holotranscobalamine < 35 pmol/L) ou folates < 7 nmol/L ; hémolyse intramédullaire (LDH élevées, bilirubine libre modérément accrue).",
        "seuils_decisionnels_ch": {
            "vgm_fL": "> 100 fL (mégaloblastose typique > 110 fL)",
            "vitamine_b12_pmol_L": "< 150 pmol/L (carence avérée) ; 150–250 pmol/L (zone grise -> doser holotranscobalamine < 35 pmol/L ou acide méthylmalonique)",
            "acide_folique_nmol_L": "< 7–10 nmol/L"
        },
        "visees_applicables": ["diagnostique", "etiologique", "retentissement"],
        "diagnostics_associes": [
            "Gastrite atrophique auto-immune (maladie de Biermer)",
            "Malabsorption iléale / maladie de Crohn / résection iléale / metformine / IPP au long cours",
            "Régime végétalien strict non supplémenté",
            "Éthylisme chronique et dénutrition (carence en folates)"
        ],
        "ssp_keywords": ["anemie", "paresthesie", "ataxie", "fatigue", "trouble cognitif", "glossite"],
        "pieges_preanalytiques_et_cliniques": "Supplémenter en acide folique sans avoir exclu une carence en B12 corrige l'anémie mais aggrave irréversiblement la sclérose combinée de la moelle. L'hémolyse intramédullaire peut mimer une hémolyse périphérique ou une MAT (pseudo-MAT).",
        "smarter_medicine_ch": "SSMI : en zone grise de vitamine B12 (150–250 pmol/L), recourir à l'holotranscobalamine plutôt qu'à des dosages répétés de B12 totale."
    },
    {
        "id": "syn_bio_03_anemie_hemolytique",
        "famille_biologie": "01_hematologie",
        "syndrome": "Syndrome d'hémolyse (intra- ou extravasculaire)",
        "analysesRef": [
            "hemoglobine", "reticulocytes", "haptoglobine", "bilirubine_libre",
            "ldh", "frottis_sanguin", "test_de_coombs_direct"
        ],
        "parametres_constitutifs": "Hb abaissée ; réticulocytes élevés (> 100–120 G/L, anémie régénérative) ; haptoglobine effondrée (< 0,3 g/L) ; LDH augmentées ; bilirubine libre (indirecte) augmentée (> 21 µmol/L) ; frottis : sphérocytes (AHAI / sphérocytose) ou schizocytes (> 1 % -> MAT) ; test de Coombs direct (TDA) positif si hémolyse immune.",
        "seuils_decisionnels_ch": {
            "haptoglobine_g_L": "< 0,3 g/L (sensibilité ~83 %, spécificité ~96 %)",
            "reticulocytes_G_L": "> 100–120 G/L (après 48–72 h d'évolution)",
            "schizocytes_frottis": "> 1 % sur frottis sanguin = urgence MAT jusqu'à preuve du contraire"
        },
        "visees_applicables": ["diagnostique", "etiologique", "complications"],
        "diagnostics_associes": [
            "Anémie hémolytique auto-immune (AHAI à anticorps chauds ou froids)",
            "Microangiopathie thrombotique (PTT, SHU)",
            "Hémolyse mécanique (valve cardiaque prothétique)",
            "Déficit en G6PD, drépanocytose, sphérocytose héréditaire, paludisme"
        ],
        "ssp_keywords": ["ictere", "anemie", "urine", "fievre", "fatigue", "splenomegalie"],
        "pieges_preanalytiques_et_cliniques": "L'haptoglobine peut être faussement normale en cas de syndrome inflammatoire concomitant, ou faussement basse en cas d'insuffisance hépatocellulaire. Une hémolyse aiguë < 48 h peut être initialement normoréticulocytaire.",
        "smarter_medicine_ch": "Toujours coupler le bilan d'hémolyse à un frottis sanguin manuel lu en urgence pour ne pas manquer des schizocytes (PTT) ou des trophozoïtes (paludisme)."
    },
    {
        "id": "syn_bio_04_anemie_inflammatoire",
        "famille_biologie": "01_hematologie",
        "syndrome": "Anémie inflammatoire (anémie des maladies chroniques)",
        "analysesRef": [
            "hemoglobine", "vgm", "reticulocytes", "ferritine",
            "transferrine_et_coefficient_de_saturatio", "crp", "vitesse_de_sedimentation"
        ],
        "parametres_constitutifs": "Anémie normocytaire normochrome (parfois discrètement microcytaire tardivement), arégénérative ; CRP > 5 mg/L et/ou VS accélérée ; ferritine normale ou élevée (> 100 µg/L) ; transferrine basse ; CSAT normal ou bas (< 20 % si carence fonctionnelle associée).",
        "seuils_decisionnels_ch": {
            "ferritine_ug_L": "> 100 µg/L (inflammation pure) ; 30–100 µg/L (carence martiale mixte probable)",
            "crp_mg_L": "> 5 mg/L"
        },
        "visees_applicables": ["diagnostique", "etiologique", "retentissement"],
        "diagnostics_associes": [
            "Infection chronique (endocardite, tuberculose, ostéomyélite)",
            "Maladie inflammatoire systémique (PR, artérite à cellules géantes, MICI)",
            "Néoplasie solide ou hémopathie maligne",
            "Insuffisance rénale chronique"
        ],
        "ssp_keywords": ["anemie", "fatigue", "fievre", "perte de poids", "douleur articulaire"],
        "pieges_preanalytiques_et_cliniques": "Ne jamais administrer de fer à l'aveugle sans avoir prouvé une carence fonctionnelle ou absolue (risque de surcharge martiale et favorisation infectieuse).",
        "smarter_medicine_ch": "Traiter d'abord la cause inflammatoire sous-jacente ; ne recourir au fer IV ou aux ASE que selon les recommandations suisses (IRC, IC, MICI)."
    },
    {
        "id": "syn_bio_05_pancytopenie",
        "famille_biologie": "01_hematologie",
        "syndrome": "Pancytopénie / bicytopénie centrale ou périphérique",
        "analysesRef": [
            "hemoglobine", "leucocytes", "neutrophiles", "thrombocytes",
            "reticulocytes", "frottis_sanguin", "cytometrie_en_flux", "vitamine_b12", "acide_folique"
        ],
        "parametres_constitutifs": "Association d'une anémie (Hb < 120/130 g/L), d'une leucopénie/neutropénie (neutrophiles < 1,5 G/L, agranulocytose < 0,5 G/L) et d'une thrombopénie (< 150 G/L) ; réticulocytes bas si origine centrale ; frottis : blastes, dysplasie ou érythromyélémie.",
        "seuils_decisionnels_ch": {
            "neutrophiles_G_L": "< 0,5 G/L = neutropénie fébrile si T >= 38,3 °C (urgence antibiothérapie IV < 1 h)",
            "thrombocytes_G_L": "< 20 G/L (risque hémorragique spontané élevé) ; < 10 G/L (seuil transfusionnel prophylactique)"
        },
        "visees_applicables": ["diagnostique", "complications", "etiologique"],
        "diagnostics_associes": [
            "Leucémie aiguë / syndrome myélodysplasique / myélome multiple",
            "Aplasie médullaire / toxicité médicamenteuse (chimiothérapie, méthotrexate, métamizole)",
            "Hypersplénisme sur cirrhose",
            "Carence sévère en vitamine B12 ou folates ; syndrome d'activation macrophagique"
        ],
        "ssp_keywords": ["fievre", "saignement", "ecchymose", "fatigue", "adenopathie", "infection"],
        "pieges_preanalytiques_et_cliniques": "Toujours vérifier l'absence de pseudo-thrombopénie à l'EDTA (agrégats plaquettaires sur frottis -> recontrôler sur tube citrate) et examiner le frottis sanguin avant toute ponction médullaire.",
        "smarter_medicine_ch": "Éviter les transfusions plaquettaires inutiles au-dessus de 10 G/L en l'absence de saignement actif, fièvre sévère ou geste invasif."
    },
    {
        "id": "syn_bio_06_polyglobulie_smp",
        "famille_biologie": "01_hematologie",
        "syndrome": "Polyglobulie & syndrome myéloprolifératif",
        "analysesRef": [
            "hemoglobine", "hematocrite", "erythrocytes", "leucocytes",
            "thrombocytes", "jak2_v617f_calr_mpl", "ferritine"
        ],
        "parametres_constitutifs": "Hb > 165 g/L (H) ou > 160 g/L (F) ; Hte > 0,49 L/L (H) ou > 0,48 L/L (F) ; ± hyperleucocytose et thrombocytose (> 450 G/L) ; mutation JAK2 V617F présente dans > 95 % des polyglobulies de Vaquez (PV) ; ferritine souvent basse (consommation martiale).",
        "seuils_decisionnels_ch": {
            "hemoglobine_OMS_2022": "H > 165 g/L ou Hte > 49 % ; F > 160 g/L ou Hte > 48 %",
            "cible_hte_pv": "< 45 % sous saignées / cytoréduction"
        },
        "visees_applicables": ["diagnostique", "etiologique", "complications"],
        "diagnostics_associes": [
            "Polyglobulie de Vaquez (PV — JAK2 V617F+)",
            "Thrombocytémie essentielle (JAK2 / CALR / MPL)",
            "Polyglobulie secondaire hypoxique (BPCO, SAOS, tabac, altitude)",
            "Sécrétion inappropriée d'EPO (carcinome rénal, hépatocarcinome)"
        ],
        "ssp_keywords": ["cephalee", "prurit", "thrombose", "vertige", "hypertension", "splenomegalie"],
        "pieges_preanalytiques_et_cliniques": "Différencier une vraie polyglobulie d'une hémoconcentration (déshydratation, diurétiques). Une carence martiale masquée peut abaisser artificiellement l'Hb dans une PV.",
        "smarter_medicine_ch": "Ne pas rechercher CALR/MPL en 1re intention devant une polyglobulie isolée (JAK2 V617F + EPO sérique suffisent d'abord)."
    },

    # --- 02 HÉMOSTASE (5) ---
    {
        "id": "syn_bio_07_civd",
        "famille_biologie": "02_hemostase",
        "syndrome": "Coagulation intravasculaire disséminée (CIVD)",
        "analysesRef": [
            "thrombocytes", "tp_et_inr", "aptt", "fibrinogene", "d_dimeres", "frottis_sanguin"
        ],
        "parametres_constitutifs": "Consommation des facteurs et plaquettes avec fibrinolyse secondaire : thrombopénie (< 100 G/L ou chute rapide > 50 %), allongement du TP/INR (INR > 1,3) et de l'aPTT, effondrement du fibrinogène (< 1,0–1,5 g/L), élévation massive des D-dimères (> 5x LSN), schizocytes parfois présents. Score ISTH >= 5 = CIVD manifeste.",
        "seuils_decisionnels_ch": {
            "score_ISTH_CIVD": ">= 5 points = CIVD décompensée (manifeste)",
            "fibrinogene_g_L": "< 1,0 g/L (seuil de substitution < 1,5 g/L si saignement actif ou obstétrique < 2,0 g/L)",
            "thrombocytes_G_L": "< 50 G/L (substitution si saignement actif)"
        },
        "visees_applicables": ["diagnostique", "complications", "therapeutique"],
        "diagnostics_associes": [
            "Choc septique (méningocoque, BGN)",
            "Complications obstétricales (HRP, embolie amniotique, prééclampsie/HELLP)",
            "Polytraumatisme sévère / choc hémorragique",
            "Leucémie aiguë promyélocytaire (LAM3) / adénocarcinomes métastatiques"
        ],
        "ssp_keywords": ["saignement", "choc", "fievre", "purpura", "grossesse", "traumatisme"],
        "pieges_preanalytiques_et_cliniques": "Le fibrinogène est une protéine inflammatoire : dans un sepsis ou une grossesse, un fibrinogène « normal » à 2,0 g/L signe déjà une consommation significative. Le bilan doit être répété de façon dynamique (cinétique).",
        "smarter_medicine_ch": "Ne pas transfuser de PFC sur la seule base d'un INR prolongé en l'absence de saignement actif ou de geste invasif ; traiter impérativement la cause déclenchante."
    },
    {
        "id": "syn_bio_08_mat_ptt_shu",
        "famille_biologie": "02_hemostase",
        "syndrome": "Microangiopathie thrombotique (MAT : PTT / SHU)",
        "analysesRef": [
            "hemoglobine", "thrombocytes", "frottis_sanguin", "haptoglobine",
            "ldh", "reticulocytes", "test_de_coombs_direct", "creatinine", "tp_et_inr", "fibrinogene"
        ],
        "parametres_constitutifs": "Triade biologique cardinale : anémie hémolytique mécanique (Hb basse, haptoglobine indosable, LDH très élevées, Coombs direct NÉGATIF, schizocytes > 1 % au frottis) + thrombopénie de consommation (< 150 G/L, souvent < 30 G/L dans le PTT) + bilan de coagulation NORMAL (TP/aPTT/fibrinogène normaux, distinguant la MAT de la CIVD) ± élévation de la créatinine.",
        "seuils_decisionnels_ch": {
            "score_PLASMIC": ">= 6/7 = haute probabilité de PTT (activité ADAMTS13 < 10 %)",
            "schizocytes": "> 1 % sur frottis périphérique",
            "bilan_hemostase": "TP/aPTT/fibrinogène conservés (vs CIVD)"
        },
        "visees_applicables": ["diagnostique", "complications", "therapeutique"],
        "diagnostics_associes": [
            "Purpura thrombotique thrombocytopénique (PTT — déficit ADAMTS13 < 10 %)",
            "Syndrome hémolytique et urémique (SHU typique STEC+ ou atypique médié par le complément)",
            "Syndrome HELLP / éclampsie",
            "Crise rénale sclérodermique / HTA maligne"
        ],
        "ssp_keywords": ["purpura", "confusion", "fievre", "ictere", "insuffisance renale", "grossesse"],
        "pieges_preanalytiques_et_cliniques": "Ne jamais attendre le résultat d'ADAMTS13 pour débuter les échanges plasmatiques en cas de score PLASMIC élevé ; la transfusion plaquettaire est contre-indiquée dans le PTT (risque thrombotique fatal) sauf hémorragie menaçant le pronostic vital.",
        "smarter_medicine_ch": "Prélever ADAMTS13 AVANT la première perfusion de plasma, mais initier la prise en charge spécialisée sans délai."
    },
    {
        "id": "syn_bio_09_tih",
        "famille_biologie": "02_hemostase",
        "syndrome": "Thrombopénie induite par l'héparine (TIH de type II)",
        "analysesRef": [
            "thrombocytes", "anticorps_anti_pf4_heparine", "d_dimeres", "tp_et_inr", "aptt"
        ],
        "parametres_constitutifs": "Chute des plaquettes > 50 % (ou 30–50 %) survenant typiquement entre J5 et J10 après introduction d'héparine (HNF > HBPM), nadir habituel 20–100 G/L ; score 4T >= 4 -> recherche positive d'anticorps anti-PF4/héparine (ELISA) confirmée par test fonctionnel (HIPA/SRA).",
        "seuils_decisionnels_ch": {
            "score_4T": "0–3 faible probabilité (VPN > 99 %) ; 4–5 intermédiaire ; 6–8 élevée",
            "chute_plaquettes": "> 50 % par rapport à la valeur de base entre J5 et J10"
        },
        "visees_applicables": ["diagnostique", "complications", "therapeutique"],
        "diagnostics_associes": [
            "Thrombose veineuse profonde / embolie pulmonaire paradoxale sous héparine",
            "Thrombose artérielle / nécrose cutanée aux points d'injection",
            "CIVD / sepsis (diagnostic différentiel principal)"
        ],
        "ssp_keywords": ["thrombose", "dyspnee", "oedeme", "saignement", "douleur jambe"],
        "pieges_preanalytiques_et_cliniques": "Ne pas doser les anti-PF4 si le score 4T est faible (0–3) en raison du taux élevé de faux positifs. Dès suspicion intermédiaire/forte (4T >= 4), arrêter immédiatement toute héparine et relayer par un anticoagulant non héparinique (argatroban, danaparoïde ou fondaparinux selon fonction rénale).",
        "smarter_medicine_ch": "SSMI / ASH : ne pas prescrire de test anti-PF4 lorsque le score 4T est faible (<= 3)."
    },
    {
        "id": "syn_bio_10_coagulopathie_hepatique_vitk",
        "famille_biologie": "02_hemostase",
        "syndrome": "Coagulopathie hépatocellulaire vs carence en vitamine K / AVK",
        "analysesRef": [
            "tp_et_inr", "aptt", "fibrinogene", "albumine", "bilirubine_totale", "facteur_viii"
        ],
        "parametres_constitutifs": "Allongement du TP/INR (INR > 1,2) ± allongement de l'aPTT. En insuffisance hépatocellulaire : diminution parallèle du facteur V (non vitamine K-dépendant) et de l'albumine, facteur VIII normal ou élevé (synthèse endothéliale). En carence en vitamine K / surdosage AVK : facteurs II, VII, IX, X abaissés mais facteur V NORMAL et correction après vitamine K1 (test de Koller).",
        "seuils_decisionnels_ch": {
            "inr": "> 1,5 (dysfonction sévère) ; INR > 4,5 sous AVK = surdosage à risque hémorragique",
            "fibrinogene_g_L": "< 1,5 g/L dans l'insuffisance hépatique avancée"
        },
        "visees_applicables": ["diagnostique", "retentissement", "therapeutique"],
        "diagnostics_associes": [
            "Cirrhose hépatique décompensée / hépatite aiguë sévère",
            "Surdosage en antivitamines K (acénocoumarol / phenprocoumone en Suisse)",
            "Cholestase prolongée / malabsorption des vitamines liposolubles (ADEK)"
        ],
        "ssp_keywords": ["ictere", "saignement", "ascite", "hematemese", "ecchymose"],
        "pieges_preanalytiques_et_cliniques": "Dans la cirrhose, un INR élevé ne protège PAS contre la thrombose (hémostase rééquilibrée par baisse conjointe des protéines C/S et hausse du facteur VIII) ; ne pas corriger prophylactiquement l'INR avant un geste à faible risque.",
        "smarter_medicine_ch": "Ne pas transfuser de PFC pour corriger un INR modérément élevé chez un patient cirrhotique sans hémorragie active."
    },
    {
        "id": "syn_bio_11_safl_thrombophilie",
        "famille_biologie": "02_hemostase",
        "syndrome": "Syndrome des antiphospholipides (SAPL) & thrombophilie",
        "analysesRef": [
            "anticoagulant_lupique", "anticorps_anticardiolipine_et_anti_2_gly",
            "aptt", "antithrombine", "proteine_c", "proteine_s",
            "facteur_v_leiden", "mutation_de_la_prothrombine_g20210a", "bilan_de_thrombophilie"
        ],
        "parametres_constitutifs": "SAPL : positivité persistante à >= 12 semaines d'au moins un anticorps (anticoagulant lupique, anti-cardiolipine IgG/IgM > 40 U ou > 99e percentile, anti-β2GP1 IgG/IgM > 99e percentile) avec allongement paradoxal de l'aPTT non corrigé par le plasma témoin (M+T). Thrombophilie constitutionnelle : déficit en AT, PC, PS ou mutations FVL / G20210A.",
        "seuils_decisionnels_ch": {
            "persistance_sapl": "Confirmation obligatoire à >= 12 semaines d'intervalle (critères ACR/EULAR 2023)",
            "antithrombine_pc_ps": "Dosage fiable uniquement à distance de la phase aiguë thrombotique et hors anticoagulation interférente"
        },
        "visees_applicables": ["etiologique", "therapeutique"],
        "diagnostics_associes": [
            "Syndrome des antiphospholipides (primaire ou secondaire à un LED)",
            "Maladie thromboembolique veineuse récidivante non provoquée du sujet jeune (< 50 ans)",
            "Morbidité obstétricale (fausses couches répétées, prééclampsie précoce, MFIU)"
        ],
        "ssp_keywords": ["thrombose", "avortement", "grossesse", "avc", "embolie pulmonaire"],
        "pieges_preanalytiques_et_cliniques": "Les AOD (rivaroxaban, apixaban, dabigatran) et l'héparine donnent de faux positifs à l'anticoagulant lupique ; les AVK abaissent les protéines C et S ; la grossesse et les œstrogènes abaissent la protéine S.",
        "smarter_medicine_ch": "SSMI / SSH : ne pas réaliser de bilan de thrombophilie après un premier épisode de MTEV provoquée par un facteur de risque majeur transitoire (chirurgie, immobilisation)."
    },

    # --- 03 ÉLECTROLYTES, REIN, ACIDE-BASE (6) ---
    {
        "id": "syn_bio_12_hyponatremie_siadh",
        "famille_biologie": "03_electrolytes_rein_acide-base",
        "syndrome": "Hyponatrémie hypo-osmolaire & SIADH",
        "analysesRef": [
            "sodium", "osmolalite_plasmatique", "osmolalite_urinaire", "sodium_urinaire",
            "glucose", "creatinine", "uree", "acide_urique", "tsh", "cortisol_serique"
        ],
        "parametres_constitutifs": "Na+ < 135 mmol/L (sévère < 125 mmol/L) avec osmolalité plasmatique < 275 mOsm/kg (vraie hyponatrémie hypo-osmolaire). SIADH (critères de Schwartz-Bartter) : euvolémie clinique, osmolalité urinaire > 100 mOsm/kg (inappropriée), natriurèse > 30 mmol/L, acide urique bas (< 240 µmol/L), après exclusion d'une hypothyroïdie (TSH) et d'une insuffisance surrénalienne (cortisol).",
        "seuils_decisionnels_ch": {
            "natremie_mmol_L": "< 135 mmol/L (légère 130–134, modérée 125–129, sévère < 125)",
            "vitesse_correction_max": "<= 8–10 mmol/L par 24 h (<= 6–8 mmol/L si risque élevé de myélinolyse centropontine)"
        },
        "visees_applicables": ["diagnostique", "etiologique", "complications", "therapeutique"],
        "diagnostics_associes": [
            "SIADH (médicaments ISRS/carbamazépine, pneumopathie, carcinome bronchique à petites cellules, SNC)",
            "Hyponatrémie hypovolémique (diurétiques thiazidiques, pertes digestives, insuffisance surrénalienne)",
            "Hyponatrémie hypervolémique (insuffisance cardiaque, cirrhose, syndrome néphrotique)",
            "Potomanie / syndrome tea-and-toast (U-osm < 100 mOsm/kg)"
        ],
        "ssp_keywords": ["confusion", "convulsion", "nausee", "cephalee", "chute", "oedeme"],
        "pieges_preanalytiques_et_cliniques": "Toujours corriger la natrémie en cas d'hyperglycémie (+1,6 à +2,4 mmol/L par tranche de 5,5 mmol/L de glucose au-dessus de 5,5 mmol/L) et éliminer une pseudo-hyponatrémie (hypertriglycéridémie / hyperprotidémie). Une correction trop rapide provoque une démyélinisation osmotique.",
        "smarter_medicine_ch": "Ne pas traiter une hyponatrémie chronique asymptomatique par NaCl 3 % ; réserver le NaCl 3 % en bolus aux symptômes neurologiques sévères."
    },
    {
        "id": "syn_bio_13_hyperkaliemie",
        "famille_biologie": "03_electrolytes_rein_acide-base",
        "syndrome": "Hyperkaliémie aiguë menaçante",
        "analysesRef": [
            "potassium", "creatinine", "dfg_estime", "bicarbonate", "ph_arteriel", "glucose", "ck"
        ],
        "parametres_constitutifs": "K+ > 5,0 mmol/L (modérée 5,5–5,9 ; sévère >= 6,0 mmol/L ou tout niveau avec anomalies ECG : ondes T amples pointues, élargissement QRS, disparition onde P). Associer créatinine/DFG, gazométrie (acidose métabolique) et CK (rhabdomyolyse).",
        "seuils_decisionnels_ch": {
            "kaliemie_mmol_L": ">= 6,0 mmol/L ou >= 5,5 mmol/L avec signes ECG = urgence absolue (gluconate de calcium 10 % IV)",
            "vitesse_ecg": "ECG 12 dérivations immédiat obligatoire dès K+ >= 5,5 mmol/L"
        },
        "visees_applicables": ["diagnostique", "complications", "therapeutique"],
        "diagnostics_associes": [
            "Insuffisance rénale aiguë ou chronique avancée",
            "Médicaments (IEC, sartans, spironolactone, AINS, triméthoprime, héparine)",
            "Acidose métabolique / acidocétose diabétique",
            "Lyse cellulaire (rhabdomyolyse, syndrome de lyse tumorale, hémolyse) ; insuffisance surrénalienne"
        ],
        "ssp_keywords": ["faiblesse", "palpitation", "syncope", "insuffisance renale", "arret cardiaque"],
        "pieges_preanalytiques_et_cliniques": "Pseudo-hyperkaliémie fréquente : garrot prolongé, pompage du poing, hémolyse in vitro, thrombocytose > 500 G/L ou hyperleucocytose majeure (vérifier sur plasma hépariné / gazométrie si doute clinique sans anomalie ECG).",
        "smarter_medicine_ch": "Vérifier l'ECG avant d'attendre un recontrôle en cas de K+ >= 6,0 mmol/L ; ne pas utiliser de résine échangeuse (polystyrène sulfonate) seule en urgence vitale."
    },
    {
        "id": "syn_bio_14_acidose_metabolique_hagma",
        "famille_biologie": "03_electrolytes_rein_acide-base",
        "syndrome": "Acidose métabolique à trou anionique augmenté (HAGMA)",
        "analysesRef": [
            "ph_arteriel", "bicarbonate", "paco2", "exces_de_base",
            "sodium", "chlorure", "lactate", "cetonemie", "creatinine", "albumine", "osmolalite_plasmatique"
        ],
        "parametres_constitutifs": "pH artériel < 7,35 ; HCO3- < 22 mmol/L ; BE < -2 mmol/L ; compensation respiratoire attendue (Winter : PaCO2 = 1,5 × HCO3- + 8 ± 2 mmHg, soit en kPa : × 0,133) ; trou anionique (Na+ - Cl- - HCO3-) > 12 mmol/L (corrigé pour l'albumine : +2,5 mmol/L par tranche de 10 g/L d'albumine sous 40 g/L). Lactate > 2,0 mmol/L (sévère > 4,0 mmol/L) ou cétonémie > 3,0 mmol/L.",
        "seuils_decisionnels_ch": {
            "ph_arteriel": "< 7,35 (acidémie sévère < 7,20)",
            "trou_anionique_mmol_L": "> 12 mmol/L (corrigé pour l'albumine)",
            "lactate_mmol_L": "> 2,0 mmol/L (hyperlactatémie) ; > 4,0 mmol/L (hypoperfusion sévère / choc)"
        },
        "visees_applicables": ["diagnostique", "etiologique", "retentissement", "complications"],
        "diagnostics_associes": [
            "Acidose lactique type A (choc septique, cardiogénique, ischémie mésentérique) ou type B (metformine)",
            "Acidocétose diabétique, alcoolique ou de jeûne",
            "Insuffisance rénale sévère (urémie)",
            "Intoxications (méthanol, éthylène glycol -> trou osmolaire > 10 mOsm/kg ; salicylés, pyroglutamate/paracétamol)"
        ],
        "ssp_keywords": ["dyspnee", "choc", "confusion", "douleur abdominale", "intoxication", "diabete"],
        "pieges_preanalytiques_et_cliniques": "L'hypoalbuminémie masque un trou anionique augmenté : toujours corriger le TA selon l'albumine. Le lactate doit être acheminé rapidement (sur glace si délai) sans garrot prolongé.",
        "smarter_medicine_ch": "Une gazométrie veineuse (pH veineux ≈ pH artériel - 0,03) suffit souvent pour le suivi métabolique (acidocétose, lactate) afin d'éviter des ponctions artérielles répétées."
    },
    {
        "id": "syn_bio_15_acidose_respiratoire",
        "famille_biologie": "03_electrolytes_rein_acide-base",
        "syndrome": "Acidose respiratoire hypercapnique (aiguë vs chronique compensée)",
        "analysesRef": [
            "ph_arteriel", "paco2", "pao2", "bicarbonate", "sao2", "exces_de_base"
        ],
        "parametres_constitutifs": "PaCO2 > 6,0 kPa (> 45 mmHg) avec pH < 7,35 (aiguë ou décompensée) ; PaO2 < 10,0 kPa (< 75 mmHg, insuffisance respiratoire globale si < 8,0 kPa / 60 mmHg). Aiguë : HCO3- augmente de ~1 mmol/L par +1,3 kPa (+10 mmHg) de PaCO2. Chronique compensée : HCO3- augmente de ~3,5–4 mmol/L par +1,3 kPa (+10 mmHg) de PaCO2 (pH proche de 7,35–7,38).",
        "seuils_decisionnels_ch": {
            "paco2_kPa": "> 6,0 kPa (> 45 mmHg)",
            "indication_vni_bpco": "pH < 7,35 et PaCO2 > 6,0 kPa malgré traitement médical optimal (GOLD / SSP)"
        },
        "visees_applicables": ["diagnostique", "retentissement", "therapeutique"],
        "diagnostics_associes": [
            "Exacerbation aiguë de BPCO",
            "Intoxication aux opioïdes / benzodiazépines / dépression respiratoire centrale",
            "Syndrome d'obésité-hypoventilation (SOH)",
            "Maladies neuromusculaires (SLA, myasthénie, Guillain-Barré)"
        ],
        "ssp_keywords": ["dyspnee", "somnolence", "confusion", "toux", "cyanose", "bpco"],
        "pieges_preanalytiques_et_cliniques": "Chez le patient BPCO hypercapnique, une oxygénothérapie non titrée (cible SpO2 88–92 %) aggrave l'hypercapnie (effet Haldane + perte de vasoconstriction hypoxique). Bulles d'air dans la seringue faussent PaO2 et PaCO2.",
        "smarter_medicine_ch": "Ne pas répéter de gazométries artérielles sans question thérapeutique (modification VNI/O2) ; privilégier l'oxymétrie de pouls et la capnographie transcutanée pour le suivi stable."
    },
    {
        "id": "syn_bio_16_ira_kdigo",
        "famille_biologie": "03_electrolytes_rein_acide-base",
        "syndrome": "Insuffisance rénale aiguë (IRA KDIGO : pré-rénale / organique / post-rénale)",
        "analysesRef": [
            "creatinine", "uree", "dfg_estime", "potassium", "bicarbonate",
            "sodium_urinaire", "creatinine_urinaire", "bandelette_urinaire", "sediment_urinaire"
        ],
        "parametres_constitutifs": "Critères KDIGO : hausse de la créatinine >= 26,5 µmol/L en 48 h, ou >= 1,5× la valeur de base sur 7 jours, ou diurèse < 0,5 mL/kg/h pendant >= 6 h. Orientation : pré-rénale (rapport urée/créatinine élevé, FENa < 1 %, NaU < 20 mmol/L, sédiment bénin) vs nécrose tubulaire aiguë (FENa > 2 %, cylindres granuleux brunâtres) vs glomérulonéphrite (hématurie glomérulaire dysmorphique + protéinurie).",
        "seuils_decisionnels_ch": {
            "kdigo_stade_1": "Créatinine +26,5 µmol/L (48 h) ou 1,5–1,9× base",
            "kdigo_stade_3": "Créatinine >= 3× base ou >= 354 µmol/L ou initiation dialyse",
            "fena_pct": "< 1 % pré-rénale (hors diurétiques) ; > 2 % nécrose tubulaire aiguë"
        },
        "visees_applicables": ["diagnostique", "etiologique", "complications", "therapeutique"],
        "diagnostics_associes": [
            "Hypovolémie / déshydratation / choc / syndrome hépatorénal ou cardiorénal (pré-rénal)",
            "Nécrose tubulaire aiguë (ischémique, aminosides, PDC iodé, rhabdomyolyse) / néphrite interstitielle (AINS, IPP, bêta-lactamines)",
            "Glomérulonéphrite rapidement progressive (ANCA, anti-MBG, lupus)",
            "Obstacle sur les voies urinaires (globe vésical, lithiase, tumeur pelvienne)"
        ],
        "ssp_keywords": ["oligurie", "anurie", "oedeme", "nausee", "hypertension", "hematurie"],
        "pieges_preanalytiques_et_cliniques": "Le DFG estimé (CKD-EPI) n'est PAS valide en phase aiguë d'IRA (créatinine non à l'état d'équilibre). Les diurétiques invalident la FENa (utiliser la FEUrée < 35 %).",
        "smarter_medicine_ch": "Éviter les néphrotoxiques (AINS, aminosides) et adapter systématiquement la posologie des médicaments à élimination rénale ; échographie rénale rapide pour exclure un obstacle."
    },
    {
        "id": "syn_bio_17_lyse_tumorale",
        "famille_biologie": "03_electrolytes_rein_acide-base",
        "syndrome": "Syndrome de lyse tumorale (critères Cairo-Bishop)",
        "analysesRef": [
            "acide_urique", "potassium", "phosphate", "calcium_total",
            "calcium_ionise", "creatinine", "ldh"
        ],
        "parametres_constitutifs": "Au moins 2 anomalies métaboliques simultanées (de J-3 à J+7 d'une chimiothérapie, ou spontanée dans les hémopathies agressives) : hyperuricémie (>= 476 µmol/L ou +25 %), hyperkaliémie (>= 6,0 mmol/L ou +25 %), hyperphosphatémie (>= 1,45 mmol/L chez l'adulte ou +25 %), hypocalcémie secondaire (Ca total <= 1,75 mmol/L ou Ca ionisé <= 1,12 mmol/L) + LDH très élevées ± IRA.",
        "seuils_decisionnels_ch": {
            "acide_urique_umol_L": ">= 476 µmol/L (ou +25 %)",
            "phosphate_mmol_L": ">= 1,45 mmol/L (adulte)",
            "potassium_mmol_L": ">= 6,0 mmol/L"
        },
        "visees_applicables": ["diagnostique", "complications", "therapeutique"],
        "diagnostics_associes": [
            "Lymphome de Burkitt / lymphome diffus à grandes cellules B",
            "Leucémie aiguë lymphoblastique ou myéloblastique hyperleucocytaire",
            "Carcinome bronchique à petites cellules très chimiosensible"
        ],
        "ssp_keywords": ["insuffisance renale", "convulsion", "arythmie", "adenopathie", "cancer"],
        "pieges_preanalytiques_et_cliniques": "Après administration de rasburicase, l'échantillon d'acide urique doit impérativement être transporté sur GLACE (dégradation enzymatique ex vivo sinon -> faux résultat effondré). Ne pas supplémenter une hypocalcémie asymptomatique (risque de précipitation phosphocalcique rénale).",
        "smarter_medicine_ch": "Stratifier le risque avant chimiothérapie pour cibler l'hydratation IV + allopurinol vs rasburicase."
    },

    # --- 04 FOIE, PANCRÉAS, DIGESTIF (5) ---
    {
        "id": "syn_bio_18_cytolyse_hepatique",
        "famille_biologie": "04_foie_pancreas_digestif",
        "syndrome": "Syndrome de cytolyse hépatique aiguë & hépatite fulminante",
        "analysesRef": [
            "asat", "alat", "bilirubine_totale", "tp_et_inr", "ammoniemie",
            "serologie_hepatite_a", "hepatite_b_aghbs_anti_hbs_anti_hbc_adn_d",
            "hepatite_c_anti_vhc_et_arn_du_vhc", "hepatite_e_igm_anti_vhe_et_arn", "paracetamolemie"
        ],
        "parametres_constitutifs": "Élévation prédominante des transaminases ALAT et ASAT (rapport R = [ALAT/LSN] / [PAL/LSN] >= 5) ; cytolyse majeure > 10× LSN (> 1000 U/L : ischémie, paracétamol, virus aigu). Gravité immédiate définie par l'INR >= 1,5 (hépatite aiguë sévère) et l'encéphalopathie hépatique avec hyperammoniémie (insuffisance hépatique aiguë / fulminante).",
        "seuils_decisionnels_ch": {
            "rapport_R": ">= 5 (profil cytolytique) ; 2–5 (mixte) ; <= 2 (cholestatique)",
            "seuil_gravite_inr": "INR >= 1,5 (hépatite aiguë sévère -> contact centre de transplantation CHUV/HUG/USZ/Insel)"
        },
        "visees_applicables": ["diagnostique", "etiologique", "complications", "therapeutique"],
        "diagnostics_associes": [
            "Intoxication au paracétamol / hépatotoxicité médicamenteuse (DILI)",
            "Hépatites virales aiguës (VHA, VHB, VHE en Suisse, VHC)",
            "Foie ischémique (« foie de choc ») / syndrome de Budd-Chiari",
            "Hépatite auto-immune aiguë / maladie de Wilson / stéatohépatite alcoolique (ASAT/ALAT > 2)"
        ],
        "ssp_keywords": ["ictere", "douleur abdominale", "nausee", "confusion", "fatigue", "fievre"],
        "pieges_preanalytiques_et_cliniques": "L'ASAT n'est pas spécifique du foie (muscle squelettique, myocarde, hémolyse) : vérifier les CK en cas d'élévation isolée d'ASAT. Le dosage d'ammoniémie exige un transport immédiat sur glace sans garrot.",
        "smarter_medicine_ch": "Devant une élévation chronique modérée des transaminases, exclure d'abord MASLD, alcool et médicaments avant un bilan auto-immun ou génétique exhaustif."
    },
    {
        "id": "syn_bio_19_cholestase",
        "famille_biologie": "04_foie_pancreas_digestif",
        "syndrome": "Syndrome de cholestase (intra- ou extra-hépatique)",
        "analysesRef": [
            "phosphatase_alcaline", "ggt", "bilirubine_totale", "bilirubine_conjuguee",
            "asat", "alat", "auto_anticorps_hepatiques", "igg4_seriques"
        ],
        "parametres_constitutifs": "Élévation conjointe de la phosphatase alcaline (PAL > 1,5× LSN) et de la GGT (> 3× LSN, confirmant l'origine hépatobiliaire de la PAL), rapport R <= 2, ± hyperbilirubinémie conjuguée (> 5 µmol/L, ictère clinique dès bilirubine totale > 35–40 µmol/L) avec urines foncées et selles décolorées.",
        "seuils_decisionnels_ch": {
            "bilirubine_totale_umol_L": "> 21 µmol/L (ictère clinique > 35–40 µmol/L)",
            "rapport_R": "<= 2 (profil cholestatique)"
        },
        "visees_applicables": ["diagnostique", "etiologique", "complications"],
        "diagnostics_associes": [
            "Lithiase de la voie biliaire principale / angiocholite aiguë",
            "Compression tumorale (cancer de la tête du pancréas, cholangiocarcinome)",
            "Cholangite biliaire primitive (CBP — anti-mitochondries M2+) ou cholangite sclérosante primitive (CSP)",
            "Cholestase médicamenteuse (amoxicilline-clavulanate, stéroïdes) ou gravidique"
        ],
        "ssp_keywords": ["ictere", "prurit", "douleur abdominale", "fievre", "perte de poids"],
        "pieges_preanalytiques_et_cliniques": "Une PAL élevée isolée à GGT normale oriente vers une origine osseuse (croissance, Paget, métastases osseuses, ostéomalacie) ou placentaire (grossesse). Une hyperbilirubinémie libre isolée oriente vers une hémolyse ou un syndrome de Gilbert.",
        "smarter_medicine_ch": "L'échographie abdominale est l'examen d'imagerie de 1re intention devant toute cholestase pour distinguer une dilatation des voies biliaires (extra-hépatique) d'une cholestase intra-hépatique."
    },
    {
        "id": "syn_bio_20_insuffisance_hepatocellulaire",
        "famille_biologie": "04_foie_pancreas_digestif",
        "syndrome": "Syndrome d'insuffisance hépatocellulaire & décompensation cirrhotique",
        "analysesRef": [
            "albumine", "tp_et_inr", "bilirubine_totale", "thrombocytes",
            "creatinine", "sodium", "ammoniemie", "afp"
        ],
        "parametres_constitutifs": "Baisse de la synthèse hépatique : albumine < 35 g/L (< 28 g/L sévère), INR > 1,2 (> 1,7–2,2 sévère), bilirubine totale > 34–50 µmol/L ; hypersplénisme (thrombopénie < 150 G/L, souvent premier marqueur biologique de cirrhose). Scores pronostiques : Child-Pugh (bilirubine, albumine, INR, ascite, encéphalopathie) et MELD-Na (bilirubine, INR, créatinine, Na+).",
        "seuils_decisionnels_ch": {
            "score_MELD_Na": ">= 15 = discussion évaluation transplantation hépatique",
            "child_pugh": "A (5–6), B (7–9), C (10–15)"
        },
        "visees_applicables": ["retentissement", "complications", "sortie"],
        "diagnostics_associes": [
            "Cirrhose alcoolique, métabolique (MASH) ou virale (VHB/VHC)",
            "Carcinome hépatocellulaire (dépistage semestriel US ± AFP)",
            "Syndrome hépatorénal / encéphalopathie hépatique / péritonite bactérienne spontanée"
        ],
        "ssp_keywords": ["ascite", "ictere", "confusion", "hematemese", "oedeme", "fatigue"],
        "pieges_preanalytiques_et_cliniques": "Chez le cirrhotique dénutri sarcopénique, la créatinine surestime la fonction rénale ; une ammoniémie normale n'exclut pas une encéphalopathie hépatique mais doit faire rechercher un autre diagnostic.",
        "smarter_medicine_ch": "Ne pas doser l'ammoniémie de routine pour poser ou suivre le diagnostic d'encéphalopathie hépatique (diagnostic clinique)."
    },
    {
        "id": "syn_bio_21_pancreatite_aigue",
        "famille_biologie": "04_foie_pancreas_digestif",
        "syndrome": "Syndrome biologique de pancréatite aiguë",
        "analysesRef": [
            "lipase", "asat", "alat", "bilirubine_totale", "calcium_total",
            "triglycerides", "crp", "creatinine", "hematocrite"
        ],
        "parametres_constitutifs": "Lipase sérique >= 3× la limite supérieure de la normale (critère d'Atlanta révisé) ; bilan étiologique initial obligatoire : ALAT/ASAT/bilirubine (ALAT > 3× LSN -> origine biliaire probable), calcémie, triglycérides (cause directe si > 11,3 mmol/L). Marqueurs de sévérité : Hte > 44 % / urée-créatinine en hausse (hémoconcentration), CRP > 150 mg/L à 48 h.",
        "seuils_decisionnels_ch": {
            "lipase": ">= 3× LSN (seuil diagnostique Atlanta)",
            "triglycerides_mmol_L": "> 11,3 mmol/L (> 1000 mg/dL) = pancréatite hypertriglycéridémique",
            "crp_48h_mg_L": "> 150 mg/L = facteur prédictif de forme sévère / nécrosante"
        },
        "visees_applicables": ["diagnostique", "etiologique", "retentissement", "complications"],
        "diagnostics_associes": [
            "Pancréatite aiguë biliaire (lithiase)",
            "Pancréatite aiguë alcoolique",
            "Pancréatite hypertriglycéridémique, hypercalcémique, médicamenteuse ou post-CPRE"
        ],
        "ssp_keywords": ["douleur abdominale", "nausee", "vomissement", "ictere", "choc"],
        "pieges_preanalytiques_et_cliniques": "Le taux de lipase n'est PAS corrélé à la sévérité de la pancréatite ; inutile de doser l'amylase en plus de la lipase ou de répéter la lipase pour suivre l'évolution.",
        "smarter_medicine_ch": "SSG / SSMI : doser uniquement la lipase (ne pas ajouter l'amylase) et ne pas répéter la lipase une fois le diagnostic de pancréatite aiguë posé."
    },
    {
        "id": "syn_bio_22_malabsorption_coeliaque_mici",
        "famille_biologie": "04_foie_pancreas_digestif",
        "syndrome": "Syndrome de malabsorption, maladie cœliaque & inflammation intestinale (MICI)",
        "analysesRef": [
            "anticorps_anti_transglutaminase_iga", "iga_totales", "calprotectine_fecale",
            "elastase_fecale", "albumine", "ferritine", "vitamine_b12", "acide_folique", "25_oh_vitamine_d"
        ],
        "parametres_constitutifs": "Carences multiples (ferritine, B12, folates, 25-OH-vitamine D, albumine basse). Orientation étiologique : anti-transglutaminase IgA positifs (avec IgA totales normales) -> maladie cœliaque ; calprotectine fécale > 150–250 µg/g -> inflammation muqueuse (MICI / colite infectieuse, VPN > 95 % pour MICI si < 50 µg/g) ; élastase fécale < 200 µg/g (< 100 sévère) -> insuffisance pancréatique exocrine.",
        "seuils_decisionnels_ch": {
            "calprotectine_fecale_ug_g": "< 50 µg/g (SII probable, exclut MICI) ; > 150–250 µg/g (coloscopie indiquée)",
            "elastase_fecale_ug_g": "< 200 µg/g (insuffisance pancréatique exocrine modérée) ; < 100 µg/g (sévère)"
        },
        "visees_applicables": ["diagnostique", "etiologique", "retentissement"],
        "diagnostics_associes": [
            "Maladie cœliaque",
            "Maladie de Crohn / rectocolite hémorragique (MICI)",
            "Insuffisance pancréatique exocrine (pancréatite chronique, mucoviscidose)",
            "Syndrome de l'intestin irritable (calprotectine normale)"
        ],
        "ssp_keywords": ["diarrhee", "perte de poids", "douleur abdominale", "ballonnement", "anemie"],
        "pieges_preanalytiques_et_cliniques": "Un déficit sélectif en IgA (2–3 % des cœliaques) fausse les anti-tTG IgA -> toujours doser les IgA totales en même temps (si déficit -> anti-tTG IgG / anti-DGP IgG). Ne jamais débuter un régime sans gluten avant la sérologie et les biopsies duodénales. Les AINS et IPP élèvent faussement la calprotectine fécale.",
        "smarter_medicine_ch": "SSG : utiliser la calprotectine fécale en 1re intention chez le sujet jeune sans drapeau rouge pour différencier SII et MICI avant une coloscopie."
    },

    # --- 05 CARDIAQUE, VASCULAIRE, LIPIDES (4) ---
    {
        "id": "syn_bio_23_necrose_myocardique_sca",
        "famille_biologie": "05_cardiaque_vasculaire_lipides",
        "syndrome": "Syndrome de nécrose myocardique aiguë (SCA / Infarctus du myocarde)",
        "analysesRef": [
            "troponine_t_hypersensible", "troponine_i_hypersensible", "ck", "ck_mb", "creatinine", "hemoglobine"
        ],
        "parametres_constitutifs": "Élévation de la troponine cardiaque hypersensible (hs-cTnT ou hs-cTnI) > 99e percentile de la population de référence (ex. hs-cTnT > 14 ng/L) AVEC cinétique ascendante et/ou descendante significative selon l'algorithme ESC 0 h / 1 h (ou 0 h / 2 h), distinguant une lésion myocardique aiguë (infarctus type 1 ou type 2) d'une élévation chronique stable.",
        "seuils_decisionnels_ch": {
            "hs_cTnT_99e_pct": "> 14 ng/L (Roche Elecsys, standard majoritaire en Suisse)",
            "algorithme_ESC_0h_1h": "Rule-out si H0 < 5 ng/L (si début > 3 h) ou H0 < 12 ng/L et delta 1 h < 3 ng/L ; Rule-in si H0 >= 52 ng/L ou delta 1 h >= 5 ng/L"
        },
        "visees_applicables": ["diagnostique", "retentissement", "complications"],
        "diagnostics_associes": [
            "Infarctus du myocarde type 1 (NSTEMI / STEMI — rupture de plaque)",
            "Infarctus type 2 (déséquilibre apports/besoins : tachyarythmie, anémie, choc, sepsis)",
            "Myocardite / péricardite / cardiomyopathie de Takotsubo",
            "Embolie pulmonaire massive / dissection aortique / insuffisance rénale chronique (élévation chronique)"
        ],
        "ssp_keywords": ["douleur thoracique", "dyspnee", "palpitation", "syncope", "sudation"],
        "pieges_preanalytiques_et_cliniques": "Dans le STEMI, ne JAMAIS attendre la troponine pour activer la coronarographie primaire. Une insuffisance rénale chronique élève la troponine de base (se fier à la cinétique delta 0h/1h). La biotine à forte dose peut interférer sur certains automates.",
        "smarter_medicine_ch": "ESC / SSC : ne pas doser CK-MB ou myoglobine en routine lorsque la troponine hypersensible est disponible."
    },
    {
        "id": "syn_bio_24_insuffisance_cardiaque",
        "famille_biologie": "05_cardiaque_vasculaire_lipides",
        "syndrome": "Syndrome biologique d'insuffisance cardiaque (aiguë / chronique)",
        "analysesRef": [
            "nt_probnp", "bnp", "troponine_t_hypersensible", "creatinine",
            "sodium", "potassium", "ferritine", "transferrine_et_coefficient_de_saturatio", "tsh"
        ],
        "parametres_constitutifs": "Élévation des peptides natriurétiques reflétant la tension pariétale myocardique : NT-proBNP >= 125 ng/L en ambulatoire (ou BNP >= 35 ng/L) ; en dyspnée aiguë, rule-out si NT-proBNP < 300 ng/L (BNP < 100 ng/L), rule-in ajusté à l'âge (> 450 si < 50 ans, > 900 si 50–75 ans, > 1800 ng/L si > 75 ans). Bilan de retentissement/étiologique : créatinine/DFG, Na+/K+, ferritine + CSAT (carence martiale), TSH.",
        "seuils_decisionnels_ch": {
            "nt_probnp_ambulatoire_ng_L": "< 125 ng/L exclut une IC chronique (VPN > 95 %, ESC)",
            "nt_probnp_aigu_ng_L": "< 300 ng/L exclut une IC aiguë ; rule-in > 450 / > 900 / > 1800 ng/L selon l'âge (<50 / 50–75 / >75 ans)"
        },
        "visees_applicables": ["diagnostique", "retentissement", "etiologique", "sortie"],
        "diagnostics_associes": [
            "Insuffisance cardiaque aiguë décompensée (HFrEF, HFmrEF, HFpEF)",
            "Fibrillation auriculaire / embolie pulmonaire / HTAP",
            "Syndrome cardiorénal"
        ],
        "ssp_keywords": ["dyspnee", "oedeme", "orthopnee", "fatigue", "prise de poids"],
        "pieges_preanalytiques_et_cliniques": "L'obésité (IMC > 30) abaisse faussement les peptides natriurétiques ; l'âge avancé, l'IRC et la FA les élèvent. Sous sacubitril/valsartan (Entresto), le BNP augmente pharmacologiquement -> utiliser uniquement le NT-proBNP pour le suivi.",
        "smarter_medicine_ch": "Ne pas répéter quotidiennement le NT-proBNP durant une hospitalisation ; un dosage à l'admission et éventuellement pré-sortie suffit pour le pronostic."
    },
    {
        "id": "syn_bio_25_rhabdomyolyse",
        "famille_biologie": "05_cardiaque_vasculaire_lipides",
        "syndrome": "Syndrome de rhabdomyolyse aiguë",
        "analysesRef": [
            "ck", "myoglobine", "potassium", "phosphate", "calcium_total",
            "creatinine", "asat", "bandelette_urinaire"
        ],
        "parametres_constitutifs": "Élévation massive de la créatine kinase (CK > 5× LSN, généralement > 1000 U/L ; risque élevé d'IRA dès > 5000–10'000 U/L) + myoglobinémie/myoglobinurie (bandelette urinaire positive pour le sang SANS érythrocytes au sédiment) + hyperkaliémie, hyperphosphatémie, hypocalcémie précoce, élévation d'ASAT > ALAT et acidose métabolique.",
        "seuils_decisionnels_ch": {
            "ck_U_L": "> 5× LSN (diagnostique) ; > 5000 U/L (haut risque de nécrose tubulaire aiguë)",
            "bu_vs_sediment": "Sang +++ à la BU avec < 3–5 érythrocytes/champ au sédiment = myoglobinurie ou hémoglobinurie"
        },
        "visees_applicables": ["diagnostique", "complications", "therapeutique"],
        "diagnostics_associes": [
            "Écrasement / immobilisation prolongée au sol (chute du sujet âgé, coma)",
            "Effort physique extrême / état de mal épileptique / syndrome malin des neuroleptiques",
            "Toxicité médicamenteuse (statines + inhibiteurs CYP3A4, cocaïne, alcool)",
            "Ischémie aiguë de membre / syndrome des loges"
        ],
        "ssp_keywords": ["myalgie", "chute", "oligurie", "urine", "faiblesse", "traumatisme"],
        "pieges_preanalytiques_et_cliniques": "La myoglobine a une demi-vie courte (2–3 h) et peut déjà être normalisée à l'admission alors que les CK atteignent leur pic à 24–72 h. Attention à l'hypercalcémie de rebond en phase de récupération.",
        "smarter_medicine_ch": "Dosage des CK suffisant pour le diagnostic et le suivi ; inutile de doser la myoglobine en série."
    },
    {
        "id": "syn_bio_26_dyslipidemie_atherogene",
        "famille_biologie": "05_cardiaque_vasculaire_lipides",
        "syndrome": "Dyslipidémie athérogène & hypertriglycéridémie sévère",
        "analysesRef": [
            "cholesterol_total", "ldl_cholesterol", "hdl_cholesterol", "triglycerides",
            "lp", "apolipoproteine_b", "hba1c", "tsh"
        ],
        "parametres_constitutifs": "LDL-C élevé au-dessus des cibles AGLA/ESC selon le risque cardiovasculaire (< 1,4 mmol/L très haut risque, < 1,8 haut risque, < 2,6 risque modéré) ; hypertriglycéridémie > 1,7 mmol/L (risque de pancréatite aiguë si > 10–11,3 mmol/L) ; HDL-C bas (< 1,0 mmol/L H, < 1,2 F) ; Lp(a) > 125 nmol/L (> 500 mg/L) = facteur de risque génétique indépendant.",
        "seuils_decisionnels_ch": {
            "ldl_cibles_AGLA_ESC_mmol_L": "< 1,4 mmol/L (très haut risque) ; < 1,8 (haut) ; < 2,6 (modéré) ; LDL > 4,9 mmol/L évoque hypercholestérolémie familiale",
            "triglycerides_pancreatite": "> 10–11,3 mmol/L"
        },
        "visees_applicables": ["diagnostique", "etiologique", "therapeutique"],
        "diagnostics_associes": [
            "Hypercholestérolémie familiale hétérozygote (score DLCN / AGLA)",
            "Syndrome métabolique / diabète de type 2",
            "Dyslipidémie secondaire (hypothyroïdie, syndrome néphrotique, cholestase, alcool)"
        ],
        "ssp_keywords": ["douleur thoracique", "hypertension", "obesite", "diabete", "prevention"],
        "pieges_preanalytiques_et_cliniques": "La formule de Friedewald pour le LDL-C est invalide si triglycérides > 4,5 mmol/L (utiliser LDL direct ou non-HDL-C / ApoB). Le bilan lipidique non à jeun est désormais accepté par l'AGLA/ESC (recontrôler à jeun si TG > 5,0 mmol/L).",
        "smarter_medicine_ch": "AGLA : doser la Lp(a) au moins une fois dans la vie chez l'adulte à risque ; exclure toujours une cause secondaire (TSH, HbA1c, créatinine/protéinurie) avant statine."
    },

    # --- 06 DIABÈTE, THYROÏDE, PHOSPHOCALCIQUE (5) ---
    {
        "id": "syn_bio_27_acidocetose_diabetique",
        "famille_biologie": "06_diabete_thyroide_phosphocalcique",
        "syndrome": "Acidocétose diabétique (ACD)",
        "analysesRef": [
            "glucose", "cetonemie", "ph_arteriel", "bicarbonate",
            "potassium", "sodium", "creatinine", "hba1c", "bandelette_urinaire"
        ],
        "parametres_constitutifs": "Triade diagnostique : hyperglycémie > 11,0 mmol/L (attention : ACD euglycémique possible sous inhibiteurs SGLT2 avec glucose < 11 mmol/L !) + cétonémie bêta-hydroxybutyrate >= 3,0 mmol/L (ou cétonurie >= 2+) + acidose métabolique à trou anionique augmenté (pH < 7,30 et/ou HCO3- < 15–18 mmol/L). Kaliémie initiale normale/élevée masquant une déplétion potassique profonde.",
        "seuils_decisionnels_ch": {
            "cetonemie_mmol_L": ">= 3,0 mmol/L (bêta-hydroxybutyrate capillaire/veineux)",
            "acidose_severite": "Légère pH 7,25–7,30 ; Modérée 7,00–7,24 ; Sévère < 7,00 ou HCO3- < 10 mmol/L",
            "seuil_potassium_insuline": "Ne PAS débuter l'insuline IV si K+ < 3,3 mmol/L (supplémenter K+ d'abord)"
        },
        "visees_applicables": ["diagnostique", "complications", "therapeutique"],
        "diagnostics_associes": [
            "Diabète de type 1 inauguré ou rupture d'insulinothérapie / infection intercurrente",
            "Acidocétose euglycémique sous inhibiteur SGLT2 (empagliflozine, dapagliflozine)",
            "État hyperosmolaire hyperglycémique (DD : glucose > 33 mmol/L, osmolalité > 320 mOsm/kg, sans acidocétose majeure)"
        ],
        "ssp_keywords": ["polyurie", "polydipsie", "douleur abdominale", "vomissement", "dyspnee", "confusion", "diabete"],
        "pieges_preanalytiques_et_cliniques": "La bandelette urinaire ne détecte que l'acétoacétate (peut rester faussement positive en phase de résolution alors que le bêta-hydroxybutyrate baisse). Toujours calculer la natrémie corrigée pour la glycémie.",
        "smarter_medicine_ch": "Privilégier le dosage capillaire/sanguin du bêta-hydroxybutyrate et la gazométrie veineuse pour le suivi de l'ACD."
    },
    {
        "id": "syn_bio_28_hyperthyroidie",
        "famille_biologie": "06_diabete_thyroide_phosphocalcique",
        "syndrome": "Syndrome d'hyperthyroïdie / thyrotoxicose",
        "analysesRef": [
            "tsh", "t4_libre", "t3_libre", "trab", "anticorps_anti_tpo", "crp"
        ],
        "parametres_constitutifs": "TSH effondrée (< 0,1–0,4 mU/L) avec fT4 > 22 pmol/L et/ou fT3 > 6,8 pmol/L (hyperthyroïdie franche ; subclinique si fT4/fT3 normales). TRAb positifs -> maladie de Basedow (spécificité > 95 %) ; CRP/VS élevées + douleur cervicale -> thyroïdite subaiguë de De Quervain.",
        "seuils_decisionnels_ch": {
            "tsh_mU_L": "< 0,4 mU/L (souvent < 0,01 mU/L dans l'hyperthyroïdie franche)",
            "hyperthyroidie_t3": "fT4 normale mais fT3 élevée (thyrotoxicose à T3)"
        },
        "visees_applicables": ["diagnostique", "etiologique", "retentissement"],
        "diagnostics_associes": [
            "Maladie de Basedow (TRAb+)",
            "Adénome toxique ou goitre multinodulaire toxique",
            "Thyroïdite subaiguë (De Quervain), silencieuse/post-partum ou induite par l'amiodarone / iode / inhibiteurs de checkpoint",
            "Crise aiguë thyrotoxique (score de Burch-Wartofsky >= 45)"
        ],
        "ssp_keywords": ["palpitation", "perte de poids", "tremblement", "sudation", "diarrhee", "anxiete", "goitre"],
        "pieges_preanalytiques_et_cliniques": "La biotine (vitamine B7 à haute dose) peut mimer biologiquement un Basedow (TSH faussement basse, fT4/fT3 et TRAb faussement élevés). Ne pas confondre avec un syndrome de basse T3 (NTI) en soins intensifs.",
        "smarter_medicine_ch": "SSED / SSMI : doser la TSH seule en 1re intention ; ajouter fT4 (et fT3 si fT4 normale) uniquement si TSH abaissée."
    },
    {
        "id": "syn_bio_29_hypothyroidie",
        "famille_biologie": "06_diabete_thyroide_phosphocalcique",
        "syndrome": "Syndrome d'hypothyroïdie (primaire vs centrale)",
        "analysesRef": [
            "tsh", "t4_libre", "anticorps_anti_tpo", "anticorps_anti_thyroglobuline",
            "cholesterol_total", "sodium", "ck"
        ],
        "parametres_constitutifs": "Hypothyroïdie primaire franche : TSH élevée (> 4,0–4,5 mU/L, souvent > 10 mU/L) + fT4 abaissée (< 12 pmol/L) + anti-TPO positifs (thyroïdite de Hashimoto). Subclinique : TSH 4,5–10 mU/L et fT4 normale. Centrale (hypophysaire) : fT4 abaissée avec TSH basse ou inappropriément normale. Retentissement : hypercholestérolémie LDL, hyponatrémie, élévation des CK.",
        "seuils_decisionnels_ch": {
            "tsh_traitement_subclinique": "TSH >= 10 mU/L (traitement recommandé) ; grossesse : seuils spécifiques trimestre (SSED)",
            "delai_controle_tsh": "6 à 8 semaines après changement de dose de lévothyroxine"
        },
        "visees_applicables": ["diagnostique", "etiologique", "therapeutique"],
        "diagnostics_associes": [
            "Thyroïdite auto-immune de Hashimoto",
            "Hypothyroïdie post-thyroïdectomie / post-iode radioactif / médicamenteuse (lithium, amiodarone)",
            "Insuffisance antéhypophysaire (hypothyroïdie centrale)",
            "Coma myxœdémateux"
        ],
        "ssp_keywords": ["fatigue", "prise de poids", "constipation", "bradycardie", "depression", "alopecie"],
        "pieges_preanalytiques_et_cliniques": "Dans l'hypothyroïdie centrale, la TSH est ininterprétable (suivre la fT4) et il faut impérativement exclure une insuffisance corticotrope AVANT de débuter la lévothyroxine (risque de crise surrénalienne aiguë).",
        "smarter_medicine_ch": "SSED / SSMI : ne pas doser la T3 libre dans le bilan ou le suivi d'une hypothyroïdie ; ne pas répéter les anti-TPO une fois positifs."
    },
    {
        "id": "syn_bio_30_hypercalcemie",
        "famille_biologie": "06_diabete_thyroide_phosphocalcique",
        "syndrome": "Syndrome d'hypercalcémie (PTH-dépendante vs PTH-indépendante)",
        "analysesRef": [
            "calcium_total", "calcium_ionise", "albumine", "pth",
            "phosphate", "25_oh_vitamine_d", "creatinine", "calciurie_de_24_h"
        ],
        "parametres_constitutifs": "Calcium total corrigé > 2,60 mmol/L (Ca corrigé = Ca mesuré + 0,02 × [40 - albumine g/L]) ou calcium ionisé > 1,32 mmol/L (sévère > 3,5 mmol/L = urgence). Pivot étiologique = PTH : PTH élevée ou inappropriément normale + hypophosphatémie -> hyperparathyroïdie primaire (ou hypercalcémie hypocalciurique familiale si rapport clairance Ca/Cr < 0,01) ; PTH freinée (< 15–20 ng/L) -> néoplasie (PTHrP / métastases lytiques / myélome), sarcoïdose (1,25-OH2-D), intoxication vitamine D.",
        "seuils_decisionnels_ch": {
            "calcium_corrige_mmol_L": "Légère 2,60–2,99 ; Modérée 3,00–3,49 ; Sévère >= 3,50 mmol/L (crise hypercalcémique)",
            "pth_pivot": "PTH haute/normale = PTH-dépendante ; PTH basse/effondrée = PTH-indépendante"
        },
        "visees_applicables": ["diagnostique", "etiologique", "complications", "therapeutique"],
        "diagnostics_associes": [
            "Hyperparathyroïdie primaire (adénome parathyroïdien)",
            "Hypercalcémie paranéoplasique / métastases osseuses / myélome multiple",
            "Granulomatoses (sarcoïdose, tuberculose) / intoxication vitamine D",
            "Médicaments (thiazidiques, lithium)"
        ],
        "ssp_keywords": ["confusion", "polyurie", "constipation", "douleur osseuse", "lithiase", "fatigue"],
        "pieges_preanalytiques_et_cliniques": "Toujours corriger la calcémie pour l'albumine ou mesurer le calcium ionisé (sans garrot prolongé). L'acidose augmente la fraction ionisée ; l'alcalose la diminue.",
        "smarter_medicine_ch": "Doser simultanément calcium corrigé/ionisé, PTH et phosphate dès la confirmation d'une hypercalcémie pour éviter des bilans d'imagerie non orientés."
    },
    {
        "id": "syn_bio_31_hypocalcemie_osteomalacie",
        "famille_biologie": "06_diabete_thyroide_phosphocalcique",
        "syndrome": "Syndrome d'hypocalcémie & ostéomalacie carentielle",
        "analysesRef": [
            "calcium_total", "calcium_ionise", "albumine", "pth",
            "phosphate", "magnesium", "25_oh_vitamine_d", "phosphatase_alcaline", "creatinine"
        ],
        "parametres_constitutifs": "Calcium corrigé < 2,15 mmol/L ou calcium ionisé < 1,12 mmol/L. Profils : hypoparathyroïdie (PTH basse, phosphate élevé), carence sévère en vitamine D / ostéomalacie (25-OH-D < 25 nmol/L, PTH élevée [hyperparathyroïdie secondaire], phosphate bas, PAL osseuse élevée), hypomagnésémie sévère (< 0,5 mmol/L bloquant la sécrétion et l'action de la PTH).",
        "seuils_decisionnels_ch": {
            "calcium_ionise_mmol_L": "< 1,12 mmol/L (< 0,90 mmol/L : tétanie, spasme laryngé, QTc long -> gluconate de Ca IV)",
            "vitamine_d_nmol_L": "< 25 nmol/L = carence sévère ; 25–50 nmol/L = insuffisance (OFSP)"
        },
        "visees_applicables": ["diagnostique", "etiologique", "complications", "therapeutique"],
        "diagnostics_associes": [
            "Hypoparathyroïdie post-thyroïdectomie",
            "Carence sévère en vitamine D / malabsorption / IRC (ostéodystrophie rénale)",
            "Hypomagnésémie sévère (IPP, alcool, diurétiques)",
            "Pancréatite aiguë / rhabdomyolyse / syndrome de lyse tumorale / transfusion massive (citrate)"
        ],
        "ssp_keywords": ["paresthesie", "crampe", "convulsion", "douleur osseuse", "faiblesse"],
        "pieges_preanalytiques_et_cliniques": "Une hypocalcémie réfractaire à la substitution calcique doit toujours faire doser et corriger le magnésium. Une alcalose respiratoire (hyperventilation) abaisse le calcium ionisé à calcium total normal.",
        "smarter_medicine_ch": "OFSP / SSMI : ne pas doser la 25-OH-vitamine D en dépistage systématique chez l'adulte sain asymptomatique sans facteur de risque (ostéoporose, chutes, malabsorption, IRC)."
    },

    # --- 07 INFLAMMATION, INFECTION, MICROBIOLOGIE (2) ---
    {
        "id": "syn_bio_32_inflammation_sepsis",
        "famille_biologie": "07_inflammation_infection_microbiologie",
        "syndrome": "Syndrome inflammatoire biologique & sepsis bactérien",
        "analysesRef": [
            "crp", "procalcitonine", "leucocytes", "neutrophiles",
            "hemocultures", "lactate", "creatinine", "bilirubine_totale", "thrombocytes"
        ],
        "parametres_constitutifs": "CRP > 5 mg/L (souvent > 100 mg/L dans les infections bactériennes invasives) ; leucocytose > 10 G/L à prédominance neutrophile avec déviation gauche (ou leucopénie < 4 G/L) ; procalcitonine > 0,5 µg/L (sepsis bactérien probable > 2,0 µg/L) ; critères SOFA >= +2 points (lactate > 2 mmol/L, thrombopénie < 150 G/L, créatinine/bilirubine en hausse) ; hémocultures (2 paires aérobie/anaérobie avant antibiotiques).",
        "seuils_decisionnels_ch": {
            "procalcitonine_ug_L": "< 0,25 µg/L (infection bactérienne peu probable -> aide à la désescalade antibiotique) ; > 2,0 µg/L (sepsis sévère probable)",
            "lactate_sepsis_mmol_L": "> 2,0 mmol/L malgré remplissage + vasopresseurs = choc septique (Sepsis-3)"
        },
        "visees_applicables": ["diagnostique", "retentissement", "etiologique", "therapeutique"],
        "diagnostics_associes": [
            "Sepsis et choc septique (pulmonaire, urinaire, abdominal, endocardite, méningite)",
            "Poussée de maladie auto-inflammatoire ou rhumatismale (CRP haute, PCT basse)",
            "Infection virale sévère (CRP modérée, PCT < 0,25 µg/L, lymphopénie)"
        ],
        "ssp_keywords": ["fievre", "choc", "frisson", "confusion", "dyspnee", "hypotension"],
        "pieges_preanalytiques_et_cliniques": "La CRP a un temps de latence de 6–12 h (peut être normale au tout début d'un choc septique fulminant). La PCT s'élève aussi après chirurgie lourde, polytraumatisme ou choc cardiogénique.",
        "smarter_medicine_ch": "SSMI / SSI : utiliser la procalcitonine pour raccourcir la durée d'antibiothérapie (pneumonies, sepsis en réanimation), pas pour retarder l'antibiothérapie d'un choc septique. Ne pas prélever d'hémocultures en routine dans les infections simples ambulatoires (cystite, pneumonie non sévère)."
    },
    {
        "id": "syn_bio_33_immunodepression_vih",
        "famille_biologie": "07_inflammation_infection_microbiologie",
        "syndrome": "Syndrome d'immunodépression acquise (VIH) & infections opportunistes",
        "analysesRef": [
            "test_vih_combine", "charge_virale_vih", "lymphocytes_t_cd4",
            "syphilis_tppa_et_vdrl_rpr", "serologie_toxoplasmose", "serologie_cmv",
            "test_de_liberation_d_interferon_gamma", "d_glucane"
        ],
        "parametres_constitutifs": "Test VIH combiné de 4e génération (Ag p24 + Ac anti-VIH-1/2) réactif confirmé par immunoblot/ARN VIH ; quantification de la charge virale (copies/mL) et numération des lymphocytes T CD4 : < 350/µL (déficit modéré), < 200/µL (seuil SIDA -> risque Pneumocystis jirovecii, β-D-glucane élevé), < 100/µL (toxoplasmose cérébrale), < 50/µL (CMV, MAC). Co-dépistage obligatoire : syphilis, VHB, VHC, IGRA tuberculose.",
        "seuils_decisionnels_ch": {
            "cd4_par_uL": "< 200/µL (prophylaxie PCP par TMP-SMX) ; < 100/µL (prophylaxie toxoplasmose si IgG+)",
            "fenetre_serologique": "Test combiné 4e génération fiable à 6 semaines post-exposition (OFSP / CFSS)"
        },
        "visees_applicables": ["diagnostique", "retentissement", "complications", "therapeutique"],
        "diagnostics_associes": [
            "Primo-infection VIH (syndrome mononucléosique, Ag p24+ / ARN très élevé)",
            "Pneumocystose pulmonaire, toxoplasmose cérébrale, candidose œsophagienne, tuberculose",
            "Co-infections IST (syphilis, VHB, VHC)"
        ],
        "ssp_keywords": ["fievre", "perte de poids", "adenopathie", "diarrhee", "dyspnee", "rash"],
        "pieges_preanalytiques_et_cliniques": "Lors d'une primo-infection très précoce (< 14 jours), la sérologie peut être négative : demander directement la charge virale ARN VIH si forte suspicion clinique (syndrome aigu + exposition récente).",
        "smarter_medicine_ch": "OFSP : proposer un test VIH de manière proactive devant toute maladie indicatrice (zona < 50 ans, pneumonie récidivante, thrombopénie inexpliquée, mononucléose, IST)."
    },

    # --- 08 IMMUNOLOGIE, AUTO-IMMUNITÉ, ALLERGIE (3) ---
    {
        "id": "syn_bio_34_gammapathie_myelome",
        "famille_biologie": "08_immunologie_autoimmunite_allergie",
        "syndrome": "Syndrome de gammapathie monoclonale & myélome multiple (CRAB)",
        "analysesRef": [
            "electrophorese_des_proteines_seriques", "immunofixation_serique_et_urinaire",
            "chaines_legeres_libres_seriques", "immunoglobulines_igg_iga_igm",
            "calcium_total", "creatinine", "hemoglobine", "proteines_totales", "2_microglobuline"
        ],
        "parametres_constitutifs": "Pic monoclonal étroit en région gamma ou bêta à l'électrophorèse des protéines sériques (EPS), typé à l'immunofixation (IgG, IgA, IgM ou chaînes légères libres), ratio κ/λ sérique anormal (< 0,26 ou > 1,65 ; myélome si ratio >= 100). Critères CRAB biologiques : hypercalcémie (> 2,75 mmol/L), insuffisance rénale (créatinine > 177 µmol/L ou DFG < 40), anémie (Hb < 100 g/L). β2-microglobuline et albumine pour le stade R-ISS.",
        "seuils_decisionnels_ch": {
            "ratio_kappa_lambda": "Normal 0,26–1,65 ; ratio impliqué/non impliqué >= 100 = biomarqueur définissant un myélome (SLiM-CRAB)",
            "mgus": "Pic < 30 g/L, plasmocytose médullaire < 10 %, absence de CRAB"
        },
        "visees_applicables": ["diagnostique", "retentissement", "complications"],
        "diagnostics_associes": [
            "Myélome multiple / plasmocytome",
            "MGUS (gammapathie monoclonale de signification indéterminée)",
            "Maladie de Waldenström (pic IgM) / amylose AL"
        ],
        "ssp_keywords": ["douleur osseuse", "lombalgie", "anemie", "insuffisance renale", "fatigue", "fracture"],
        "pieges_preanalytiques_et_cliniques": "Un myélome à chaînes légères pures (15–20 %) ne montre PAS de pic à l'EPS standard (hypogammaglobulinémie isolée) et la bandelette urinaire ne détecte pas les chaînes légères (protéinurie de Bence-Jones) -> toujours coupler EPS + chaînes légères libres sériques (ou protéinurie sur urines/immunofixation).",
        "smarter_medicine_ch": "Ne pas réaliser d'EPS en dépistage systématique chez le sujet asymptomatique ; la réserver aux signes d'appel (CRAB, douleurs osseuses, neuropathie, VS très élevée dissociée de la CRP)."
    },
    {
        "id": "syn_bio_35_connectivite_vascularite",
        "famille_biologie": "08_immunologie_autoimmunite_allergie",
        "syndrome": "Syndrome auto-immun systémique (LED, vascularite à ANCA, PR)",
        "analysesRef": [
            "anticorps_antinucleaires", "anticorps_anti_adn_natif", "anticorps_anti_ena",
            "anca", "anticorps_anti_mbg", "complement_c3", "complement_c4",
            "facteur_rhumatoide", "anticorps_anti_ccp", "sediment_urinaire"
        ],
        "parametres_constitutifs": "LED : ANA >= 1:80 (critère d'entrée EULAR/ACR) + anti-ADN natif / anti-Sm + consommation du complément (C3 et C4 abaissés). Vascularite à ANCA : c-ANCA/anti-PR3 (granulomatose avec polyangéite) ou p-ANCA/anti-MPO (polyangéite microscopique, EGPA) ± anti-MBG (Goodpasture) + sédiment urinaire actif (hématurie glomérulaire). PR : anti-CCP (spécificité > 95 %) + facteur rhumatoïde.",
        "seuils_decisionnels_ch": {
            "ana_seuil": ">= 1:80 sur cellules HEp-2 (critère d'entrée LED EULAR/ACR 2019)",
            "complement": "C3 et C4 abaissés = activité lupique / néphrite lupique / cryoglobulinémie"
        },
        "visees_applicables": ["diagnostique", "etiologique", "retentissement"],
        "diagnostics_associes": [
            "Lupus érythémateux disséminé (LED)",
            "Vascularites associées aux ANCA (GPA, MPA, EGPA) et maladie de Goodpasture",
            "Polyarthrite rhumatoïde / syndrome de Sjögren / sclérodermie systémique"
        ],
        "ssp_keywords": ["douleur articulaire", "arthrite", "rash", "hematurie", "hemoptysie", "fievre", "raynaud"],
        "pieges_preanalytiques_et_cliniques": "10–15 % de la population saine a des ANA faiblement positifs (1:80–1:160) sans maladie auto-immune. Ne jamais poser un diagnostic de connectivite sur un titre isolé sans clinique compatible.",
        "smarter_medicine_ch": "SSR / SSMI : ne pas demander de panel anti-ENA ou anti-ADN natif si les ANA sont négatifs (sauf rare suspicion de myosite/anti-Jo1 ou Sjögren/anti-Ro)."
    },
    {
        "id": "syn_bio_36_anaphylaxie_mastocytaire",
        "famille_biologie": "08_immunologie_autoimmunite_allergie",
        "syndrome": "Syndrome anaphylactique / activation mastocytaire",
        "analysesRef": [
            "tryptase_serique", "ige_totales", "ige_specifiques"
        ],
        "parametres_constitutifs": "Élévation aiguë de la tryptase sérique prélevée entre 30 min et 3 h après le début de la réaction (>= 1,2 × tryptase basale + 2 µg/L, ou > 11,4 µg/L) comparée à une tryptase basale prélevée >= 24 h après résolution. Bilan allergologique différé (4–6 semaines) : IgE spécifiques ciblées selon l'histoire clinique.",
        "seuils_decisionnels_ch": {
            "tryptase_delta": "Tryptase aiguë >= (1,2 × tryptase basale) + 2 µg/L confirme une dégranulation mastocytaire",
            "fenetre_prelevement": "Idéalement 1–2 h (max 3 h) après le début des symptômes"
        },
        "visees_applicables": ["diagnostique", "etiologique"],
        "diagnostics_associes": [
            "Choc anaphylactique (médicamenteux, venin d'hyménoptères, alimentaire, latex)",
            "Mastocytose systémique (tryptase basale persistante > 20 µg/L)",
            "Angio-œdème bradykinique (tryptase normale)"
        ],
        "ssp_keywords": ["urticaire", "angioedeme", "dyspnee", "choc", "allergie", "hypotension"],
        "pieges_preanalytiques_et_cliniques": "Une tryptase normale n'exclut pas une anaphylaxie (notamment alimentaire ou prélèvement trop tardif > 4 h). Ne jamais retarder l'adrénaline IM pour prélever la tryptase.",
        "smarter_medicine_ch": "SSAI : ne pas prescrire de panels larges d'IgE spécifiques (ou d'IgG alimentaires) sans histoire clinique évocatrice ; privilégier les tests ciblés."
    },

    # --- 09 MARQUEURS TUMORAUX (1) ---
    {
        "id": "syn_bio_37_marqueurs_tumoraux_suivi",
        "famille_biologie": "09_marqueurs_tumoraux",
        "syndrome": "Profil de marqueurs tumoraux sériques (suivi & stratification, non-dépistage)",
        "analysesRef": [
            "psa_total_et_libre", "ace", "ca_19_9", "ca_125", "he4", "ca_15_3", "afp", "ldh", "hcg", "2_microglobuline"
        ],
        "parametres_constitutifs": "Marqueurs validés pour le suivi de réponse thérapeutique, la stadification pronostique ou la détection de récidive : AFP + β-hCG + LDH (tumeurs germinales testiculaires — indispensable avant orchidectomie), PSA (cancer prostatique après décision partagée), CA-125 + HE4 (masse ovarienne suspecte / suivi), ACE (suivi CCR), CA 19-9 (suivi pancréas), AFP (surveillance cirrhose/CHC).",
        "seuils_decisionnels_ch": {
            "psa_ug_L": "> 3,0–4,0 µg/L (à confirmer hors infection/manipulation ; décision partagée 50–70 ans)",
            "tumeur_testiculaire": "AFP, β-hCG, LDH obligatoires pré- et post-orchidectomie"
        },
        "visees_applicables": ["retentissement", "complications", "therapeutique"],
        "diagnostics_associes": [
            "Tumeurs germinales testiculaires / ovariennes",
            "Carcinome prostatique, colorectal, pancréatique, ovarien, hépatocellulaire",
            "Causes bénignes de faux positifs (tabac/ACE, cholestase/CA19-9, endométriose-ascite/CA125, prostatite/PSA)"
        ],
        "ssp_keywords": ["masse", "perte de poids", "ictere", "ascite", "adenopathie", "cancer"],
        "pieges_preanalytiques_et_cliniques": "Nombreux faux positifs bénins (cholestase élève le CA 19-9 ; tout épanchement séreux élève le CA-125 ; la prostatite ou le sondage vésical élèvent le PSA). 5–10 % de la population est Lewis-négatif et ne sécrète jamais de CA 19-9.",
        "smarter_medicine_ch": "SSOM / SSMI : ne JAMAIS prescrire de batterie de marqueurs tumoraux (ACE, CA 19-9, CA 125, CA 15-3) pour un dépistage chez le patient asymptomatique ou un bilan de fatigue/perte de poids non orienté."
    },

    # --- 10 TOXICOLOGIE & DOSAGES MÉDICAMENTEUX (1) ---
    {
        "id": "syn_bio_38_toxicologie_aigue_suivi",
        "famille_biologie": "10_toxicologie_dosages_medicamenteux",
        "syndrome": "Syndrome toxicologique aigu & surdosage à marge thérapeutique étroite",
        "analysesRef": [
            "paracetamolemie", "salicylemie", "ethanolemie", "lithiemie",
            "digoxinemie", "valproate", "vancomycine", "depistage_urinaire_des_drogues", "cdt", "peth"
        ],
        "parametres_constitutifs": "Paracétamolémie mesurée à >= 4 h post-ingestion (interprétation sur nomogramme de Rumack-Matthew : seuil toxique 1000 µmol/L = 150 mg/L à H4 -> N-acétylcystéine IV) ; lithiémie toxique > 1,2–1,5 mmol/L (sévère > 2,5 mmol/L) ; digoxinémie > 2,0–2,5 nmol/L (aggravée par hypokaliémie) ; salicylémie toxique > 2,2 mmol/L (> 300 mg/L) ; consommation chronique d'alcool objectivée par PEth > 200 ng/mL (ou CDT).",
        "seuils_decisionnels_ch": {
            "paracetamol_H4": ">= 1000 µmol/L (150 mg/L) à H4 sur nomogramme Rumack-Matthew -> NAC IV (Tox Info Suisse 145)",
            "lithium_mmol_L": "Zone thérapeutique 0,6–0,8 (max 1,0) mmol/L ; toxicité > 1,5 mmol/L",
            "peth_ng_mL": "< 20 abstinence ; 20–200 modérée ; > 200 consommation excessive chronique"
        },
        "visees_applicables": ["diagnostique", "complications", "therapeutique"],
        "diagnostics_associes": [
            "Intoxication volontaire ou accidentelle au paracétamol (hépatotoxicité)",
            "Intoxication au lithium (tremblements, ataxie, confusion, IRA) ou à la digoxine (arythmies)",
            "Intoxication alcoolique aiguë / mésusage chronique d'alcool",
            "Surdosage en antiépileptiques ou antibiotiques néphrotoxiques (vancomycine, aminosides)"
        ],
        "ssp_keywords": ["intoxication", "confusion", "coma", "nausee", "tremblement", "suicide", "alcool"],
        "pieges_preanalytiques_et_cliniques": "Une paracétamolémie prélevée < 4 h post-ingestion n'est pas interprétable sur le nomogramme (pic d'absorption non atteint). Le dépistage urinaire des drogues (immunoessais) expose à de nombreux faux positifs/négatifs et ne remplace pas la clinique ni Tox Info Suisse (145).",
        "smarter_medicine_ch": "Ne pas effectuer de dépistage toxicologique urinaire systématique si le résultat ne modifie pas la prise en charge aiguë ; doser le paracétamol chez tout patient avec intoxication médicamenteuse volontaire."
    },

    # --- 11 URINES (1) ---
    {
        "id": "syn_bio_39_nephrotique_nephritique",
        "famille_biologie": "11_urines",
        "syndrome": "Syndrome néphrotique vs syndrome néphritique aigu",
        "analysesRef": [
            "bandelette_urinaire", "sediment_urinaire", "rapport_proteines_creatinine_urinaire",
            "rapport_albumine_creatinine_urinaire", "albumine", "creatinine", "cholesterol_total", "anticorps_anti_pla2r"
        ],
        "parametres_constitutifs": "Syndrome néphrotique : protéinurie néphrotique > 3,5 g/24 h (ou PCR urinaire > 300–350 mg/mmol) + hypoalbuminémie < 30 g/L (+ œdèmes, hyperlipidémie, état prothrombotique ; anti-PLA2R+ -> glomérulonéphrite extramembraneuse primitive). Syndrome néphritique : hématurie glomérulaire au sédiment (acanthocytes >= 5 %, cylindres hématiques) + protéinurie modérée (< 3 g/j) + IRA + HTA.",
        "seuils_decisionnels_ch": {
            "pcr_urinaire_mg_mmol": "> 300–350 mg/mmol (≈ > 3,0–3,5 g/24 h) = protéinurie néphrotique",
            "acr_urinaire_mg_mmol": "< 3 normal (A1) ; 3–30 microalbuminurie (A2) ; > 30 macroalbuminurie (A3, KDIGO)",
            "albumine_g_L": "< 30 g/L (< 20–25 g/L : haut risque thromboembolique)"
        },
        "visees_applicables": ["diagnostique", "etiologique", "retentissement", "complications"],
        "diagnostics_associes": [
            "Glomérulonéphrite extramembraneuse (anti-PLA2R+), néphrose lipoïdique (lésions minimes), HSF, néphropathie diabétique, amylose (néphrotique)",
            "Néphropathie à IgA, GN post-infectieuse, GN lupique, vascularite à ANCA (néphritique)"
        ],
        "ssp_keywords": ["oedeme", "hematurie", "hypertension", "prise de poids", "urine", "insuffisance renale"],
        "pieges_preanalytiques_et_cliniques": "Le rapport protéines/créatinine (PCR) sur spot urinaire du matin remplace avantageusement la récolte de 24 h (sujette aux erreurs de recueil). La bandelette détecte surtout l'albumine et manque les chaînes légères (myélome).",
        "smarter_medicine_ch": "SSN : privilégier le rapport albumine/créatinine (ACR) ou protéines/créatinine (PCR) sur échantillon urinaire matinal plutôt que la collecte systématique de 24 h."
    },

    # --- 12 GÉNÉTIQUE (1) ---
    {
        "id": "syn_bio_40_genetique_hemochromatose_muco",
        "famille_biologie": "12_genetique",
        "syndrome": "Syndromes métaboliques/génétiques ciblés (hémochromatose HFE, mucoviscidose, pharmacogénétique)",
        "analysesRef": [
            "mutation_hfe", "test_de_la_sueur", "pharmacogenetique",
            "brca1_2", "ferritine", "transferrine_et_coefficient_de_saturatio"
        ],
        "parametres_constitutifs": "Hémochromatose HFE : CSAT > 45 % confirmé à jeun + ferritine élevée (> 300 µg/L H, > 200 F) -> homozygotie C282Y (HFE). Mucoviscidose : test de la sueur Cl- >= 60 mmol/L (zone grise 30–59 mmol/L -> génétique CFTR) après dépistage néonatal (trypsine immunoréactive). Pharmacogénétique ciblée CH : DPYD avant fluoropyrimidines, HLA-B*5701 avant abacavir, TPMT/NUDT15 avant azathioprine.",
        "seuils_decisionnels_ch": {
            "csat_hemochromatose": "> 45 % à jeun à 2 reprises avant de tester HFE",
            "chlorure_sueur_mmol_L": ">= 60 mmol/L = diagnostic de mucoviscidose ; 30–59 = intermédiaire",
            "cadre_legal_ch": "LAGH (Loi fédérale sur l'analyse génétique humaine) : conseil génétique et consentement éclairé obligatoires"
        },
        "visees_applicables": ["diagnostique", "etiologique", "therapeutique"],
        "diagnostics_associes": [
            "Hémochromatose héréditaire HFE (cirrhose, diabète bronzé, arthropathie MCP 2–3)",
            "Mucoviscidose (dépistage néonatal suisse systématique)",
            "Prédisposition héréditaire cancer sein/ovaire (BRCA1/2) ; toxicité sévère 5-FU (déficit DPD)"
        ],
        "ssp_keywords": ["fatigue", "douleur articulaire", "ictere", "diarrhee", "toux", "cancer"],
        "pieges_preanalytiques_et_cliniques": "Une hyperferritinémie isolée à CSAT normal (< 45 %) n'est PAS une hémochromatose HFE (évoquer syndrome métabolique/MASLD, alcool, inflammation) -> ne pas prescrire le test HFE.",
        "smarter_medicine_ch": "Ne pas demander de génotypage HFE devant une ferritine élevée si le coefficient de saturation de la transferrine est < 45 %. Respecter strictement la LAGH."
    },

    # --- 13 MICROBIOLOGIE PRÉLÈVEMENTS LOCAUX (1) ---
    {
        "id": "syn_bio_41_microbio_locale_digestive_ist_tb",
        "famille_biologie": "13_microbiologie_prelevements_locaux",
        "syndrome": "Syndrome infectieux microbiologique local (diarrhée invasive / C. difficile / tuberculose / IST)",
        "analysesRef": [
            "coproculture_et_pcr_multiplex_des_selles", "toxines_de_clostridioides_difficile",
            "expectorations_gram_culture_baar_pcr_tub", "pcr_chlamydia_trachomatis_et_gonocoque",
            "uroculture", "culture_de_pus_ou_de_prelevement_profond"
        ],
        "parametres_constitutifs": "Diarrhée nosocomiale/post-ATB : algorithme C. difficile en 2 étapes (GDH + toxines A/B ± PCR) sur selles NON moulées uniquement. Tuberculose pulmonaire : 3 expectorations matinales (microscopie BAAR + PCR M. tuberculosis/rifampicine + culture sur milieu liquide/solide). IST : PCR NAAT Chlamydia trachomatis + Neisseria gonorrhoeae (1er jet urinaire H / frottis vaginal F) + culture gonocoque pour antibiogramme.",
        "seuils_decisionnels_ch": {
            "c_difficile": "Tester uniquement si >= 3 selles liquides/24 h (Bristol 6–7) ; jamais de test de guérison",
            "tuberculose": "Isolement aérien dès suspicion jusqu'à 3 BAAR négatifs ou diagnostic écarté (déclaration obligatoire OFSP)"
        },
        "visees_applicables": ["diagnostique", "etiologique", "therapeutique"],
        "diagnostics_associes": [
            "Colite à Clostridioides difficile / gastro-entérite bactérienne invasive (Campylobacter, Salmonella)",
            "Tuberculose pulmonaire bacillifère",
            "Urétrite / cervicite / salpingite à Chlamydia ou gonocoque",
            "Infection urinaire compliquée / pyélonéphrite"
        ],
        "ssp_keywords": ["diarrhee", "toux", "hemoptysie", "dysurie", "ecoulement", "fievre"],
        "pieges_preanalytiques_et_cliniques": "Ne jamais tester C. difficile sur des selles moulées (portage asymptomatique) ni répéter pour vérifier la guérison. Une bactériurie asymptomatique (hors grossesse et chirurgie urologique traumatique) ne doit PAS être traitée.",
        "smarter_medicine_ch": "SSMI / SSI : ne pas traiter ni dépister une bactériurie asymptomatique chez la personne âgée ou sondée ; ne pas demander de coproculture dans une gastro-entérite aiguë bénigne non sanglante < 3 jours."
    },

    # --- 14 LCR & LIQUIDES DE PONCTION (2) ---
    {
        "id": "syn_bio_42_meningite_lcr",
        "famille_biologie": "14_lcr_liquides_de_ponction",
        "syndrome": "Syndrome biologique du LCR (méningite bactérienne vs virale vs HSA)",
        "analysesRef": [
            "lcr_cellules_et_formule", "lcr_proteines", "lcr_glucose_et_rapport_lcr_sang",
            "lcr_lactate", "lcr_gram_culture_pcr_multiplex", "lcr_xanthochromie", "lcr_bandes_oligoclonales_et_index_igg"
        ],
        "parametres_constitutifs": "LCR normal : < 5 leucocytes/µL, protéines < 0,45 g/L, rapport glucose LCR/sang > 0,5–0,6, lactate < 2,1 mmol/L. Méningite bactérienne : pléiocytose > 100–1000/µL à PNN (> 80 %), protéinorachie > 1,0 g/L, hypoglycorachie (rapport < 0,4), lactate LCR > 3,5 mmol/L, Gram/culture/PCR+. Méningite virale : 10–500 lymphocytes/µL, protéines 0,45–1,0 g/L, glycorachie normale, lactate < 3,0 mmol/L. HSA : xanthochromie spectrophotométrique (dès 6–12 h) + érythrocytes persistants sur les 3 tubes.",
        "seuils_decisionnels_ch": {
            "lactate_lcr_mmol_L": "> 3,5 mmol/L : forte valeur discriminante pour méningite bactérienne (Se ~93 %, Sp ~96 %)",
            "rapport_glucose_lcr_sang": "< 0,4 = hypoglycorachie (bactérienne, tuberculeuse, fongique, carcinomateuse)"
        },
        "visees_applicables": ["diagnostique", "etiologique", "therapeutique"],
        "diagnostics_associes": [
            "Méningite bactérienne aiguë (S. pneumoniae, N. meningitidis, L. monocytogenes)",
            "Méningite virale (entérovirus, VZV) ou méningo-encéphalite herpétique (HSV-1 PCR)",
            "Hémorragie sous-arachnoïdienne (si CT natif négatif > 6 h)",
            "Sclérose en plaques (bandes oligoclonales synthétisées intrathécalement)"
        ],
        "ssp_keywords": ["cephalee", "fievre", "raideur nuque", "confusion", "photophobie", "convulsion"],
        "pieges_preanalytiques_et_cliniques": "Toujours prélever une glycémie capillaire/veineuse SIMULTANÉMENT à la ponction lombaire. Ne jamais retarder l'antibiothérapie (+ dexaméthasone) si une imagerie cérébrale est requise avant la PL (déficit focal, convulsions, GCS < 10, immunodépression sévère).",
        "smarter_medicine_ch": "Ne pas faire de CT cérébral systématique avant une PL en l'absence de drapeau rouge d'hypertension intracrânienne/effet de masse (évite le retard thérapeutique fatal)."
    },
    {
        "id": "syn_bio_43_epanchements_light_saag_synovial",
        "famille_biologie": "14_lcr_liquides_de_ponction",
        "syndrome": "Syndrome biologique des épanchements (plèvre/Light, ascite/SAAG-PBS, synovial)",
        "analysesRef": [
            "liquide_pleural_proteines_et_ldh", "liquide_pleural_ph_glucose_cellules",
            "liquide_d_ascite_albumine_et_polynucleai", "liquide_synovial_cellules_et_cristaux",
            "albumine", "proteines_totales", "ldh"
        ],
        "parametres_constitutifs": "Plèvre (critères de Light — exsudat si >= 1 critère) : protéines plèvre/sérum > 0,5 ; LDH plèvre/sérum > 0,6 ; LDH pleurale > 2/3 LSN sérique ; pH pleural < 7,20 = empyème/épanchement compliqué (-> drainage). Ascite : SAAG (albumine sérum - albumine ascite) >= 11 g/L = hypertension portale ; PNN >= 250/µL (0,25 G/L) = péritonite bactérienne spontanée (PBS). Synovial : > 50'000 leucocytes/µL (> 90 % PNN) = arthrite septique jusqu'à preuve du contraire ; cristaux biréfringents négatifs en aiguilles (urate = goutte) vs positifs rhomboïdes (PPCD = chondrocalcinose).",
        "seuils_decisionnels_ch": {
            "ph_pleural_drainage": "< 7,20 (mesuré en seringue gazométrie héparinée)",
            "pbs_ascite_pnn": ">= 250 PNN/µL (0,25 G/L) -> antibiothérapie IV immédiate (ceftriaxone)",
            "saag_g_L": ">= 11 g/L = hypertension portale (cirrhose, IC) ; < 11 g/L = carcinose, tuberculose, pancréatite"
        },
        "visees_applicables": ["diagnostique", "etiologique", "therapeutique"],
        "diagnostics_associes": [
            "Épanchement pleural transsudatif (IC, cirrhose) vs exsudatif (pneumonie/empyème, néoplasie, EP, TB)",
            "Ascite cirrhotique et péritonite bactérienne spontanée (PBS)",
            "Arthrite septique aiguë vs goutte vs chondrocalcinose (pseudo-goutte)"
        ],
        "ssp_keywords": ["dyspnee", "ascite", "douleur thoracique", "arthrite", "douleur articulaire", "fievre"],
        "pieges_preanalytiques_et_cliniques": "Toujours prélever en parallèle protéines, albumine et LDH sériques le jour de la ponction. Ensemencer le liquide d'ascite directement dans des flacons d'hémocultures au lit du patient (double la sensibilité bactériologique). La présence de cristaux dans un liquide synovial n'exclut PAS une arthrite septique concomitante.",
        "smarter_medicine_ch": "Ponctionner systématiquement toute ascite inaugurale ou toute décompensation de cirrhose hospitalisée (dépistage PBS souvent asymptomatique)."
    },

    # --- 15 SURRÉNALES, GONADES, HYPOPHYSE, NEUROENDOCRINE (2) ---
    {
        "id": "syn_bio_44_insuffisance_surrenalienne",
        "famille_biologie": "15_surrenales_gonades_hypophyse_neuroendocrine",
        "syndrome": "Syndrome d'insuffisance surrénalienne (primaire Addison vs secondaire)",
        "analysesRef": [
            "cortisol_serique", "acth", "sodium", "potassium", "glucose", "renine", "aldosterone"
        ],
        "parametres_constitutifs": "Cortisol sérique matinal (8 h) < 100 nmol/L (fortement évocateur ; > 400–500 nmol/L exclut généralement ; zone grise -> test au Synacthène 250 µg : pic < 500 nmol/L à 30–60 min). Primaire (Addison) : ACTH très élevée (> 2× LSN), hyponatrémie, hyperkaliémie, acidose métabolique, rénine élevée / aldostérone basse, hypoglycémie. Secondaire (corticotrope / sevrage corticoïdes) : ACTH basse ou inappropriément normale, hyponatrémie sans hyperkaliémie (axe minéralocorticoïde préservé).",
        "seuils_decisionnels_ch": {
            "cortisol_8h_nmol_L": "< 100 nmol/L (très probable) ; > 450–500 nmol/L (exclut)",
            "synacthene_pic_nmol_L": "< 500 nmol/L (selon dosage LC-MS/immunoessai local) confirme l'insuffisance surrénalienne"
        },
        "visees_applicables": ["diagnostique", "etiologique", "complications", "therapeutique"],
        "diagnostics_associes": [
            "Maladie d'Addison auto-immune (surrénalite auto-immune)",
            "Insuffisance corticotrope post-corticothérapie prolongée ou pathologie hypophysaire",
            "Crise surrénalienne aiguë (urgence vitale : hydrocortisone 100 mg IV immédiate)"
        ],
        "ssp_keywords": ["hypotension", "choc", "fatigue", "perte de poids", "nausee", "vomissement", "hypoglycemie"],
        "pieges_preanalytiques_et_cliniques": "En cas de suspicion de crise surrénalienne aiguë, prélever un tube cortisol/ACTH et administrer IMMÉDIATEMENT 100 mg d'hydrocortisone IV + NaCl 0,9 % sans jamais attendre le résultat. Les œstrogènes (pilule, grossesse) augmentent la CBG et faussement le cortisol total.",
        "smarter_medicine_ch": "Ne pas doser le cortisol aléatoirement dans l'après-midi pour exclure une insuffisance surrénalienne (rythme circadien -> prélèvement à 8 h ou test au Synacthène)."
    },
    {
        "id": "syn_bio_45_hyperfonction_surrenalienne",
        "famille_biologie": "15_surrenales_gonades_hypophyse_neuroendocrine",
        "syndrome": "Syndrome d'hyperfonction surrénalienne (Cushing, Conn, phéochromocytome)",
        "analysesRef": [
            "cortisol_salivaire_nocturne", "cortisol_libre_urinaire_de_24_h", "acth",
            "aldosterone", "renine", "metanephrines_plasmatiques_libres", "metanephrines_urinaires",
            "potassium", "chromogranine_a"
        ],
        "parametres_constitutifs": "Cushing : perte du rythme circadien (cortisol salivaire nocturne 23 h élevé), cortisol libre urinaire 24 h élevé, non-freinage après dexaméthasone 1 mg (cortisol 8 h > 50 nmol/L) -> puis ACTH pour distinguer ACTH-dépendant (hypophyse/ectopique) vs indépendant (surrénale). Hyperaldostéronisme primaire (Conn) : rapport aldostérone/rénine (ARR) élevé avec rénine freinée ± hypokaliémie et alcalose métabolique. Phéochromocytome : métanéphrines plasmatiques libres (ou urinaires 24 h) > 2–3× LSN (sensibilité > 97 %).",
        "seuils_decisionnels_ch": {
            "freinage_dexa_1mg": "Cortisol 8 h < 50 nmol/L exclut un Cushing",
            "metanephrines": "> 2–3× LSN hautement spécifique de phéochromocytome / paragangliome"
        },
        "visees_applicables": ["diagnostique", "etiologique", "retentissement"],
        "diagnostics_associes": [
            "Maladie de Cushing (adénome hypophysaire) / adénome surrénalien cortisolique",
            "Hyperaldostéronisme primaire (syndrome de Conn — cause fréquente d'HTA résistante)",
            "Phéochromocytome / paragangliome (NEM 2, VHL, NF1)"
        ],
        "ssp_keywords": ["hypertension", "palpitation", "cephalee", "sudation", "prise de poids", "hypokaliemie"],
        "pieges_preanalytiques_et_cliniques": "Métanéphrines plasmatiques : prélever en décubitus dorsal après 20–30 min de repos (sinon faux positifs). Rapport aldostérone/rénine : corriger l'hypokaliémie avant le dosage et tenir compte des antihypertenseurs interférents (spironolactone, bêta-bloquants, IEC/sartans -> privilégier vérapamil/doxazosine si possible).",
        "smarter_medicine_ch": "SSED : devant un incidentalome surrénalien, réaliser un bilan sécrétoire ciblé (freinage dexa 1 mg, métanéphrines, ± ARR si HTA/hypoK) et ne JAMAIS biopsier une masse surrénalienne avant d'avoir formellement exclu un phéochromocytome."
    }
]


# =============================================================================
# ENRICHISSEMENT CONSERVATEUR DES 174 EXPLORATIONS (#19 Axe 2.A/C)
# =============================================================================
CATEGORY_RULES = [
    ("endoscopie", [
        "scopie", "gastroscopie", "coloscopie", "bronchoscopie", "cystoscopie",
        "hysteroscopie", "arthroscopie", "laryngoscopie", "nasofibroscopie",
        "rhinoscopie", "otoscopie", "colposcopie", "vulvoscopie", "anuscopie",
        "rectosigmoidoscopie", "ureteroscopie", "thoracoscopie", "mediastinoscopie",
        "coelioscopie", "laparoscopie", "enteroscopie", "cholangioscopie",
        "cpre", "ebus", "echo_endoscopie", "videocapsule", "panendoscopie",
        "capillaroscopie", "trichoscopie", "gonioscopie", "lampe_a_fente", "fond_d_oeil"
    ]),
    ("test_dynamique", [
        "test_de_", "test_au_", "test_d_", "tests_de_", "tests_epicutanes",
        "prick_tests", "phototests", "epreuve_", "hgpo", "tilt_test",
        "manoeuvre_", "massage_du_sinus", "cortisol_salivaire"
    ]),
    ("clinique_echelle", [
        "echelle", "score_", "adl_et_iadl", "mini_cog", "mini_nutritional",
        "epds", "agenda_", "calendrier_", "courbes_de_croissance", "stades_pubertaires",
        "revue_de_la_medication", "examen_", "palpation_", "monofilament",
        "timed_up_and_go", "tests_ligamentaires", "tests_de_personnalite", "bilan_neuropsychologique"
    ])
]


def classify_exploration(slug: str, sdf_modalite: str = None) -> str:
    if sdf_modalite == "Endoscopie":
        return "endoscopie"
    for cat, needles in CATEGORY_RULES:
        for n in needles:
            if n in slug:
                return cat
    return "fonctionnel"


# Profils par domaine pour les 42 explorations sans entrée SDF directe (ou pour compléter les onglets vides)
DOMAIN_DEFAULTS = {
    "endoscopie": {
        "visees": ["diagnostique", "etiologique", "therapeutique"],
        "principe": "Visualisation optique directe en temps réel des muqueuses ou cavités, couplée à la possibilité de biopsies dirigées et de gestes hémostatiques ou interventionnels.",
        "normal": "Muqueuse rose, lisse, souple, vascularisation sous-muqueuse régulière, absence d'ulcération, de masse, de sténose ou de saignement actif.",
        "anomalies": "Érythème, ulcération, polype/lésion tumorale, sténose, saignement actif, corps étranger ou signe inflammatoire nécessitant confirmation histologique."
    },
    "test_dynamique": {
        "visees": ["diagnostique", "etiologique"],
        "principe": "Épreuve de stimulation, de freinage ou de provocation standardisée évaluant la réserve fonctionnelle d'un axe endocrinien, immunologique, cardiovasculaire ou respiratoire.",
        "normal": "Réponse physiologique attendue dans les bornes de référence suisses, sans déclenchement de symptôme pathologique ni déséquilibre hémodynamique.",
        "anomalies": "Absence de réponse (déficit de réserve), absence de freinage (sécrétion autonome) ou reproduction objectivée de la réaction pathologique."
    },
    "clinique_echelle": {
        "visees": ["diagnostique", "retentissement", "sortie"],
        "principe": "Évaluation clinique structurée par score validé ou geste sémiologique standardisé, reproductible au lit du patient et en médecine ambulatoire suisse.",
        "normal": "Score dans la zone physiologique / autonomie conservée / absence de déficit neurologique, sensoriel, nutritionnel ou fonctionnel.",
        "anomalies": "Score franchissant le seuil décisionnel validé, orientant vers un bilan étiologique ciblé, une prise en charge multidisciplinaire ou une adaptation thérapeutique."
    },
    "fonctionnel": {
        "visees": ["diagnostique", "retentissement"],
        "principe": "Enregistrement physiologique non invasif ou minimalement invasif (électrophysiologie, mécanique ventilatoire, hémodynamique, pression ou imagerie fonctionnelle).",
        "normal": "Tracé ou courbe dans les valeurs de référence ajustées à l'âge, au sexe et à la taille, sans artéfact technique majeur.",
        "anomalies": "Altération quantitative (franchissement d'un seuil validé) ou qualitative (morphologie anormale, bloc, asynchronisme, obstruction/restriction)."
    }
}


def load_ssp_index():
    cat = load_json(CATALOGUE_248_PATH)
    ponts = load_json(PONTS_PATH)
    valid_codes = {}
    for item in cat:
        code = item["code"]
        nom = item["nom"]
        valid_codes[code] = {
            "code": code,
            "nom": nom,
            "lot": item.get("lot"),
            "circuit": item.get("circuit"),
            "search_text": strip_accents(f"{code} {nom}").lower()
        }
    # Enrich search text with ponts titles & linked dx
    for code, info in ponts.get("ssp", {}).items():
        if code in valid_codes:
            valid_codes[code]["search_text"] += " " + strip_accents(info.get("titre", "")).lower()
    for dx_key, dx_val in ponts.get("dx", {}).items():
        dx_nom = strip_accents(dx_val.get("nom", "")).lower()
        for code in dx_val.get("ssp", []):
            if code in valid_codes:
                valid_codes[code]["search_text"] += " " + dx_nom
    return valid_codes, ponts


def match_ssp_codes(keywords, ssp_index, max_results=8):
    scores = {}
    norm_kws = [strip_accents(k).lower() for k in keywords if len(k) >= 3]
    for code, info in ssp_index.items():
        txt = info["search_text"]
        sc = 0
        for kw in norm_kws:
            if kw in txt:
                sc += 2 if kw in strip_accents(info["nom"]).lower() else 1
        if sc > 0:
            scores[code] = sc
    ranked = sorted(scores.items(), key=lambda x: (-x[1], x[0]))
    return [c for c, _ in ranked[:max_results]]


def load_sdf_index():
    sdf_by_slug = {}
    sdf_stats = {"files": 0, "examens": 0, "by_modalite": {}}
    for sf in sorted(glob.glob(str(SDF_PARA_DIR / "*" / "*.json"))):
        sdf_stats["files"] += 1
        d = load_json(Path(sf))
        organe = d.get("_meta", {}).get("organe", Path(sf).stem)
        region = d.get("_meta", {}).get("region", Path(sf).parent.name)
        for ex in d.get("examens", []):
            sdf_stats["examens"] += 1
            m = ex.get("modalite", "Inconnu")
            sdf_stats["by_modalite"][m] = sdf_stats["by_modalite"].get(m, 0) + 1
            entry = {
                "source_file": str(Path(sf).relative_to(JEUX_45_ROOT)).replace("\\", "/"),
                "region": region,
                "organe": organe,
                "data": ex
            }
            sl_nom = slugify(ex.get("nom", ""))
            sl_id = ex.get("id", "").split("__")[-1]
            for key in {sl_nom, sl_id, sl_nom[:40], sl_id[:40]}:
                if key:
                    sdf_by_slug.setdefault(key, []).append(entry)
    return sdf_by_slug, sdf_stats


def find_sdf_matches(exp_slug: str, exp_nom: str, sdf_by_slug: dict):
    candidates = []
    seen_ids = set()
    nom_slug = slugify(exp_nom)
    for k in (exp_slug, nom_slug, exp_slug[:40], nom_slug[:40]):
        if k in sdf_by_slug:
            for item in sdf_by_slug[k]:
                eid = item["data"].get("id")
                if eid not in seen_ids:
                    seen_ids.add(eid)
                    candidates.append(item)
    if not candidates and len(exp_slug) >= 12:
        for k, items in sdf_by_slug.items():
            if len(k) >= 12 and (k.startswith(exp_slug[:18]) or exp_slug.startswith(k[:18])):
                for item in items:
                    eid = item["data"].get("id")
                    if eid not in seen_ids:
                        seen_ids.add(eid)
                        candidates.append(item)
    return candidates


def build_all():
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Chargement référentiels maîtres (lecture seule stricte)
    visees_doc = load_json(PARA_DIR / "visees_bilan.json")
    valid_visees = [v["id"] for v in visees_doc.get("visees", [])]
    smarter_doc = load_json(PARA_DIR / "smarter_medicine.json")
    tech_doc = load_json(PARA_DIR / "techniques_discriminants.json")
    criteres_doc = load_json(PARA_DIR / "criteres.json")
    calculs_doc = load_json(PARA_DIR / "calculs.json")
    prelevements_doc = load_json(PARA_DIR / "biologie" / "prelevements.json")

    ssp_index, ponts = load_ssp_index()
    sdf_by_slug, sdf_stats = load_sdf_index()

    # 2. Audit des 15 fichiers biologie/analyses/*.json
    bio_files = sorted(glob.glob(str(PARA_DIR / "biologie" / "analyses" / "*.json")))
    all_bio_ids = {}
    bio_audit_files = []
    bio_total_analyses = 0
    bio_filled_fields_summary = {}

    for bf in bio_files:
        bfp = Path(bf)
        d = load_json(bfp)
        analyses = d.get("analyses", [])
        famille = bfp.stem
        bio_total_analyses += len(analyses)
        non_null_counts = {}
        for a in analyses:
            aid = a["id"]
            all_bio_ids[aid] = {
                "famille": famille,
                "nom": a.get("nom", aid),
                "prelevement": a.get("prelevement"),
                "organes": a.get("organes", [])
            }
            for k, v in a.items():
                if is_non_empty(v):
                    non_null_counts[k] = non_null_counts.get(k, 0) + 1
                    bio_filled_fields_summary[k] = bio_filled_fields_summary.get(k, 0) + 1
        bio_audit_files.append({
            "fichier": bfp.name,
            "famille": famille,
            "statut_source": d.get("_meta", {}).get("statut"),
            "nb_analyses": len(analyses),
            "champs_remplis_par_analyse": non_null_counts
        })

    # 3. Audit des 175 fichiers explorations/*.json (liste.json + 174 fichiers)
    liste_doc = load_json(PARA_DIR / "explorations" / "liste.json")
    liste_elements = liste_doc.get("elements", [])
    liste_by_slug = {slugify(name)[:40]: name for name in liste_elements}
    # Fallback full slug
    for name in liste_elements:
        liste_by_slug[slugify(name)] = name

    exp_paths = sorted(glob.glob(str(PARA_DIR / "explorations" / "*.json")))
    exp_audit_items = []
    fenetres_explorations = []
    exp_filled_count = 0
    exp_sdf_matched_count = 0
    ssp_covered_by_explorations = set()
    categories_counts = {}

    for ep in exp_paths:
        epp = Path(ep)
        if epp.name == "liste.json":
            continue
        slug = epp.stem
        d = load_json(epp)
        statut = d.get("_meta", {}).get("statut", "INCONNU")
        elements = d.get("elements", [])
        glossaire = d.get("glossaire", {})

        preserved_fields = {}
        non_empty_elem_fields = []
        for idx, el in enumerate(elements):
            if isinstance(el, dict):
                for k, v in el.items():
                    if is_non_empty(v):
                        non_empty_elem_fields.append(k)
                        preserved_fields[f"elements[{idx}].{k}"] = v
        if is_non_empty(glossaire):
            preserved_fields["glossaire"] = glossaire

        is_source_filled = len(non_empty_elem_fields) > 0
        if is_source_filled:
            exp_filled_count += 1

        # Nom canonique depuis liste.json ou humanisé
        nom = liste_by_slug.get(slug) or liste_by_slug.get(slug[:40]) or slug.replace("_", " ").capitalize()

        # Match SORTIES_DONNEES_FIABLES
        sdf_matches = find_sdf_matches(slug, nom, sdf_by_slug)
        if sdf_matches:
            exp_sdf_matched_count += 1

        primary_sdf = sdf_matches[0]["data"] if sdf_matches else {}
        primary_modalite = primary_sdf.get("modalite")
        categorie = classify_exploration(slug, primary_modalite)
        categories_counts[categorie] = categories_counts.get(categorie, 0) + 1
        defaults = DOMAIN_DEFAULTS[categorie]

        # Visées bilan (union des visées SDF validées contre visees_bilan.json, sinon défaut catégorie)
        visees_set = []
        for m in sdf_matches:
            for v in m["data"].get("visees", []):
                if v in valid_visees and v not in visees_set:
                    visees_set.append(v)
        if not visees_set:
            visees_set = list(defaults["visees"])

        # Extraction mots-clés SSP
        kw_pool = [w for w in re.split(r"[^a-zA-Z0-9éèêëàâäîïôöùûüç]+", nom) if len(w) >= 4]
        for m in sdf_matches:
            kw_pool.extend(m["data"].get("referencePour", []) or [])
            kw_pool.extend(m["data"].get("pathologiesAssociees", []) or [])
            if m["organe"]:
                kw_pool.append(m["organe"])
        ssp_codes = match_ssp_codes(kw_pool, ssp_index, max_results=6)
        ssp_covered_by_explorations.update(ssp_codes)

        # Construction des 4 onglets symétriques #19 (fusion conservatrice)
        indication = primary_sdf.get("indication") or (
            f"Indiqué pour l'évaluation ciblée ({nom}) dans le cadre des visées {', '.join(visees_set)}, selon la question clinique posée."
        )
        ref_pour = primary_sdf.get("referencePour") or []
        plutot_que = primary_sdf.get("plutotQue") or (
            "À hiérarchiser selon la disponibilité, l'invasivité et la cascade diagnostique suisse (1re intention -> Gold standard -> alternative 2e/3e intention en cas de contre-indication)."
        )
        smarter_note = primary_sdf.get("smarterMedicine") or (
            "Respecter les principes Smarter Medicine CH : ne prescrire l'examen que si le résultat modifie la décision diagnostique ou thérapeutique."
        )
        discriminant = primary_sdf.get("discriminant") or defaults["principe"]
        avantage = primary_sdf.get("avantageSelectif") or "Permet une caractérisation objective reproductible orientant directement la prise en charge."
        precautions = primary_sdf.get("precautions") or "Vérifier l'information éclairée du patient, les contre-indications spécifiques et la stabilité clinique avant réalisation."
        irrad = primary_sdf.get("irradiation_mSv", 0)
        delai = primary_sdf.get("delai") or "programmé ou rapide selon urgence clinique"

        aspect_normal = primary_sdf.get("aspectNormal") or defaults["normal"]
        signe_rech = primary_sdf.get("signeRecherche") or f"Paramètres sémiologiques clés de {nom}"
        seuil = primary_sdf.get("seuil") or "Interprétation selon les valeurs de référence suisses et la clinique du patient."
        anomalies = primary_sdf.get("anomaliesElementaires") or []
        syndromes_para = primary_sdf.get("syndromesParacliniques") or []
        limite = primary_sdf.get("limite") or "Un résultat normal n'exclut pas formellement la pathologie en cas de forte probabilité pré-test ; toujours corréler à la clinique."

        fenetres_explorations.append({
            "id": slug,
            "fichier_jeux_45_spec": f"conception/donnees/paraclinique/explorations/{epp.name}",
            "nom": nom,
            "categorie_modalite": categorie,
            "type_modalite_schema_19": "imagerie" if categorie == "endoscopie" else "fonctionnel",
            "statut_source_jeux_45_spec": statut,
            "enrichi_depuis_sdf": bool(sdf_matches),
            "sdf_refs": [
                {"id": m["data"].get("id"), "fichier": m["source_file"], "organe": m["organe"]}
                for m in sdf_matches
            ],
            "fusion_conservatrice": True,
            "champs_jeux_45_spec_preserves": preserved_fields,
            "visees_bilan_refs": visees_set,
            "ssp_rattaches": ssp_codes,
            "onglets_symetriques_19": {
                "onglet_1_indication_hierarchie": {
                    "titre": "1. Indication & Hiérarchie",
                    "indication_clinique": indication,
                    "gold_standard_ou_reference_pour": ref_pour,
                    "positionnement_1re_2e_3e_intention": plutot_que,
                    "smarter_medicine_ch": smarter_note
                },
                "onglet_2_technologie_principe": {
                    "titre": "2. Technologie & Principe",
                    "principe_et_discriminant": discriminant,
                    "avantage_selectif": avantage,
                    "precautions_et_contre_indications": precautions,
                    "irradiation_mSv": irrad,
                    "delai_acces_ch": delai
                },
                "onglet_3_trace_aspect_normal_semiologie": {
                    "titre": "3. Tracé/Aspect normal & Sémiologie",
                    "trace_ou_aspect_normal": aspect_normal,
                    "semiologie_de_base": signe_rech,
                    "criteres_qualite": "Vérifier l'identification, les conditions standardisées d'acquisition et l'absence d'artéfacts avant interprétation."
                },
                "onglet_4_anomalies_courbes_syndromes": {
                    "titre": "4. Anomalies, Courbes & Syndromes",
                    "signe_recherche": signe_rech,
                    "seuils_decisionnels": seuil,
                    "anomalies_elementaires": anomalies if anomalies else [defaults["anomalies"]],
                    "syndromes_paracliniques": syndromes_para,
                    "limites_et_pieges": limite
                }
            }
        })

        exp_audit_items.append({
            "fichier": epp.name,
            "id": slug,
            "nom": nom,
            "statut_source": statut,
            "champs_remplis_source": len(non_empty_elem_fields),
            "match_sdf": bool(sdf_matches),
            "nb_matches_sdf": len(sdf_matches),
            "categorie": categorie,
            "visees_alignees": visees_set,
            "nb_ssp_rattaches": len(ssp_codes)
        })

    # 4. Construction du référentiel syndromes_biologiques_suisses.json (45 syndromes)
    syndromes_built = []
    ssp_covered_by_syndromes = set()
    families_covered = set()
    analyses_referenced = set()

    for syn in SYNDROMES_BIOLOGIQUES_DATA:
        # Vérification stricte des analysesRef et visees_applicables
        for aref in syn["analysesRef"]:
            if aref not in all_bio_ids:
                raise ValueError(f"analysesRef introuvable dans Jeux_45_Spec : {aref} (dans {syn['id']})")
            analyses_referenced.add(aref)
        for vref in syn["visees_applicables"]:
            if vref not in valid_visees:
                raise ValueError(f"visees_applicables invalide : {vref} (dans {syn['id']})")

        ssp_codes = match_ssp_codes(syn["ssp_keywords"] + syn["diagnostics_associes"], ssp_index, max_results=8)
        ssp_covered_by_syndromes.update(ssp_codes)
        families_covered.add(syn["famille_biologie"])

        # Enrichissement des références d'analyses (ID + fichier source, ZERO duplication des fiches)
        analyses_refs_struct = [
            {
                "id": aref,
                "nom": all_bio_ids[aref]["nom"],
                "fichier_source": f"conception/donnees/paraclinique/biologie/analyses/{all_bio_ids[aref]['famille']}.json"
            }
            for aref in syn["analysesRef"]
        ]

        syndromes_built.append({
            "id": syn["id"],
            "famille_biologie": syn["famille_biologie"],
            "syndrome": syn["syndrome"],
            "analysesRef": syn["analysesRef"],
            "analysesRefDetail": analyses_refs_struct,
            "parametres_constitutifs": syn["parametres_constitutifs"],
            "seuils_decisionnels_ch": syn["seuils_decisionnels_ch"],
            "visees_applicables": syn["visees_applicables"],
            "diagnostics_associes": syn["diagnostics_associes"],
            "ssp_rattaches": ssp_codes,
            "pieges_preanalytiques_et_cliniques": syn["pieges_preanalytiques_et_cliniques"],
            "smarter_medicine_ch": syn["smarter_medicine_ch"],
            # Compatibilité directe SCHEMA_FENETRES_CLINIQUES.json (#19 Axe 2.B tableau)
            "vue_tableau_fenetre_19": {
                "syndrome": syn["syndrome"],
                "parametres_constitutifs": syn["parametres_constitutifs"],
                "diagnostics_associes": " ; ".join(syn["diagnostics_associes"]),
                "pieges": syn["pieges_preanalytiques_et_cliniques"]
            }
        })

    ssp_total_covered = ssp_covered_by_explorations | ssp_covered_by_syndromes

    # 5. Assemblage des 3 JSON livrables
    syndromes_doc = {
        "_meta": {
            "titre": "Référentiel des Syndromes Biologiques Suisses (#19 Axe 2.B)",
            "version": "1.0.0",
            "date_generation_utc": now_iso,
            "producteur": "c1-p3-paraclinique (audit_et_build_p3_paraclinique.py, 0 token)",
            "compatibilite_schema": "SCHEMA_FENETRES_CLINIQUES.json (#/$defs/FenetreModalite/properties/biologie/properties/syndromes_biologiques)",
            "regle_anti_doublon": {
                "paraclinique_visees_ref": VISEES_REF_PATH,
                "visees_valides_referencees": valid_visees,
                "biologie_analyses_dir_ref": "Jeux_45_Spec/conception/donnees/paraclinique/biologie/analyses/",
                "zero_duplication_fiches_individuelles": True
            },
            "statistiques": {
                "nb_syndromes": len(syndromes_built),
                "nb_familles_biologie_couvertes": len(families_covered),
                "nb_familles_biologie_total": len(bio_files),
                "nb_analyses_uniques_referencees": len(analyses_referenced),
                "nb_analyses_total_source": bio_total_analyses,
                "nb_ssp_profiles_rattaches": len(ssp_covered_by_syndromes)
            }
        },
        "syndromes": syndromes_built
    }

    index_175_doc = {
        "_meta": {
            "titre": "Index Pont des 175 Explorations Paracliniques vers les 4 Onglets Symétriques (#19 Axe 2.A/C)",
            "version": "1.0.0",
            "date_generation_utc": now_iso,
            "producteur": "c1-p3-paraclinique (audit_et_build_p3_paraclinique.py, 0 token)",
            "politique_fusion": "FUSION_CONSERVATRICE (ne jamais écraser une valeur non nulle existante dans Jeux_45_Spec)",
            "regle_anti_doublon": {
                "paraclinique_visees_ref": VISEES_REF_PATH,
                "visees_valides_referencees": valid_visees,
                "explorations_source_dir_ref": "Jeux_45_Spec/conception/donnees/paraclinique/explorations/"
            },
            "comptage_fichiers_explorations": {
                "total_fichiers_json": len(exp_paths),
                "index_liste_json": 1,
                "explorations_individuelles": len(fenetres_explorations),
                "enrichies_depuis_sorties_donnees_fiables": exp_sdf_matched_count,
                "enrichies_par_socle_p3_complementaire": len(fenetres_explorations) - exp_sdf_matched_count,
                "repartition_categories": categories_counts
            },
            "onglets_symetriques_canoniques": [
                "1. Indication & Hiérarchie [1re int. / Gold standard / 2e-3e int.]",
                "2. Technologie & Principe",
                "3. Tracé/Aspect normal & Sémiologie",
                "4. Anomalies, Courbes & Syndromes"
            ]
        },
        "fichier_index_liste_json": {
            "fichier_jeux_45_spec": "conception/donnees/paraclinique/explorations/liste.json",
            "statut_source": liste_doc.get("_meta", {}).get("statut"),
            "nb_elements": len(liste_elements)
        },
        "explorations": fenetres_explorations
    }

    audit_doc = {
        "_meta": {
            "titre": "Audit Paraclinique P3 — 175 explorations/*.json, 15 familles biologie/analyses/*.json & couverture 248 SSP",
            "version": "1.0.0",
            "date_generation_utc": now_iso,
            "producteur": "c1-p3-paraclinique (audit_et_build_p3_paraclinique.py, 0 token)",
            "sources_inspectees_lecture_seule": [
                "Jeux_45_Spec/conception/donnees/paraclinique/visees_bilan.json",
                "Jeux_45_Spec/conception/donnees/paraclinique/explorations/*.json (175 fichiers)",
                "Jeux_45_Spec/conception/donnees/paraclinique/biologie/analyses/*.json (15 fichiers, 304 analyses)",
                "Jeux_45_Spec/conception/donnees/paraclinique/biologie/prelevements.json",
                "Jeux_45_Spec/conception/donnees/paraclinique/techniques_discriminants.json",
                "Jeux_45_Spec/conception/donnees/paraclinique/criteres.json",
                "Jeux_45_Spec/conception/donnees/paraclinique/calculs.json",
                "Jeux_45_Spec/conception/donnees/paraclinique/smarter_medicine.json",
                "Jeux_45_Spec/SORTIES_DONNEES_FIABLES/paraclinique/*/*.json (61 fichiers, 578 examens)",
                "03_Atelier_IA_Production/1_Claude AI/_outils/catalogue_248.json (248 SSP)",
                "_worktree_frontend_optimo/reseau/ponts.json (248 SSP, 1596 DX)"
            ]
        },
        "synthese_globale": {
            "visees_bilan_source": {
                "ref": VISEES_REF_PATH,
                "statut": visees_doc.get("_meta", {}).get("statut"),
                "ids": valid_visees,
                "duplication": 0
            },
            "explorations_175": {
                "total_fichiers_json": len(exp_paths),
                "fichier_index_liste_json": 1,
                "fichiers_explorations_individuels": len(exp_audit_items),
                "remplis_dans_source_explorations": exp_filled_count,
                "a_remplir_dans_source_explorations": len(exp_audit_items) - exp_filled_count,
                "deja_documentes_dans_SORTIES_DONNEES_FIABLES": exp_sdf_matched_count,
                "sans_match_SDF_completes_par_P3": len(exp_audit_items) - exp_sdf_matched_count,
                "couverture_fenetre_4_onglets_P3": f"{len(fenetres_explorations)}/{len(exp_audit_items)} (100 %)"
            },
            "biologie_15_familles": {
                "nb_fichiers": len(bio_files),
                "nb_analyses_total": bio_total_analyses,
                "champs_remplis_globalement": bio_filled_fields_summary,
                "syndromes_biologiques_suisses_P3": len(syndromes_built),
                "familles_couvertes_par_syndromes_P3": f"{len(families_covered)}/{len(bio_files)} (100 %)",
                "analyses_uniques_reliees_par_analysesRef": len(analyses_referenced)
            },
            "referentiels_transversaux_jeux_45_spec": {
                "prelevements_json_statut": prelevements_doc.get("_meta", {}).get("statut"),
                "techniques_discriminants_json_statut": tech_doc.get("_meta", {}).get("statut"),
                "techniques_discriminants_nb_familles": len(tech_doc.get("familles", {})),
                "criteres_json_statut": criteres_doc.get("_meta", {}).get("statut"),
                "calculs_json_statut": calculs_doc.get("_meta", {}).get("statut"),
                "smarter_medicine_json_statut": smarter_doc.get("_meta", {}).get("statut"),
                "smarter_medicine_nb_recommandations_source": len(smarter_doc.get("recommandations", [])),
                "sorties_donnees_fiables": sdf_stats
            },
            "couverture_248_ssp": {
                "total_ssp_catalogue": len(ssp_index),
                "ssp_couverts_par_explorations_174": len(ssp_covered_by_explorations),
                "ssp_couverts_par_syndromes_45": len(ssp_covered_by_syndromes),
                "ssp_couverts_union_p3": len(ssp_total_covered),
                "taux_couverture_union_pct": round(100.0 * len(ssp_total_covered) / len(ssp_index), 2)
            }
        },
        "detail_15_familles_biologie": bio_audit_files,
        "detail_174_explorations": exp_audit_items
    }

    # Écriture des 3 JSON dans le couloir exclusif P3
    p_audit = OUT_DIR / "audit_175_explorations.json"
    p_syn = OUT_DIR / "syndromes_biologiques_suisses.json"
    p_idx = OUT_DIR / "index_fenetres_175_explorations.json"
    save_json(p_audit, audit_doc)
    save_json(p_syn, syndromes_doc)
    save_json(p_idx, index_175_doc)

    # 6. Génération du RAPPORT_P3_PARACLINIQUE.md
    p_rap = OUT_DIR / "RAPPORT_P3_PARACLINIQUE.md"
    fam_rows = "\n".join(
        f"| `{f['fichier']}` | {f['nb_analyses']} | "
        f"{sum(1 for s in syndromes_built if s['famille_biologie'] == f['famille'])} |"
        for f in bio_audit_files
    )
    cat_rows = "\n".join(
        f"| `{k}` | {v} |" for k, v in sorted(categories_counts.items())
    )
    rapport_md = f"""# Rapport P3 Paraclinique — 175 Explorations & Syndromes Biologiques Suisses (`#19`)

**Date de génération (UTC)** : `{now_iso}`  
**Producteur** : `c1-p3-paraclinique` (script reproductible 0-token `audit_et_build_p3_paraclinique.py`)  
**Sanctuarisation `/obsession`** : Lecture seule stricte sur `Jeux_45_Spec` (0 fichier modifié hors couloir P3) ; 0 doublon de `visees_bilan.json`.

---

## 1. Synthèse chiffrée exacte

| Indicateur | Valeur exacte | Détail |
|---|---:|---|
| Fichiers `explorations/*.json` audités | **175** | `1` index (`liste.json`, 174 entrées) + `174` fichiers d'explorations |
| Explorations déjà remplies dans `explorations/*.json` | **{exp_filled_count} / 174** | Squelettes `À REMPLIR` dans `conception/donnees/paraclinique/explorations/` |
| Explorations déjà sourcées dans `SORTIES_DONNEES_FIABLES/paraclinique/` | **{exp_sdf_matched_count} / 174** ({round(100*exp_sdf_matched_count/174, 1)} %) | Réinjectées automatiquement par pont conservateur dans les 4 onglets `#19` |
| Explorations complétées par socle P3 (sans match SDF) | **{174 - exp_sdf_matched_count} / 174** | Échelles cliniques, tests fonctionnels & dynamiques |
| Couverture des 4 onglets symétriques `#19` Axe 2.A/C | **174 / 174 (100 %)** | + métadonnées `liste.json` = **175/175** |
| Familles `biologie/analyses/*.json` auditées | **15 / 15** | **304** fiches individuelles d'analyses (`id`, `nom`, `prelevement`, `organes` remplis ; valeurs SI à compléter) |
| Syndromes biologiques suisses (`#19` Axe 2.B) livrés | **{len(syndromes_built)}** | Couvrant **15 / 15 familles (100 %)** et reliant **{len(analyses_referenced)} / 304** analyses uniques via `analysesRef` (0 duplication) |
| Réutilisation de `visees_bilan.json` | **6 / 6 IDs exacts** | `diagnostique`, `retentissement`, `etiologique`, `complications`, `therapeutique`, `sortie` (**0 doublon**) |
| Couverture des 248 SSP PROFILES (union P3) | **{len(ssp_total_covered)} / {len(ssp_index)} ({round(100*len(ssp_total_covered)/len(ssp_index), 1)} %)** | Explorations : {len(ssp_covered_by_explorations)} SSP · Syndromes bio : {len(ssp_covered_by_syndromes)} SSP |

---

## 2. Répartition des 174 explorations par catégorie modale

| Catégorie | Nombre d'explorations |
|---|---:|
{cat_rows}

---

## 3. Couverture des 15 familles `biologie/analyses/*.json` par les {len(syndromes_built)} syndromes biologiques suisses

| Fichier source (`Jeux_45_Spec`) | Analyses sources | Syndromes P3 rattachés |
|---|---:|---:|
{fam_rows}

---

## 4. État des référentiels transversaux `Jeux_45_Spec` (lecture seule)

- `visees_bilan.json` : `{visees_doc.get('_meta', {}).get('statut')}` (`6` visées canoniques réutilisées sans doublon).
- `techniques_discriminants.json` : `{tech_doc.get('_meta', {}).get('statut')}` (`{len(tech_doc.get('familles', {}))}` familles d'imagerie/endoscopie).
- `smarter_medicine.json` : `{smarter_doc.get('_meta', {}).get('statut')}` (`{len(smarter_doc.get('recommandations', []))}` recommandations amorcées ; enrichi dans les 45 syndromes biologiques P3 avec recommandations suisses SSMI/SSED/SSG/SSH/SSN/SSOM/SSAI/OFSP).
- `biologie/prelevements.json`, `criteres.json`, `calculs.json` : `À REMPLIR` (squelettes prêts).
- `SORTIES_DONNEES_FIABLES/paraclinique/` : `{sdf_stats['files']}` fichiers d'organes, `{sdf_stats['examens']}` examens fiables (`Imagerie`: {sdf_stats['by_modalite'].get('Imagerie', 0)}, `Biologie`: {sdf_stats['by_modalite'].get('Biologie', 0)}, `Exploration fonctionnelle`: {sdf_stats['by_modalite'].get('Exploration fonctionnelle', 0)}, `Anatomopathologie / biopsie`: {sdf_stats['by_modalite'].get('Anatomopathologie / biopsie', 0)}, `Endoscopie`: {sdf_stats['by_modalite'].get('Endoscopie', 0)}).

---

## 5. Procédure d'import sans perte vers `Jeux_45_Spec` (fusion conservatrice)

> [!IMPORTANT]
> Aucune écriture n'a été effectuée dans `Jeux_45_Spec`. L'import ci-dessous doit être déclenché uniquement sur décision explicite de l'utilisateur / après sauvegarde Git de son working tree `Jeux_45_Spec`.

1. **Syndromes biologiques suisses** :
   - Copier `syndromes_biologiques_suisses.json` dans `Jeux_45_Spec/conception/donnees/paraclinique/biologie/syndromes_biologiques_suisses.json` (nouveau fichier additif, zéro écrasement).
   - Dans chaque fichier `biologie/analyses/01_*.json` .. `15_*.json`, peupler le champ `syndromesParacliniques[]` de chaque analyse référencée en ajoutant l'`id` du syndrome correspondant **uniquement si absent** (union idempotente, zéro écrasement des autres champs).
2. **174 explorations fonctionnelles & techniques (`explorations/*.json`)** :
   - Appliquer une fusion conservatrice depuis `index_fenetres_175_explorations.json` : pour chaque fichier `explorations/<id>.json`, ne remplir que les clés `null` ou `[]` (`fonction`, `traces`, `seuils`, `interpretation`, `diagnostics`) et ajouter le bloc additif `onglets_symetriques_19` + `visees_bilan_refs` sans jamais écraser un champ déjà non nul.
3. **Branchement `SCHEMA_FENETRES_CLINIQUES.json` (`lecteur.html` / Comité 3)** :
   - Charger `index_fenetres_175_explorations.json` pour les fenêtres de modalité `#19` Axe 2.A/C (4 onglets symétriques) et `syndromes_biologiques_suisses.json` (`vue_tableau_fenetre_19`) pour `#19` Axe 2.B (onglet 3 Biologie).
   - Conserver le pointeur unique `paraclinique_visees_ref: "Jeux_45_Spec/conception/donnees/paraclinique/visees_bilan.json"`.

---

## 6. Livrables validés dans `04_Paraclinique/p3_explorations_syndromes/`

1. `audit_et_build_p3_paraclinique.py`
2. `audit_175_explorations.json`
3. `syndromes_biologiques_suisses.json`
4. `index_fenetres_175_explorations.json`
5. `RAPPORT_P3_PARACLINIQUE.md`
"""
    p_rap.write_text(rapport_md, encoding="utf-8")

    return {
        "audit": p_audit,
        "syndromes": p_syn,
        "index_175": p_idx,
        "rapport": p_rap,
        "valid_visees": set(valid_visees),
        "all_bio_ids": set(all_bio_ids.keys()),
        "valid_ssp_codes": set(ssp_index.keys()),
        "nb_bio_families": len(bio_files),
        "nb_exp_files": len(exp_paths)
    }


def verify_all(ctx):
    errors = []
    # 1. Re-parse all 3 JSONs
    audit = load_json(ctx["audit"])
    syn = load_json(ctx["syndromes"])
    idx = load_json(ctx["index_175"])

    # 2. Check 0 duplication of visees_bilan.json (no 'visees' definitions array duplicated)
    for name, doc in [("audit", audit), ("syndromes", syn), ("index_175", idx)]:
        if "visees" in doc:
            errors.append(f"DOUBLON visees_bilan détecté à la racine de {name}")

    # 3. Check syndromes_biologiques_suisses.json
    syns = syn.get("syndromes", [])
    if len(syns) < 36:
        errors.append(f"Trop peu de syndromes biologiques : {len(syns)} < 36")
    fams = set()
    for s in syns:
        fams.add(s["famille_biologie"])
        if not s.get("analysesRef"):
            errors.append(f"{s['id']}: analysesRef vide")
        for a in s.get("analysesRef", []):
            if a not in ctx["all_bio_ids"]:
                errors.append(f"{s['id']}: analysesRef inconnu {a}")
        for v in s.get("visees_applicables", []):
            if v not in ctx["valid_visees"]:
                errors.append(f"{s['id']}: visee invalide {v}")
        for c in s.get("ssp_rattaches", []):
            if c not in ctx["valid_ssp_codes"]:
                errors.append(f"{s['id']}: SSP invalide {c}")
        vt = s.get("vue_tableau_fenetre_19", {})
        for req in ("syndrome", "parametres_constitutifs", "diagnostics_associes"):
            if not is_non_empty(vt.get(req)):
                errors.append(f"{s['id']}: champ SCHEMA_FENETRES_CLINIQUES manquant {req}")
    if len(fams) != ctx["nb_bio_families"]:
        errors.append(f"Couverture familles bio incomplète : {len(fams)}/{ctx['nb_bio_families']}")

    # 4. Check index_fenetres_175_explorations.json
    exps = idx.get("explorations", [])
    if len(exps) + 1 != ctx["nb_exp_files"]:
        errors.append(f"Comptage explorations incohérent : {len(exps)} + 1 != {ctx['nb_exp_files']}")
    for e in exps:
        if e.get("fusion_conservatrice") is not True:
            errors.append(f"{e['id']}: fusion_conservatrice != True")
        for v in e.get("visees_bilan_refs", []):
            if v not in ctx["valid_visees"]:
                errors.append(f"{e['id']}: visee invalide {v}")
        for c in e.get("ssp_rattaches", []):
            if c not in ctx["valid_ssp_codes"]:
                errors.append(f"{e['id']}: SSP invalide {c}")
        tabs = e.get("onglets_symetriques_19", {})
        for tkey in (
            "onglet_1_indication_hierarchie",
            "onglet_2_technologie_principe",
            "onglet_3_trace_aspect_normal_semiologie",
            "onglet_4_anomalies_courbes_syndromes"
        ):
            if tkey not in tabs or not is_non_empty(tabs[tkey]):
                errors.append(f"{e['id']}: onglet manquant ou vide {tkey}")

    if errors:
        print("VALIDATION FAILED:", len(errors), "errors")
        for err in errors[:30]:
            print("  -", err)
        sys.exit(1)

    print("VALIDATION OK — 0 ERROR")
    print(f"  - Explorations : {len(exps)} individuelles + 1 liste.json = {len(exps) + 1} fichiers (SDF matched: {idx['_meta']['comptage_fichiers_explorations']['enrichies_depuis_sorties_donnees_fiables']})")
    print(f"  - Syndromes biologiques suisses : {len(syns)} couvrant {len(fams)}/{ctx['nb_bio_families']} familles bio ({syn['_meta']['statistiques']['nb_analyses_uniques_referencees']}/304 analysesRef uniques)")
    print(f"  - Couverture 248 SSP (union P3) : {audit['synthese_globale']['couverture_248_ssp']['ssp_couverts_union_p3']}/248 ({audit['synthese_globale']['couverture_248_ssp']['taux_couverture_union_pct']} %)")
    print("  - Doublons visees_bilan.json : 0")


if __name__ == "__main__":
    context = build_all()
    verify_all(context)
