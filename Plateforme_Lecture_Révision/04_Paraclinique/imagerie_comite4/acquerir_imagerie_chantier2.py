#!/usr/bin/env python3
"""
acquerir_imagerie_chantier2.py — Chantier 2 (Couverture Visuelle Réaliste Exhaustive #18 & #19)

Objectifs :
  1. #18 Lésions physiques & signes cliniques inspectables (Photo_Clinique_Lesion) :
     - 0 SVG, 0 schéma/diagramme/dessin/CSV (filtre NOISE_RE strict + Content-Type image/jpeg|png|webp).
     - Couverture cible >= 185 SSP (multi-clichés par SSP) couvrant dermatologie élémentaire & urgences,
       signes systémiques & unguéaux, ORL/buccal/oculaire, ostéo-articulaire/vasculaire/neuro/trauma/pédiatrie/tropical.
  2. #19 Modalités paracliniques visuelles (medias_paracliniques_v2[] + paires_imagerie[]) :
     - Couverture 248/248 SSP (y compris S8.2 et O7.10).
     - Imagerie par Positons / Médecine Nucléaire (TEP-FDG, TEP-PSMA, scintigraphies V/Q, osseuse, thyroïdienne).
     - Anatomopathologie / Biopsies / Frottis / Sédiment urinaire / Cristaux synoviaux (lumière polarisée).
     - Endoscopies (OGD, coloscopie, bronchoscopie, cystoscopie).
     - Explorations Fonctionnelles & Tracés (ECG 12 dérivations réels, EFR/spirométrie, EEG, audiogramme, CTG).

Verrous :
  - ZERO-QCM-PEEK (ne lit aucun fichier QCM).
  - Ne modifie pas `inventaire_cliches_sans_doublon.json` (907 clichés préservés intacts).
  - Écrit un cache propre incrémental : `acquisition_chantier2_cache.json`.
  - 100 % des clichés vérifiés HTTP 200/206 + Content-Type image/jpeg|png|webp + licence Open-Access (CC0/PD/CC-BY/CC-BY-SA).
"""

from __future__ import annotations

import collections
import datetime
import html
import json
import pathlib
import re
import sys
import threading
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional, Set, Tuple

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
INVENTAIRE_PATH = SCRIPT_DIR / "inventaire_cliches_sans_doublon.json"
CACHE_PATH = SCRIPT_DIR / "acquisition_chantier2_cache.json"

USER_AGENT = (
    "EFMH-Chantier2-OpenAccess-Bot/2.0 "
    "(https://github.com/vialdjoukang-spec/organigramme-examen-federal; Swiss Federal Medical Exam educational platform)"
)
WIKIMEDIA_API = "https://commons.wikimedia.org/w/api.php"

ALLOWED_MIMES = {"image/jpeg", "image/png", "image/webp"}
ALLOWED_CONTENT_PREFIXES = ("image/jpeg", "image/png", "image/webp")

# Rejet strict anti-bruit pour #18 (ZÉRO schéma, SVG, diagramme, dessin, icône, CSV, etc.)
NOISE_RE_STRICT_18 = re.compile(
    r"\b("
    r"icon|logo|flag|map|diagram|schema|schematic|chart|graph|plot|illustration|drawing|"
    r"cartoon|comic|portrait|headshot|statue|painting|book[_\s-]?cover|screenshot|"
    r"poster|infographic|badge|emblem|coat[_\s-]?of[_\s-]?arms|stamp|coin|medal|"
    r"building|hospital[_\s-]?exterior|clinic[_\s-]?sign|packaging|molecule|"
    r"chemical[_\s-]?structure|formula|flowchart|svg|vector|clipart|banner|"
    r"avatar|symbol|signpost|silhouette|watermark|template|wiki|wikipedia|"
    r"cover[_\s-]?page|title[_\s-]?page|front[_\s-]?page|newspaper|magazine|"
    r"grave|tomb|monument|bust|sculpture|engraving|woodcut|etching|lithograph|"
    r"caricature|meme|emoji|button|arrow[_\s-]?icon|qr[_\s-]?code|barcode|"
    r"histogram|boxplot|scatter|bar[_\s-]?chart|pie[_\s-]?chart|kaplan|forest[_\s-]?plot|"
    r"sketch|cross[_\s-]?section|simulation|csv|table|anatomy[_\s-]?diagram|anatomical[_\s-]?drawing|"
    r"prevalence|gbd|mortality|incidence|epidemiolog|concert|festival|band|music|singer|"
    r"football|soccer|tennis|church|bridge|museum|shaky[_\s-]?knees|"
    r"histopatholog|histology|biopsy|micrograph|blood[_\s-]?smear|karyotype|45,x|"
    r"mri|ct[_\s-]?scan|x-ray|radiograph|ultrasound|sonograph|"
    r"feline|cat[_\s-]?with|in[_\s-]?a[_\s-]?cat|dog[_\s-]?with|canine|veterinary|eviota|"
    r"cycle[_\s-]?network|transmission[_\s-]?line|fitness|nail[_\s-]?spa|wellcome|1841|1905|electronics|forl"
    r")\b",
    re.IGNORECASE,
)

# Filtre anti-bruit pour #19 (autorise les tracés fonctionnels ECG/EFR/EEG/audiogramme/CTG en bitmap PNG/JPG, mais rejette SVG/logos/icônes)
NOISE_RE_19 = re.compile(
    r"\b("
    r"icon|logo|flag|map|cartoon|comic|portrait|headshot|statue|painting|book[_\s-]?cover|"
    r"poster|infographic|badge|emblem|coat[_\s-]?of[_\s-]?arms|stamp|coin|medal|"
    r"building|hospital[_\s-]?exterior|packaging|molecule|chemical[_\s-]?structure|formula|"
    r"svg|vector|clipart|banner|avatar|symbol|silhouette|watermark|wikipedia|"
    r"grave|tomb|monument|bust|sculpture|engraving|woodcut|etching|lithograph|"
    r"caricature|meme|emoji|qr[_\s-]?code|barcode"
    r")\b",
    re.IGNORECASE,
)

FORBIDDEN_LICENSE_RE = re.compile(
    r"(non[- ]?commercial|\bnc\b|no[- ]?deriv|\bnd\b|fair[_\s-]?use|copyrighted|all rights reserved|gfdl only|restricted)",
    re.IGNORECASE,
)

ALLOWED_LICENSE_RE = re.compile(
    r"(cc[- ]?by[- ]?sa|cc[- ]?by|cc0|public[_\s-]?domain|\bpd[-_ ]|\bpd\b|zero|creative commons attribution)",
    re.IGNORECASE,
)

# ==============================================================================
# CATALOGUE CHIRURGICAL CHANTIER 2
# Format d'entrée :
#   {
#     "id": "C2-18-...", ou "C2-19-...",
#     "slot": "lesion_18" | "paraclinique_19",
#     "modalite": "Photo_Clinique_Lesion" | "Medecine_Nucleaire_TEP" | "Anapath_Microscopie" | "Endoscopie" | "ECG/Fonctionnel" | "RX" | "CT" | "IRM" | "US",
#     "domaine_19": "" | "medecine_nucleaire_tep" | "anapath_biopsie_frottis" | "endoscopie" | "fonctionnel_traces" | "imagerie_classique",
#     "onglet_ippa": "inspection" | "palpation" | "percussion" | "auscultation" | "manoeuvres_speciales",
#     "region": "...",
#     "titre": "...",
#     "diagnostics": [...],
#     "ssp_codes": [...],
#     "queries": [...],
#     "ia_fallback": {...} (optionnel pour #18 si introuvable en Open-Access)
#   }
# ==============================================================================

CATALOG_18: List[Dict[str, Any]] = [
    # --- 1. DERMATOLOGIE ÉLÉMENTAIRE & URGENCES ---
    {
        "id": "C2-18-001", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Thorax / Dermatome",
        "titre": "Zona thoracique intercostal — vésicules groupées en bouquet sur base érythémateuse unilatérale",
        "diagnostics": ["Zona intercostal (réactivation VZV)", "Douleur thoracique pariétale d'origine zostérienne"],
        "ssp_codes": ["S2.12", "S2.5", "S5.2", "S6.9", "O7.6"],
        "queries": ["Herpes zoster", "shingles rash", "Herpes zoster back"],
    },
    {
        "id": "C2-18-002", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Lèvres / Visage",
        "titre": "Herpès labial (HSV-1) — bouquet de vésicules érosives sur base érythémateuse",
        "diagnostics": ["Herpès labial récurrent (HSV-1)", "Vésicules labiales infectieuses"],
        "ssp_codes": ["S1.7", "S6.9", "O7.6"],
        "queries": ["herpes labialis cold sore lip", "herpes simplex lip vesicles clinical"],
    },
    {
        "id": "C2-18-003", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Peau / Membres",
        "titre": "Pemphigoïde bulleuse — bulles tendues à contenu clair sur peau érythémateuse",
        "diagnostics": ["Pemphigoïde bulleuse (dermatose bulleuse auto-immune)", "Dermatose bulleuse du sujet âgé"],
        "ssp_codes": ["S6.9", "G9", "O3.4"],
        "queries": ["bullous pemphigoid skin blisters", "bullous pemphigoid clinical photo"],
    },
    {
        "id": "C2-18-004", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Peau / Membres inférieurs",
        "titre": "Vascularite leucocytoclasique / purpura infiltré palpable des membres inférieurs",
        "diagnostics": ["Vascularite leucocytoclasique / purpura rhumatoïde (IgA)", "Purpura vasculaire infiltré"],
        "ssp_codes": ["S6.2", "F2.19", "S4.3", "F2.24"],
        "queries": ["leukocytoclastic vasculitis purpura legs", "Henoch Schonlein purpura legs", "palpable purpura vasculitis"],
    },
    {
        "id": "C2-18-005", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Peau / Membres",
        "titre": "Livedo reticularis — maillage violacé vasculaire cutané",
        "diagnostics": ["Livedo reticularis / syndrome des antiphospholipides", "Vascularite / emboles de cholestérol"],
        "ssp_codes": ["S6.9", "S8.12", "F2.3", "F2.19"],
        "queries": ["Livedo reticularis", "livedo racemosa"],
    },
    {
        "id": "C2-18-006", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Face antérieure des tibias",
        "titre": "Érythème noueux — nodules dermo-hypodermiques érythémateux prétibiaux douloureux",
        "diagnostics": ["Érythème noueux (sarcoïdose, MICI, streptocoque, tuberculose)", "Panniculite septale"],
        "ssp_codes": ["S6.9", "S3.8", "F2.19", "G6"],
        "queries": ["File:Erythema nodosum.jpg", "Erythema nodosum leg"],
    },
    {
        "id": "C2-18-007", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Peau / Tronc ou membre",
        "titre": "Érythème migrant (borréliose de Lyme stade 1) — plaque annulaire à extension centrifuge",
        "diagnostics": ["Érythème migrant (maladie de Lyme / Borrelia burgdorferi)", "Morsure de tique"],
        "ssp_codes": ["S6.9", "G6", "G5"],
        "queries": ["erythema migrans Lyme bullseye rash", "erythema chronicum migrans skin"],
    },
    {
        "id": "C2-18-008", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Mains / Paumes",
        "titre": "Érythème polymorphe — lésions typiques en cocarde (cible à 3 zones)",
        "diagnostics": ["Érythème polymorphe (post-HSV / Mycoplasma)", "Lésions cutanées en cocarde"],
        "ssp_codes": ["S6.9", "O7.22", "G6"],
        "queries": ["erythema multiforme target lesions hand", "erythema multiforme palm clinical"],
    },
    {
        "id": "C2-18-009", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Peau / Muqueuses",
        "titre": "Syndrome de Stevens-Johnson / nécrolyse épidermique toxique (Lyell) — décollement bulleux et atteinte muqueuse",
        "diagnostics": ["Syndrome de Stevens-Johnson / Lyell (toxidermie grave)", "Urgence dermatologique bulleuse"],
        "ssp_codes": ["O7.22", "S6.9", "G6"],
        "queries": ["Stevens-Johnson syndrome", "Toxic epidermal necrolysis"],
    },
    {
        "id": "C2-18-010", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Coudes / Genoux / Peau",
        "titre": "Psoriasis en plaques — plaques érythémato-squameuses bien limitées à squames argentées",
        "diagnostics": ["Psoriasis vulgaire en plaques", "Rhumatisme psoriasique (signe cutané)"],
        "ssp_codes": ["S6.9", "G9", "S5.3"],
        "queries": ["Psoriasis", "Psoriasis vulgaris", "plaque psoriasis"],
    },
    {
        "id": "C2-18-011", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Peau / Lésion pigmentée",
        "titre": "Mélanome malin cutané — asymétrie, bords irréguliers, polychromie, diamètre > 6 mm (critères ABCDE)",
        "diagnostics": ["Mélanome cutané malin (ABCDE)", "Tumeur cutanée pigmentée suspecte"],
        "ssp_codes": ["S6.6", "S6.9", "O4.6", "O4.7"],
        "queries": ["File:Melanoma.jpg", "File:Melanoma (2).jpg", "Superficial spreading melanoma"],
    },
    {
        "id": "C2-18-012", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Visage / Peau photo-exposée",
        "titre": "Carcinome basocellulaire nodulaire — papule perlée à télangiectasies et ulcération centrale",
        "diagnostics": ["Carcinome basocellulaire (BCC)", "Tumeur cutanée maligne photo-induite"],
        "ssp_codes": ["S6.6", "S6.4", "O4.6"],
        "queries": ["basal cell carcinoma nose face clinical", "nodular basal cell carcinoma skin"],
    },
    {
        "id": "C2-18-013", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Peau photo-exposée / Main",
        "titre": "Carcinome épidermoïde cutané (spinocellulaire) — lésion bourgeonnante kératosique ulcérée",
        "diagnostics": ["Carcinome épidermoïde cutané (SCC)", "Complication cutanée chez patient immunosupprimé / transplanté"],
        "ssp_codes": ["S6.6", "O7.6", "O7.20"],
        "queries": ["squamous cell carcinoma skin clinical", "cutaneous squamous cell carcinoma hand"],
    },
    {
        "id": "C2-18-014", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Espaces interdigitaux / Poignet",
        "titre": "Gale humaine (scabiose) — sillons scabieux et vésicules perlées interdigitales",
        "diagnostics": ["Gale humaine (Sarcoptes scabiei)", "Prurit nocturne familial"],
        "ssp_codes": ["G9", "S6.9", "O7.24"],
        "queries": ["Scabies", "Sarcoptes scabiei rash"],
    },
    {
        "id": "C2-18-015", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Peau / Cuir chevelu",
        "titre": "Dermatophytose cutanée (tinea corporis) — plaque annulaire à bordure active vésiculo-squameuse",
        "diagnostics": ["Dermatophytose (herpès circiné / tinea corporis)", "Mycose cutanée superficielle"],
        "ssp_codes": ["S6.9", "G9", "S6.7"],
        "queries": ["Tinea corporis", "Ringworm", "Tinea capitis"],
    },
    {
        "id": "C2-18-016", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Jambe / Visage",
        "titre": "Érysipèle de jambe — placard érythémateux chaud, œdématié, douloureux à bordure nette (bourrelet)",
        "diagnostics": ["Érysipèle (dermohypodermite bactérienne aiguë streptococcique)", "Grosse jambe rouge aiguë fébrile"],
        "ssp_codes": ["S6.9", "G6", "S5.5", "F2.19"],
        "queries": ["Erysipelas", "Cellulitis leg"],
    },
    {
        "id": "C2-18-017", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Membre inférieur / Tissus mous",
        "titre": "Fasciite nécrosante — placards livides, bulles hémorragiques et nécrose cutanée (urgence chirurgicale)",
        "diagnostics": ["Fasciite nécrosante (dermohypodermite nécrosante)", "Choc septique / urgence chirurgicale"],
        "ssp_codes": ["F1.14", "G6", "S6.9", "F2.19"],
        "queries": ["Necrotizing fasciitis", "Fournier gangrene"],
    },
    {
        "id": "C2-18-018", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Peau / Lèvres / Visage",
        "titre": "Urticaire aiguë et angio-œdème facial — papules œdémateuses mobiles et œdème labial",
        "diagnostics": ["Urticaire aiguë / angio-œdème allergique ou bradykinique", "Anaphylaxie / intolérance alimentaire"],
        "ssp_codes": ["G9", "S6.9", "O7.7", "O7.22"],
        "queries": ["Urticaria", "Angioedema lip", "Angioedema"],
    },
    {
        "id": "C2-18-019", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Nuque / Plis axillaires",
        "titre": "Acanthosis nigricans — hyperpigmentation brunâtre veloutée et papillomateuse de la nuque",
        "diagnostics": ["Acanthosis nigricans (insulinorésistance / diabète type 2 / SOPK)", "Signe paranéoplasique si apparition brutale"],
        "ssp_codes": ["F2.9", "G10", "S4.5", "G16"],
        "queries": ["Acanthosis nigricans"],
    },
    {
        "id": "C2-18-020", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Paupières / Tendons",
        "titre": "Xanthélasma palpébral — plaques jaunâtres lipidiques périorbitaires (hypercholestérolémie)",
        "diagnostics": ["Xanthélasma palpébral (dyslipidémie)", "Hypercholestérolémie familiale / risque cardiovasculaire"],
        "ssp_codes": ["F2.13", "F2.2", "S1.22", "O4.7"],
        "queries": ["Xanthelasma", "Xanthoma"],
    },
    {
        "id": "C2-18-021", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Peau / Mains / Visage",
        "titre": "Vitiligo — macules achromiques dépigmentées bien limitées",
        "diagnostics": ["Vitiligo (dépigmentation auto-immune)", "Terrain auto-immun (thyroïdite, Biermer, diabète type 1)"],
        "ssp_codes": ["S6.9", "F2.14"],
        "queries": ["Vitiligo"],
    },
    {
        "id": "C2-18-022", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Cuir chevelu",
        "titre": "Pelade (alopécie areata) — plaque alopécique circonscrite non cicatricielle",
        "diagnostics": ["Pelade (alopécie areata auto-immune)", "Chute de cheveux localisée"],
        "ssp_codes": ["S6.7", "F2.14"],
        "queries": ["Alopecia areata"],
    },
    {
        "id": "C2-18-023", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Pied / Plante",
        "titre": "Mal perforant plantaire diabétique — ulcération indolore hyperkératosique sur point d'appui",
        "diagnostics": ["Mal perforant plantaire (neuropathie diabétique)", "Pied diabétique / ulcère neuropathique"],
        "ssp_codes": ["F2.9", "S6.4", "S7.9"],
        "queries": ["diabetic foot ulcer plantar neuropathic", "neuropathic foot ulcer diabetes"],
    },
    {
        "id": "C2-18-024", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Peau / Coudes / Fesses",
        "titre": "Dermatite herpétiforme de Duhring-Brocq — vésicules prurigineuses groupées (maladie cœliaque)",
        "diagnostics": ["Dermatite herpétiforme (manifestation cutanée de la maladie cœliaque)", "Intolérance au gluten"],
        "ssp_codes": ["S3.8", "O7.7", "G9"],
        "queries": ["Dermatitis herpetiformis"],
    },
    {
        "id": "C2-18-025", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Jambe / Peau",
        "titre": "Pyoderma gangrenosum — ulcération nécrotique douloureuse à bordure violacée surélevée (MICI)",
        "diagnostics": ["Pyoderma gangrenosum (manifestation extra-intestinale des MICI)", "Ulcère cutané neutrophilique"],
        "ssp_codes": ["S3.8", "S3.9", "S6.4", "F2.19"],
        "queries": ["Pyoderma gangrenosum"],
    },
    # --- 2. SIGNES SYSTÉMIQUES & UNGUÉAUX ---
    {
        "id": "C2-18-026", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Doigts / Ongles",
        "titre": "Hippocratisme digital (doigts en baguette de tambour, ongles en verre de montre)",
        "diagnostics": ["Hippocratisme digital (cancer bronchique, fibrose pulmonaire, cardiopathie cyanogène, cirrhose, MICI)", "Signe systémique cardio-respiratoire"],
        "ssp_codes": ["S2.2", "S2.4", "S2.5", "G16", "S2.7"],
        "queries": ["File:Clubbing2.JPG", "File:Nail clubbing.jpg", "Clubbing of fingers"],
    },
    {
        "id": "C2-18-027", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Ongles",
        "titre": "Hémorragies en flammèches sous-unguéales (signe périphérique d'endocardite infectieuse)",
        "diagnostics": ["Hémorragies en flammèches sous-unguéales (endocardite infectieuse / vascularite)", "Signe unguéal systémique"],
        "ssp_codes": ["G6", "F1.7", "F2.19", "S6.2"],
        "queries": ["Splinter hemorrhage", "Splinter haemorrhage"],
    },
    {
        "id": "C2-18-028", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Paumes / Pulpe digitale",
        "titre": "Nodules d'Osler et lésions de Janeway — signes cutanés périphériques d'endocardite infectieuse",
        "diagnostics": ["Nodules d'Osler (douloureux) / lésions de Janeway (macules indolores)", "Endocardite infectieuse"],
        "ssp_codes": ["G6", "F2.19", "F1.7"],
        "queries": ["Osler node", "Janeway lesion"],
    },
    {
        "id": "C2-18-029", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Visage / Joues",
        "titre": "Érythème malaire en aile de papillon (vespertilio) — lupus érythémateux systémique",
        "diagnostics": ["Érythème malaire (lupus érythémateux systémique)", "Photosensibilité auto-immune"],
        "ssp_codes": ["S6.9", "F2.19", "F2.24", "S5.3"],
        "queries": ["malar rash butterfly lupus face", "lupus erythematosus butterfly rash"],
    },
    {
        "id": "C2-18-030", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Mains / Articulations MCP-IPP",
        "titre": "Papules de Gottron sur les faces dorsales des articulations — dermatomyosite",
        "diagnostics": ["Papules de Gottron (dermatomyosite)", "Myopathie inflammatoire (myalgies + signes cutanés)"],
        "ssp_codes": ["S5.4", "S6.9", "F2.19"],
        "queries": ["Gottron papules dermatomyositis hands", "heliotrope rash dermatomyositis eyelids"],
    },
    {
        "id": "C2-18-031", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Mains / Doigts",
        "titre": "Sclérodactylie et phénomène de Raynaud — sclérodermie systémique (syndrome CREST)",
        "diagnostics": ["Sclérodactylie et phénomène de Raynaud (sclérodermie systémique)", "Dysphagie motrice associée (CREST)"],
        "ssp_codes": ["S2.9", "S8.12", "S5.5"],
        "queries": ["Sclerodactyly", "Raynaud phenomenon", "Raynaud's phenomenon"],
    },
    {
        "id": "C2-18-032", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Œil / Cornée",
        "titre": "Arc cornéen (gérontoxon) — anneau lipidique périlimbique (dyslipidémie avant 50 ans)",
        "diagnostics": ["Arc cornéen (hypercholestérolémie familiale si < 50 ans)", "Dépôt lipidique cornéen"],
        "ssp_codes": ["F2.13", "S1.23"],
        "queries": ["Arcus senilis", "Corneal arcus"],
    },
    {
        "id": "C2-18-033", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Cou / Yeux",
        "titre": "Goitre thyroïdien et orbitopathie dysthyroïdienne (exophtalmie de Basedow)",
        "diagnostics": ["Maladie de Basedow (hyperthyroïdie, goitre, exophtalmie)", "Dysthyroïdie / palpitations / perte de poids"],
        "ssp_codes": ["F2.14", "S2.11", "F1.7", "G16", "S2.9"],
        "queries": ["File:Proptosis and lid retraction from Graves' disease.jpg", "File:Struma 00a.jpg", "Exophthalmos Graves"],
    },
    {
        "id": "C2-18-034", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Abdomen / Visage",
        "titre": "Syndrome de Cushing — vergetures pourpres larges et faciès lunaire (hypercorticisme)",
        "diagnostics": ["Syndrome de Cushing (vergetures pourpres, faciès lunaire, HTA secondaire)", "Hypercorticisme endogène ou iatrogène"],
        "ssp_codes": ["F1.1", "F2.9", "G10", "S4.5", "F2.20"],
        "queries": ["Cushing syndrome", "Cushing's syndrome", "Striae Cushing"],
    },
    {
        "id": "C2-18-035", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Visage / Mains",
        "titre": "Acromégalie — épaississement des traits, prognathisme et élargissement des extrémités",
        "diagnostics": ["Acromégalie (adénome hypophysaire somatotrope)", "HTA secondaire / diabète / SAOS"],
        "ssp_codes": ["O2.1", "F1.1", "S2.1", "O7.23"],
        "queries": ["Acromegaly"],
    },
    {
        "id": "C2-18-036", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Thorax / Abdomen",
        "titre": "Angiomes stellaires et circulation collatérale abdominale (caput medusae) — insuffisance hépatocellulaire / HTP",
        "diagnostics": ["Cirrhose hépatique avec hypertension portale (angiomes stellaires, caput medusae)", "Hématémèse sur varices œsophagiennes / alcoolisme chronique"],
        "ssp_codes": ["S3.6", "S3.1", "S6.5", "S9.13"],
        "queries": ["Spider angioma", "Spider nevus", "Caput medusae"],
    },
    {
        "id": "C2-18-037", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Cou / Thorax supérieur",
        "titre": "Syndrome cave supérieur — œdème en pèlerine, turgescence jugulaire et circulation collatérale thoracique",
        "diagnostics": ["Syndrome cave supérieur (compression médiastinale tumorale)", "Urgence oncologique thoracique"],
        "ssp_codes": ["S2.4", "S2.5", "S2.2", "G16"],
        "queries": ["Superior vena cava syndrome", "Jugular venous distension"],
    },
    {
        "id": "C2-18-038", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Conjonctives / Peau",
        "titre": "Pâleur conjonctivale marquée — signe clinique d'anémie",
        "diagnostics": ["Pâleur conjonctivale (anémie ferriprive / hémorragie chronique)", "Bilan clinique de fatigue, syncope, palpitations, saignement"],
        "ssp_codes": ["G5", "F1.19", "S2.11", "S4.17", "S3.9"],
        "queries": ["Conjunctival pallor", "Anemia pallor"],
    },
    {
        "id": "C2-18-039", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Lèvres / Extrémités",
        "titre": "Cyanose centrale / périphérique — coloration bleuâtre des lèvres et des extrémités (hypoxémie)",
        "diagnostics": ["Cyanose (hypoxémie sévère, insuffisance respiratoire, choc cardiogénique)", "Détresse respiratoire / anomalie du rythme respiratoire"],
        "ssp_codes": ["S2.2", "S2.1", "F2.2", "S8.5"],
        "queries": ["Cyanosis", "Acrocyanosis"],
    },
    {
        "id": "C2-18-040", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Abdomen / Ombilic / Flancs",
        "titre": "Signe de Cullen / Grey-Turner — ecchymose péri-ombilicale ou des flancs (hémopéritoine / pancréatite nécrosante)",
        "diagnostics": ["Signe de Cullen / Grey-Turner (pancréatite aiguë hémorragique, GEU rompue, rupture AAA)", "Douleur abdominale aiguë grave"],
        "ssp_codes": ["S3.1", "S4.7", "S8.1"],
        "queries": ["Cullen's sign", "Grey Turner's sign"],
    },
    {
        "id": "C2-18-041", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Visage / Paupières",
        "titre": "Œdème périorbitaire matinal et anasarque — syndrome néphrotique (protéinurie massive)",
        "diagnostics": ["Syndrome néphrotique (protéinurie > 3.5 g/24h, œdèmes mous blancs)", "Insuffisance rénale / glomérulopathie"],
        "ssp_codes": ["F2.24", "F2.12", "S4.2"],
        "queries": ["Periorbital edema", "Nephrotic syndrome edema", "Pitting edema"],
    },
    {
        "id": "C2-18-042", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Gencives / Cavité buccale",
        "titre": "Hypertrophie gingivale diffuse — leucémie aiguë myéloïde (ou hyperplasie médicamenteuse)",
        "diagnostics": ["Infiltration gingivale leucémique (LAM M4/M5)", "Numération leucocytaire anormale / hyperleucocytose"],
        "ssp_codes": ["F2.5", "F2.3"],
        "queries": ["Gingival hyperplasia", "Gingival enlargement"],
    },
    {
        "id": "C2-18-043", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "palpation",
        "region": "Tempe / Artère temporale",
        "titre": "Artère temporale superficielle saillante, tortueuse et indurée — artérite à cellules géantes (Horton)",
        "diagnostics": ["Artérite à cellules géantes (maladie de Horton)", "Syndrome inflammatoire biologique majeur + céphalée temporale"],
        "ssp_codes": ["F2.19", "S7.6", "S1.23"],
        "queries": ["Temporal arteritis", "Giant cell arteritis"],
    },
    {
        "id": "C2-18-044", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "manoeuvres_speciales",
        "region": "Main / Avant-bras",
        "titre": "Signe de Trousseau (spasme carpopédal en main d'accoucheur) — hypocalcémie aiguë",
        "diagnostics": ["Hypocalcémie symptomatique (signe de Trousseau)", "Troubles électrolytiques majeurs"],
        "ssp_codes": ["F2.7", "S5.4"],
        "queries": ["Trousseau sign", "Carpopedal spasm"],
    },
    {
        "id": "C2-18-045", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Visage / Joues",
        "titre": "Érythrose faciale (pléthore) — polyglobulie (maladie de Vaquez)",
        "diagnostics": ["Polyglobulie primitive (maladie de Vaquez) ou secondaire", "Pléthore faciale et prurit aquagénique"],
        "ssp_codes": ["F2.22", "G9", "G1"],
        "queries": ["Polycythemia vera", "Facial plethora"],
    },
    # --- 3. ORL / BUCCAL / OCULAIRE ---
    {
        "id": "C2-18-046", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Cavité buccale / Langue",
        "titre": "Candidose oropharyngée (muguet buccal) — dépôts blanchâtres détachables sur muqueuse érythémateuse",
        "diagnostics": ["Candidose buccale (Candida albicans)", "Immunosuppression / corticoïdes inhalés / dysphagie"],
        "ssp_codes": ["O7.6", "S2.9", "S1.7"],
        "queries": ["Oral candidiasis", "Oral thrush"],
    },
    {
        "id": "C2-18-047", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Muqueuse buccale / Langue",
        "titre": "Leucoplasie orale et aphtes buccaux — plaques blanches non détachables / ulcérations à fond beurre frais",
        "diagnostics": ["Leucoplasie orale (lésion précancéreuse tabac-alcool)", "Aphtose buccale / maladie de Behçet"],
        "ssp_codes": ["S1.7", "S9.13", "O7.6"],
        "queries": ["oral leukoplakia tongue clinical", "aphthous ulcer mouth canker sore"],
    },
    {
        "id": "C2-18-048", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "manoeuvres_speciales",
        "region": "Oreille / Tympan",
        "titre": "Otoscopie — otite moyenne aiguë (tympan bombé, érythémateux, disparition du triangle lumineux)",
        "diagnostics": ["Otite moyenne aiguë purulente", "Otalgie fébrile pédiatrique ou adulte"],
        "ssp_codes": ["S1.11", "S1.12", "G6"],
        "queries": ["Acute otitis media", "Otitis media", "Tympanic membrane"],
    },
    {
        "id": "C2-18-049", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Œil / Conjonctive",
        "titre": "Hémorragie sous-conjonctivale et conjonctivite aiguë — œil rouge indolore vs hyperhémie diffuse",
        "diagnostics": ["Hémorragie sous-conjonctivale (HTA, toux, anticoagulants)", "Conjonctivite aiguë"],
        "ssp_codes": ["S1.21", "F1.1", "F2.3"],
        "queries": ["subconjunctival hemorrhage eye red", "bacterial conjunctivitis eye discharge"],
    },
    {
        "id": "C2-18-050", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "manoeuvres_speciales",
        "region": "Œil / Chambre antérieure",
        "titre": "Uvéite antérieure aiguë avec hypopion — niveau purulent déclive et cercle périkératique",
        "diagnostics": ["Uvéite antérieure aiguë avec hypopion (HLA-B27, Behçet, endophtalmie)", "Œil rouge douloureux avec baisse d'acuité visuelle"],
        "ssp_codes": ["S1.21", "S1.23", "F2.19"],
        "queries": ["hypopyon anterior uveitis eye", "anterior uveitis keratic precipitates eye"],
    },
    {
        "id": "C2-18-051", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "manoeuvres_speciales",
        "region": "Œil / Cornée",
        "titre": "Kératite dendritique herpétique (HSV) — ulcère arborescent coloré à la fluorescéine",
        "diagnostics": ["Kératite herpétique dendritique (contre-indication absolue aux corticoïdes locaux)", "Œil rouge douloureux"],
        "ssp_codes": ["S1.21", "S1.23", "S8.6"],
        "queries": ["herpes simplex dendritic keratitis fluorescein", "dendritic corneal ulcer fluorescein"],
    },
    {
        "id": "C2-18-052", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "manoeuvres_speciales",
        "region": "Fond d'œil / Papille optique",
        "titre": "Fond d'œil — œdème papillaire bilatéral de stase (hypertension intracrânienne)",
        "diagnostics": ["Œdème papillaire (HTIC, tumeur cérébrale, HTIC idiopathique)", "Drapeau rouge de céphalée et baisse visuelle"],
        "ssp_codes": ["S7.6", "S1.23", "F1.1", "F1.15"],
        "queries": ["Papilledema", "Papilloedema"],
    },
    {
        "id": "C2-18-053", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "manoeuvres_speciales",
        "region": "Fond d'œil / Rétine",
        "titre": "Fond d'œil — rétinopathie hypertensive (hémorragies en flammèches, nodules cotonneux, exsudats)",
        "diagnostics": ["Rétinopathie hypertensive (urgence hypertensive stade III-IV)", "Atteinte d'organe cible de l'HTA"],
        "ssp_codes": ["F1.1", "S1.23", "S7.6"],
        "queries": ["Hypertensive retinopathy"],
    },
    {
        "id": "C2-18-054", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "manoeuvres_speciales",
        "region": "Fond d'œil / Macula",
        "titre": "Fond d'œil — occlusion de l'artère centrale de la rétine (pâleur rétinienne et tache rouge cerise)",
        "diagnostics": ["Occlusion de l'artère centrale de la rétine (OACR — équivalent AVC)", "Cécité monoculaire brutale indolore"],
        "ssp_codes": ["S1.23", "F1.1", "F2.13"],
        "queries": ["central retinal artery occlusion cherry red spot", "CRAO fundus cherry red spot"],
    },
    {
        "id": "C2-18-055", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Yeux / Paupières / Pupilles",
        "titre": "Syndrome de Claude Bernard-Horner — ptosis modéré et myosis homolatéral (dissection carotidienne / Pancoast)",
        "diagnostics": ["Syndrome de Claude Bernard-Horner (ptosis, myosis, anhydrose)", "Dissection artérielle cervicale / tumeur apex pulmonaire"],
        "ssp_codes": ["S7.8", "S7.6", "S1.22", "F1.15"],
        "queries": ["Horner syndrome", "Horner's syndrome", "Anisocoria"],
    },
    # --- 4. OSTÉO-ARTICULAIRE / VASCULAIRE / NEURO / TRAUMA ---
    {
        "id": "C2-18-056", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Pied / Gros orteil / Mains",
        "titre": "Arthrite goutteuse aiguë (podagre) et tophus goutteux — tuméfaction érythémateuse hyperalgique MTP1",
        "diagnostics": ["Crise de goutte aiguë (podagre) et tophus chroniques", "Arthrite microcristalline"],
        "ssp_codes": ["S5.3", "S5.5", "F2.19"],
        "queries": ["Gout tophi", "Podagra gout", "Gout toe"],
    },
    {
        "id": "C2-18-057", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Mains / Doigts",
        "titre": "Polyarthrite rhumatoïde — déviation ulnaire en coup de vent, déformations en col de cygne et boutonnière",
        "diagnostics": ["Polyarthrite rhumatoïde évoluée", "Polyarthrite chronique déformante"],
        "ssp_codes": ["S5.3", "F2.19", "O3.6"],
        "queries": ["rheumatoid arthritis hands ulnar deviation", "rheumatoid arthritis swan neck deformity"],
    },
    {
        "id": "C2-18-058", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Mains / IPD-IPP",
        "titre": "Arthrose digitale — nodosités d'Heberden (IPD) et de Bouchard (IPP)",
        "diagnostics": ["Arthrose digitale (nodosités d'Heberden et Bouchard)", "Rhumatisme dégénératif"],
        "ssp_codes": ["S5.3", "O3.4"],
        "queries": ["Heberden's nodes", "Heberden nodes", "Bouchard's nodes"],
    },
    {
        "id": "C2-18-059", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Dos / Rachis dorsal",
        "titre": "Hypercyphose dorsale ostéoporotique (tassements vertébraux multiples)",
        "diagnostics": ["Ostéoporose sévère avec fractures-tassements vertébraux", "Densité osseuse basse / dorsalgie chronique"],
        "ssp_codes": ["F2.20", "S5.2", "O3.6"],
        "queries": ["Kyphosis", "Ankylosing spondylitis"],
    },
    {
        "id": "C2-18-060", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Membres inférieurs / Mollets",
        "titre": "Thrombose veineuse profonde (TVP) — asymétrie franche de circonférence, œdème et érythème unilatéral du mollet",
        "diagnostics": ["Thrombose veineuse profonde (TVP) du membre inférieur", "Grosse jambe douloureuse aiguë / risque d'EP"],
        "ssp_codes": ["S5.5", "F2.3", "S2.5", "O7.16"],
        "queries": ["Deep vein thrombosis", "DVT leg"],
    },
    {
        "id": "C2-18-061", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Pied / Orteils",
        "titre": "Gangrène sèche / ischémie critique chronique d'orteils — nécrose noire délimitée (AOMI stade IV)",
        "diagnostics": ["Gangrène ischémique (AOMI stade IV / embolie artérielle)", "Ischémie critique des membres inférieurs"],
        "ssp_codes": ["F1.14", "S8.12", "S5.5", "F2.9"],
        "queries": ["Dry gangrene", "Gangrene foot", "Gangrene toe"],
    },
    {
        "id": "C2-18-062", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Épaule",
        "titre": "Luxation antéro-interne d'épaule — signe de l'épaulette (saillie acromiale et vide sous-acromial)",
        "diagnostics": ["Luxation gléno-humérale antérieure (signe de l'épaulette)", "Traumatisme articulaire aigu"],
        "ssp_codes": ["S8.4", "S8.8", "O4.1"],
        "queries": ["Shoulder dislocation"],
    },
    {
        "id": "C2-18-063", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Abdomen / Thorax",
        "titre": "Signe de la ceinture de sécurité (seatbelt sign) — ecchymose linéaire abdominale/thoracique post-AVP",
        "diagnostics": ["Signe de la ceinture de sécurité (lésion viscérale creuse / mésentérique suspectée)", "Traumatisme abdominal ou thoracique fermé"],
        "ssp_codes": ["S8.1", "S8.11", "S8.10"],
        "queries": ["Seat belt sign", "Seatbelt sign"],
    },
    # --- 5. GYNÉCO / OBSTÉTRIQUE / PÉDIATRIE / PSYCHIATRIE / TROPICAL / MALADIES RARES ---
    {
        "id": "C2-18-064", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Pelvis / Périnée",
        "titre": "Prolapsus génital (cystocèle / hystérocèle) — extériorisation vaginale à l'effort de poussée",
        "diagnostics": ["Prolapsus utéro-vaginal / cystocèle", "Incontinence urinaire d'effort / relâchement pelvien"],
        "ssp_codes": ["S4.16", "S4.14", "O3.7"],
        "queries": ["Uterine prolapse", "Pelvic organ prolapse", "Cystocele"],
    },
    {
        "id": "C2-18-065", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Sein / Mamelon",
        "titre": "Mastite lactationale aiguë — placard érythémateux chaud et tendu du sein (allaitement)",
        "diagnostics": ["Mastite aiguë du post-partum (allaitement)", "Abcès du sein / engorgement mammaire"],
        "ssp_codes": ["O1.6", "O1.2", "G6"],
        "queries": ["Mastitis breast", "Lactational mastitis"],
    },
    {
        "id": "C2-18-066", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Visage / Joues",
        "titre": "Chloasma (mélasma / masque de grossesse) — hyperpigmentation symétrique médio-faciale",
        "diagnostics": ["Chloasma gravidique (mélasma)", "Suivi physiologique de grossesse / œstroprogestatifs"],
        "ssp_codes": ["O1.7", "O1.9", "S4.8"],
        "queries": ["Melasma", "Chloasma"],
    },
    {
        "id": "C2-18-067", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Cou / Membres pédiatriques",
        "titre": "Syndrome de Turner (cou palmé / pterygium colli) et rachitisme (genu varum)",
        "diagnostics": ["Syndrome de Turner (retard statural, impubérisme, variations développement sexuel)", "Retard staturo-pondéral / anomalies de croissance"],
        "ssp_codes": ["O2.1", "S4.1", "O1.3"],
        "queries": ["Turner syndrome", "Webbed neck", "Rickets bow legs"],
    },
    {
        "id": "C2-18-068", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Peau / Muqueuse jugale pédiatrique",
        "titre": "Rougeole (exanthème morbilliforme / signe de Koplik) et varicelle — maladies évitables par vaccination",
        "diagnostics": ["Rougeole (exanthème maculo-papuleux, taches de Koplik)", "Varicelle (vésicules d'âges différents) — intérêt vaccinal"],
        "ssp_codes": ["O2.4", "O4.2", "G6", "S6.9"],
        "queries": ["measles rash child clinical", "Koplik spots measles buccal", "chickenpox varicella vesicles child"],
    },
    {
        "id": "C2-18-069", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Nourrisson / Tonus",
        "titre": "Hypotonie axiale et périphérique du nourrisson (posture en grenouille / signe du foulard)",
        "diagnostics": ["Hypotonie musculaire néonatale / nourrisson (amyotrophie spinale, myopathie, trisomie 21)", "Retard de développement moteur"],
        "ssp_codes": ["O2.11", "O2.5", "O1.1"],
        "queries": ["Hypotonia infant", "Floppy infant"],
    },
    {
        "id": "C2-18-070", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Avant-bras / Poignets",
        "titre": "Cicatrices linéaires parallèles de scarifications de l'avant-bras (auto-agression non suicidaire)",
        "diagnostics": ["Scarifications cutanées (auto-agression / trouble borderline / risque suicidaire)", "Évaluation psychiatrique urgente"],
        "ssp_codes": ["S9.12", "S9.5", "S9.9", "O2.2"],
        "queries": ["Self-harm scars", "Self harm arm"],
    },
    {
        "id": "C2-18-071", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Main / Articulations MCP / Dents",
        "titre": "Signe de Russell (callosités dorsales des MCP) et érosions dentaires — troubles du comportement alimentaire (boulimie)",
        "diagnostics": ["Signe de Russell (vomissements provoqués répétés)", "Boulimie / anorexie mentale / vomissements chroniques"],
        "ssp_codes": ["O2.6", "S3.10", "G16"],
        "queries": ["Russell sign knuckles bulimia", "lanugo anorexia nervosa clinical"],
    },
    {
        "id": "C2-18-072", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Peau / Pied / Visage",
        "titre": "Larva migrans cutanée (sillon serpigineux prurigineux) — dermatose typique au retour de voyage tropical",
        "diagnostics": ["Larva migrans cutanée (ankylostome animal)", "Consultation post-voyage en pays tropical"],
        "ssp_codes": ["O7.1", "G9", "S6.9"],
        "queries": ["cutaneous larva migrans foot skin", "cutaneous leishmaniasis ulcer clinical"],
    },
    {
        "id": "C2-18-073", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Peau / Palais / Membres",
        "titre": "Sarcome de Kaposi — plaques et nodules violacés angiomateux (patient immunosupprimé / VIH)",
        "diagnostics": ["Sarcome de Kaposi (HHV-8 chez patient immunosupprimé)", "Infection opportuniste / VIH stade SIDA"],
        "ssp_codes": ["O7.6", "S6.9", "O7.20"],
        "queries": ["File:Kaposi's sarcoma.jpg", "File:Kaposis Lesion.jpg", "Kaposi sarcoma skin"],
    },
    {
        "id": "C2-18-074", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Tronc / Peau",
        "titre": "Neurofibromatose de type 1 (NF1) — taches café-au-lait multiples et neurofibromes cutanés",
        "diagnostics": ["Neurofibromatose de type 1 (maladie génétique rare autosomique dominante)", "Suspicion de maladie rare / conseil génétique"],
        "ssp_codes": ["O7.23", "O1.3", "O7.19", "S5.2"],
        "queries": ["neurofibromatosis type 1 cafe au lait spots", "cutaneous neurofibromas back NF1"],
    },
    {
        "id": "C2-18-075", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Gencives / Pupilles",
        "titre": "Liseré gingival de Burton (saturnisme) et myosis serré (intoxication opioïde)",
        "diagnostics": ["Intoxication chronique au plomb (liseré de Burton)", "Intoxication aiguë / empoisonnement"],
        "ssp_codes": ["O7.26", "F1.15", "S9.13"],
        "queries": ["Burton's line", "Burton line", "Miosis pupil"],
    },
    {
        "id": "C2-18-076", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Peau / Visage / Avant-bras",
        "titre": "Ecchymoses d'âges différents et lésions défensives — signes d'alerte de maltraitance / violence domestique",
        "diagnostics": ["Maltraitance de l'enfant ou de la personne âgée (ecchymoses sentinelles)", "Violence domestique / constat médico-légal"],
        "ssp_codes": ["O2.3", "O3.1", "O6.3", "O7.17", "O7.24"],
        "queries": ["Ecchymosis arm", "Bruise arm", "Hematoma arm"],
    },
    {
        "id": "C2-18-077", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Peau / Visage / Nez",
        "titre": "Rhinophyma et érythème palmaire — stigmates cutanés de consommation chronique d'alcool",
        "diagnostics": ["Alcoolodépendance chronique (rhinophyma, érythème palmaire)", "Usage non médical de substances / addictions"],
        "ssp_codes": ["S9.13", "S3.6", "S9.9"],
        "queries": ["Rhinophyma", "Palmar erythema"],
    },
    {
        "id": "C2-18-078", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Visage / Menton / Cou",
        "titre": "Hirsutisme facial (score de Ferriman-Gallwey) — hyperandrogénie / syndrome des ovaires polykystiques (SOPK)",
        "diagnostics": ["Syndrome des ovaires polykystiques (hirsutisme, troubles menstruels, infertilité)", "Hyperandrogénie"],
        "ssp_codes": ["S4.5", "S4.4", "S4.1"],
        "queries": ["Hirsutism", "Acne vulgaris"],
    },
    {
        "id": "C2-18-079", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Oropharynx / Cou",
        "titre": "Score de Mallampati élevé / cou court et rétrognathie — facteurs morphologiques de SAOS et d'intubation difficile",
        "diagnostics": ["Syndrome d'apnées obstructives du sommeil (SAOS)", "Évaluation pré-anesthésique des voies aériennes (Mallampati)"],
        "ssp_codes": ["S2.1", "G11", "O7.16", "S1.18"],
        "queries": ["Mallampati", "Retrognathia"],
    },
    {
        "id": "C2-18-080", "slot": "lesion_18", "modalite": "Photo_Clinique_Lesion", "onglet_ippa": "inspection",
        "region": "Visage / Cou",
        "titre": "Érythème facial vasomoteur / sueurs — bouffées de chaleur (ménopause / fièvre / syndrome carcinoïde)",
        "diagnostics": ["Bouffées vasomotrices de la ménopause", "Sueurs nocturnes / flush facial (remplacement photo réelle G1)"],
        "ssp_codes": ["G1", "S4.12", "G7"],
        "queries": ["File:Rosacea 01.jpg", "Rosacea face"],
    },
]

CATALOG_19: List[Dict[str, Any]] = [
    # --- 1. COMBLER LES 2 SSP MANQUANTS #19 (S8.2 et O7.10 -> 248/248 SSP) ---
    {
        "id": "C2-19-001", "slot": "paraclinique_19", "modalite": "RX", "domaine_19": "imagerie_classique",
        "region": "Thorax / Mains",
        "titre": "Radiographie thoracique — œdème pulmonaire lésionnel (SDRA) après inhalation de fumées / brûlure grave",
        "diagnostics": ["Inhalation de fumées / brûlure grave des voies aériennes", "Brûlure étendue ou lésion par le froid (bilan paraclinique)"],
        "ssp_codes": ["S8.2", "S2.2"],
        "queries": ["Pulmonary edema X-ray", "ARDS X-ray"],
    },
    {
        "id": "C2-19-002", "slot": "paraclinique_19", "modalite": "Endoscopie", "domaine_19": "endoscopie",
        "region": "Côlon / Geste invasif",
        "titre": "Coloscopie diagnostique et polypectomie — geste invasif nécessitant recueil du consentement éclairé",
        "diagnostics": ["Geste endoscopique invasif (information sur bénéfices, risques, alternatives)", "Consentement éclairé et évaluation pré-interventionnelle"],
        "ssp_codes": ["O7.10", "O7.16", "O4.6"],
        "queries": ["colonoscopy polyp snare polypectomy", "colon polyp endoscopy"],
    },
    # --- 2. IMAGERIE PAR POSITONS / MÉDECINE NUCLÉAIRE ---
    {
        "id": "C2-19-003", "slot": "paraclinique_19", "modalite": "Medecine_Nucleaire_TEP", "domaine_19": "medecine_nucleaire_tep",
        "region": "Corps entier / Ganglions",
        "titre": "TEP-FDG corps entier — hypermétabolisme ganglionnaire intense (lymphome de Hodgkin / LNH)",
        "diagnostics": ["Lymphome malin (bilan d'extension et réponse thérapeutique TEP-FDG)", "Adénopathies médiastinales et périphériques"],
        "ssp_codes": ["G8", "G6", "G16", "F2.5", "F2.19"],
        "queries": ["FDG PET lymphoma whole body", "PET CT Hodgkin lymphoma FDG"],
    },
    {
        "id": "C2-19-004", "slot": "paraclinique_19", "modalite": "Medecine_Nucleaire_TEP", "domaine_19": "medecine_nucleaire_tep",
        "region": "Thorax / Poumons",
        "titre": "TEP-CT au 18F-FDG — nodule/masse pulmonaire hypermétabolique (carcinome bronchique et bilan d'extension)",
        "diagnostics": ["Cancer bronchique primitif (stadification TEP-FDG)", "Nodule pulmonaire solitaire suspect"],
        "ssp_codes": ["S2.7", "S2.5", "G16", "O5.2"],
        "queries": ["FDG PET CT lung cancer", "PET scan lung carcinoma FDG"],
    },
    {
        "id": "C2-19-005", "slot": "paraclinique_19", "modalite": "Medecine_Nucleaire_TEP", "domaine_19": "medecine_nucleaire_tep",
        "region": "Aorte / Gros vaisseaux",
        "titre": "TEP-FDG — hyperfixation vasculaire diffuse de l'aorte et des troncs supra-aortiques (vascularite des gros vaisseaux)",
        "diagnostics": ["Artérite à cellules géantes / maladie de Takayasu (vascularite des gros vaisseaux)", "Fièvre prolongée inexpliquée / syndrome inflammatoire"],
        "ssp_codes": ["F2.19", "G6", "S7.6", "S5.4"],
        "queries": ["FDG PET vasculitis", "PET aortitis", "FDG PET sarcoidosis"],
    },
    {
        "id": "C2-19-006", "slot": "paraclinique_19", "modalite": "Medecine_Nucleaire_TEP", "domaine_19": "medecine_nucleaire_tep",
        "region": "Prostate / Pelvis",
        "titre": "TEP-PSMA au 68Ga — foyer prostatique et métastases ganglionnaires (cancer de la prostate)",
        "diagnostics": ["Adénocarcinome prostatique (bilan d'extension / récidive biochimique PSA)", "Médecine nucléaire oncologique"],
        "ssp_codes": ["S4.15", "S4.2", "S5.2", "O4.6"],
        "queries": ["PSMA PET prostate cancer", "Ga-68 PSMA PET CT"],
    },
    {
        "id": "C2-19-007", "slot": "paraclinique_19", "modalite": "Medecine_Nucleaire_TEP", "domaine_19": "medecine_nucleaire_tep",
        "region": "Poumons / Vascularisation",
        "titre": "Scintigraphie pulmonaire ventilation/perfusion (V/Q) — défects perfusionnels segmentaires sans défect ventilatoire (EP)",
        "diagnostics": ["Embolie pulmonaire (mismatch V/Q, grossesse ou insuffisance rénale)", "Dyspnée aiguë / douleur thoracique"],
        "ssp_codes": ["S2.2", "S2.5", "O1.4", "F2.12"],
        "queries": ["ventilation perfusion scan pulmonary embolism", "V/Q scan lung scintigraphy"],
    },
    {
        "id": "C2-19-008", "slot": "paraclinique_19", "modalite": "Medecine_Nucleaire_TEP", "domaine_19": "medecine_nucleaire_tep",
        "region": "Squelette corps entier",
        "titre": "Scintigraphie osseuse au Tc-99m — multiples foyers hyperfixants (métastases osseuses / maladie de Paget)",
        "diagnostics": ["Métastases osseuses diffuses (prostate, sein, poumon)", "Douleurs osseuses / dorsalgies inflammatoires"],
        "ssp_codes": ["S5.2", "S5.3", "F2.20", "G16"],
        "queries": ["bone scintigraphy metastases Tc-99m", "whole body bone scan metastases"],
    },
    {
        "id": "C2-19-009", "slot": "paraclinique_19", "modalite": "Medecine_Nucleaire_TEP", "domaine_19": "medecine_nucleaire_tep",
        "region": "Thyroïde",
        "titre": "Scintigraphie thyroïdienne au Tc-99m / I-123 — hyperfixation diffuse (Basedow) ou nodule autonome toxique",
        "diagnostics": ["Hyperthyroïdie (maladie de Basedow / adénome toxique)", "Nodule thyroïdien chaud vs froid"],
        "ssp_codes": ["F2.14", "S2.11", "F1.7", "G16"],
        "queries": ["Thyroid scintigraphy", "Thyroid scan"],
    },
    # --- 3. ANATOMOPATHOLOGIE / BIOPSIES / FROTTIS / SÉDIMENT / CRISTAUX ---
    {
        "id": "C2-19-010", "slot": "paraclinique_19", "modalite": "Anapath_Microscopie", "domaine_19": "anapath_biopsie_frottis",
        "region": "Sang périphérique",
        "titre": "Frottis sanguin — drépanocytes (hématies en faucille) dans la drépanocytose homozygote",
        "diagnostics": ["Drépanocytose (crise vaso-occlusive, anémie hémolytique)", "Hémoglobinopathie"],
        "ssp_codes": ["F2.4", "S5.5", "S2.5", "O7.23"],
        "queries": ["sickle cell peripheral blood smear", "sickle cell anemia blood film"],
    },
    {
        "id": "C2-19-011", "slot": "paraclinique_19", "modalite": "Anapath_Microscopie", "domaine_19": "anapath_biopsie_frottis",
        "region": "Sang périphérique / Moelle",
        "titre": "Frottis sanguin — myéloblastes avec corps d'Auer (leucémie aiguë myéloïde)",
        "diagnostics": ["Leucémie aiguë myéloïde (corps d'Auer pathognomoniques)", "Pancytopénie / hyperleucocytose"],
        "ssp_codes": ["F2.5", "F2.25", "G6", "G5"],
        "queries": ["Auer rod acute myeloid leukemia smear", "myeloblast Auer rod blood smear"],
    },
    {
        "id": "C2-19-012", "slot": "paraclinique_19", "modalite": "Anapath_Microscopie", "domaine_19": "anapath_biopsie_frottis",
        "region": "Sang périphérique (goutte épaisse / frottis)",
        "titre": "Frottis sanguin — trophozoïtes en bague de Plasmodium falciparum (paludisme)",
        "diagnostics": ["Paludisme à Plasmodium falciparum (urgence infectieuse au retour de zone d'endémie)", "Fièvre au retour de voyage tropical"],
        "ssp_codes": ["O7.1", "G6", "F2.25", "S6.5"],
        "queries": ["Plasmodium falciparum ring forms blood smear", "malaria trophozoites peripheral smear"],
    },
    {
        "id": "C2-19-013", "slot": "paraclinique_19", "modalite": "Anapath_Microscopie", "domaine_19": "anapath_biopsie_frottis",
        "region": "Sang périphérique",
        "titre": "Frottis sanguin — polynucléaire neutrophile hypersegmenté (> 5 lobes) dans l'anémie mégaloblastique (carence B12/folates)",
        "diagnostics": ["Anémie mégaloblastique (carence en vitamine B12 ou acide folique)", "Macrocytose / neuropathie / troubles cognitifs"],
        "ssp_codes": ["F2.4", "S7.7", "S7.9", "F1.9"],
        "queries": ["Hypersegmented neutrophil", "Megaloblastic anemia"],
    },
    {
        "id": "C2-19-014", "slot": "paraclinique_19", "modalite": "Anapath_Microscopie", "domaine_19": "anapath_biopsie_frottis",
        "region": "Sang périphérique",
        "titre": "Frottis sanguin — sphérocytes (sphérocytose héréditaire / anémie hémolytique auto-immune)",
        "diagnostics": ["Anémie hémolytique auto-immune (AHAI) ou sphérocytose héréditaire", "Ictère hémolytique / splénomégalie"],
        "ssp_codes": ["F2.4", "S6.5", "F2.17"],
        "queries": ["spherocytes peripheral blood smear", "hereditary spherocytosis blood film"],
    },
    {
        "id": "C2-19-015", "slot": "paraclinique_19", "modalite": "Anapath_Microscopie", "domaine_19": "anapath_biopsie_frottis",
        "region": "Ganglion lymphatique (H&E)",
        "titre": "Histopathologie ganglionnaire (H&E) — cellules de Reed-Sternberg binucléées (lymphome de Hodgkin)",
        "diagnostics": ["Lymphome de Hodgkin classique (cellules de Reed-Sternberg en œil de hibou)", "Adénopathie chronique / symptômes B"],
        "ssp_codes": ["G8", "G6", "G16", "G9"],
        "queries": ["Reed Sternberg cell Hodgkin lymphoma histology", "Hodgkin lymphoma H&E micrograph"],
    },
    {
        "id": "C2-19-016", "slot": "paraclinique_19", "modalite": "Anapath_Microscopie", "domaine_19": "anapath_biopsie_frottis",
        "region": "Poumon / Ganglion (H&E)",
        "titre": "Histopathologie (H&E) — granulome épithélioïde et gigantocellulaire (tuberculose / sarcoïdose)",
        "diagnostics": ["Granulome caséeux (tuberculose) vs non caséeux (sarcoïdose)", "Adénopathies hilaires / toux chronique"],
        "ssp_codes": ["S2.7", "G8", "G6", "F2.19"],
        "queries": ["Caseating granuloma", "Sarcoidosis granuloma", "Granuloma histology"],
    },
    {
        "id": "C2-19-017", "slot": "paraclinique_19", "modalite": "Anapath_Microscopie", "domaine_19": "anapath_biopsie_frottis",
        "region": "Rein / Glomérule (biopsie rénale)",
        "titre": "Biopsie rénale — glomérulonéphrite rapidement progressive (GNRP) avec croissant cellulaire extracapillaire",
        "diagnostics": ["Glomérulonéphrite rapidement progressive à croissants (ANCA, Goodpasture, lupus)", "Syndrome néphritique aigu / insuffisance rénale aiguë"],
        "ssp_codes": ["F2.12", "S4.3", "F2.24", "S4.2"],
        "queries": ["crescentic glomerulonephritis renal biopsy", "rapidly progressive glomerulonephritis crescent"],
    },
    {
        "id": "C2-19-018", "slot": "paraclinique_19", "modalite": "Anapath_Microscopie", "domaine_19": "anapath_biopsie_frottis",
        "region": "Tissu / Biopsie (Rouge Congo)",
        "titre": "Histopathologie (Rouge Congo en lumière polarisée) — dépôts amyloïdes à biréfringence vert pomme",
        "diagnostics": ["Amylose systémique (AL / AA / ATTR)", "Syndrome néphrotique / cardiomyopathie restrictive / maladie rare"],
        "ssp_codes": ["F2.24", "O7.23", "S2.4", "F2.12"],
        "queries": ["amyloidosis Congo red apple green birefringence", "amyloidosis Congo red polarized light"],
    },
    {
        "id": "C2-19-019", "slot": "paraclinique_19", "modalite": "Anapath_Microscopie", "domaine_19": "anapath_biopsie_frottis",
        "region": "Urines / Sédiment urinaire",
        "titre": "Sédiment urinaire microscopique — cylindres hématiques (hématurie glomérulaire) et cristaux d'oxalate de calcium",
        "diagnostics": ["Hématurie d'origine glomérulaire (cylindres hématiques, acanthocytes)", "Lithiase urinaire (cristaux d'oxalate / acide urique)"],
        "ssp_codes": ["S4.3", "F2.24", "F2.12", "S3.1"],
        "queries": ["red blood cell cast urine microscopy", "calcium oxalate crystals urine microscopy"],
    },
    {
        "id": "C2-19-020", "slot": "paraclinique_19", "modalite": "Anapath_Microscopie", "domaine_19": "anapath_biopsie_frottis",
        "region": "Liquide synovial (lumière polarisée)",
        "titre": "Ponction articulaire en lumière polarisée — cristaux d'urate monosodique (aiguilles, goutte) vs CPPD (rhomboïdes, chondrocalcinose)",
        "diagnostics": ["Goutte (cristaux MSU en aiguilles, biréfringence négative)", "Chondrocalcinose (cristaux CPPD rhomboïdes, biréfringence positive)"],
        "ssp_codes": ["S5.3", "F2.19", "S5.5"],
        "queries": ["monosodium urate crystals polarized light gout", "calcium pyrophosphate crystals CPPD synovial"],
    },
    # --- 4. ENDOSCOPIES ---
    {
        "id": "C2-19-021", "slot": "paraclinique_19", "modalite": "Endoscopie", "domaine_19": "endoscopie",
        "region": "Estomac / Duodénum (OGD)",
        "titre": "Œsogastroduodénoscopie (OGD) — ulcère gastrique hémorragique (classification de Forrest)",
        "diagnostics": ["Ulcère gastro-duodénal (AINS / Helicobacter pylori)", "Hématémèse / méléna / douleur épigastrique"],
        "ssp_codes": ["S3.6", "S3.1", "S3.9", "F2.4"],
        "queries": ["Gastric ulcer endoscopy", "Peptic ulcer endoscopy", "Duodenal ulcer endoscopy"],
    },
    {
        "id": "C2-19-022", "slot": "paraclinique_19", "modalite": "Endoscopie", "domaine_19": "endoscopie",
        "region": "Œsophage (OGD)",
        "titre": "Œsogastroduodénoscopie (OGD) — œsophagite peptique et endobrachyœsophage (œsophage de Barrett)",
        "diagnostics": ["Œsophagite de reflux / œsophage de Barrett (métaplasie intestinale)", "Pyrosis chronique / dysphagie"],
        "ssp_codes": ["S2.8", "S2.9", "S2.5"],
        "queries": ["Barrett esophagus endoscopy", "reflux esophagitis endoscopy Los Angeles"],
    },
    {
        "id": "C2-19-023", "slot": "paraclinique_19", "modalite": "Endoscopie", "domaine_19": "endoscopie",
        "region": "Côlon (Coloscopie)",
        "titre": "Coloscopie — adénocarcinome colorectal sténosant et rectocolite hémorragique (muqueuse ulcérée hémorragique)",
        "diagnostics": ["Cancer colorectal (rectorragies, anémie ferriprive, dépistage)", "MICI (rectocolite hémorragique / maladie de Crohn)"],
        "ssp_codes": ["S3.9", "S3.8", "F2.8", "O4.6"],
        "queries": ["colon cancer colonoscopy adenocarcinoma", "ulcerative colitis colonoscopy mucosa"],
    },
    {
        "id": "C2-19-024", "slot": "paraclinique_19", "modalite": "Endoscopie", "domaine_19": "endoscopie",
        "region": "Bronches (Bronchoscopie)",
        "titre": "Bronchoscopie souple — tumeur endobronchique bourgeonnante obstruant la lumière bronchique",
        "diagnostics": ["Carcinome bronchique endobronchique", "Hémoptysie / toux persistante / atélectasie"],
        "ssp_codes": ["S2.7", "S2.6", "S2.2"],
        "queries": ["Bronchoscopy", "Bronchoscopy tumor"],
    },
    {
        "id": "C2-19-025", "slot": "paraclinique_19", "modalite": "Endoscopie", "domaine_19": "endoscopie",
        "region": "Vessie (Cystoscopie)",
        "titre": "Cystoscopie — tumeur papillaire urothéliale de vessie (bilan d'hématurie macroscopique)",
        "diagnostics": ["Carcinome urothélial de vessie (hématurie indolore)", "Bilan urologique d'hématurie"],
        "ssp_codes": ["S4.3", "S4.15", "S9.13"],
        "queries": ["Cystoscopy", "Bladder tumor cystoscopy"],
    },
    # --- 5. EXPLORATIONS FONCTIONNELLES & TRACÉS ---
    {
        "id": "C2-19-026", "slot": "paraclinique_19", "modalite": "ECG/Fonctionnel", "domaine_19": "fonctionnel_traces",
        "region": "Cœur (ECG 12 dérivations)",
        "titre": "ECG 12 dérivations — infarctus du myocarde avec sus-décalage du segment ST (STEMI antérieur/inférieur)",
        "diagnostics": ["Syndrome coronarien aigu avec sus-décalage ST (STEMI)", "Urgence cardiologique / troponine élevée"],
        "ssp_codes": ["S2.5", "S2.4", "F2.2", "F1.19"],
        "queries": ["anterior STEMI 12 lead ECG", "inferior STEMI ECG 12 lead"],
    },
    {
        "id": "C2-19-027", "slot": "paraclinique_19", "modalite": "ECG/Fonctionnel", "domaine_19": "fonctionnel_traces",
        "region": "Cœur (ECG 12 dérivations)",
        "titre": "ECG 12 dérivations — fibrillation auriculaire (rythme irrégulièrement irrégulier sans onde P) et flutter",
        "diagnostics": ["Fibrillation auriculaire (FA) / flutter auriculaire", "Palpitations / pouls irrégulier / risque thromboembolique"],
        "ssp_codes": ["S2.11", "F1.7", "F1.19", "S2.4"],
        "queries": ["atrial fibrillation 12 lead ECG", "atrial flutter sawtooth ECG"],
    },
    {
        "id": "C2-19-028", "slot": "paraclinique_19", "modalite": "ECG/Fonctionnel", "domaine_19": "fonctionnel_traces",
        "region": "Cœur (ECG 12 dérivations)",
        "titre": "ECG 12 dérivations — tachycardie ventriculaire monomorphe à complexes QRS larges",
        "diagnostics": ["Tachycardie ventriculaire (TV) — urgence rythmique vitale", "Syncope / mort subite / cardiopathie ischémique"],
        "ssp_codes": ["F1.7", "F1.19", "G14", "S2.11"],
        "queries": ["ventricular tachycardia 12 lead ECG", "monomorphic ventricular tachycardia ECG"],
    },
    {
        "id": "C2-19-029", "slot": "paraclinique_19", "modalite": "ECG/Fonctionnel", "domaine_19": "fonctionnel_traces",
        "region": "Cœur (ECG 12 dérivations)",
        "titre": "ECG 12 dérivations — bloc auriculo-ventriculaire complet (BAV 3e degré avec dissociation AV)",
        "diagnostics": ["BAV complet du 3e degré (indication pacemaker)", "Bradycardie sévère / syncope d'Adams-Stokes"],
        "ssp_codes": ["F1.7", "F1.19", "F1.15"],
        "queries": ["Third degree AV block", "Complete heart block ECG", "AV block ECG"],
    },
    {
        "id": "C2-19-030", "slot": "paraclinique_19", "modalite": "ECG/Fonctionnel", "domaine_19": "fonctionnel_traces",
        "region": "Cœur (ECG 12 dérivations)",
        "titre": "ECG 12 dérivations — syndrome de Brugada type 1 (sus-décalage ST en dôme en V1-V2) et syndrome du QT long",
        "diagnostics": ["Syndrome de Brugada / canalopathie héréditaire", "Syncope rythmique / prévention mort subite du sujet jeune"],
        "ssp_codes": ["F1.19", "G14", "O7.23", "F1.7"],
        "queries": ["Brugada syndrome type 1 ECG", "long QT syndrome torsades de pointes ECG"],
    },
    {
        "id": "C2-19-031", "slot": "paraclinique_19", "modalite": "ECG/Fonctionnel", "domaine_19": "fonctionnel_traces",
        "region": "Cœur (ECG 12 dérivations)",
        "titre": "ECG 12 dérivations — hyperkaliémie sévère (ondes T amples pointues symétriques, élargissement QRS)",
        "diagnostics": ["Hyperkaliémie menaçante (urgence vitale — gluconate de calcium IV)", "Troubles électrolytiques / insuffisance rénale aiguë"],
        "ssp_codes": ["F2.7", "F2.12", "S4.2", "F1.7"],
        "queries": ["hyperkalemia peaked T waves ECG", "hyperkalemia 12 lead ECG"],
    },
    {
        "id": "C2-19-032", "slot": "paraclinique_19", "modalite": "ECG/Fonctionnel", "domaine_19": "fonctionnel_traces",
        "region": "Cœur (ECG 12 dérivations)",
        "titre": "ECG 12 dérivations — péricardite aiguë (sus-décalage ST diffus concave et sous-décalage PQ) / EP (S1Q3T3)",
        "diagnostics": ["Péricardite aiguë (douleur thoracique positionnelle)", "Embolie pulmonaire (aspect S1Q3T3, tachycardie sinusale)"],
        "ssp_codes": ["S2.5", "S2.4", "S2.2"],
        "queries": ["Pericarditis ECG", "Pulmonary embolism ECG"],
    },
    {
        "id": "C2-19-033", "slot": "paraclinique_19", "modalite": "ECG/Fonctionnel", "domaine_19": "fonctionnel_traces",
        "region": "Poumons (EFR / Spirométrie)",
        "titre": "Spirométrie / courbe débit-volume — syndrome obstructif (BPCO/asthme, courbe expiratoire concave) vs restrictif",
        "diagnostics": ["Syndrome ventilatoire obstructif (VEMS/CVF < 0.70, BPCO, asthme)", "Explorations fonctionnelles respiratoires (EFR)"],
        "ssp_codes": ["S2.2", "S2.3", "S2.7", "S9.13"],
        "queries": ["File:Flow-volume-loop.png", "Flow volume loop obstructive", "Spirometry obstructive curve"],
    },
    {
        "id": "C2-19-034", "slot": "paraclinique_19", "modalite": "ECG/Fonctionnel", "domaine_19": "fonctionnel_traces",
        "region": "Cerveau (EEG)",
        "titre": "Électroencéphalogramme (EEG) — bouffées de pointes-ondes généralisées à 3 Hz (épilepsie absence / crise généralisée)",
        "diagnostics": ["Épilepsie absence (pointes-ondes synchrones 3 Hz) / état de mal épileptique", "Crise convulsive / perte de conscience"],
        "ssp_codes": ["S7.4", "F1.15", "F1.19", "O2.10"],
        "queries": ["Absence seizure EEG", "Spike and wave EEG", "EEG seizure"],
    },
    {
        "id": "C2-19-035", "slot": "paraclinique_19", "modalite": "ECG/Fonctionnel", "domaine_19": "fonctionnel_traces",
        "region": "Oreille interne / Audition (Audiogramme)",
        "titre": "Audiogramme tonal — surdité de perception (presbyacousie / encoche à 4000 Hz) vs surdité de transmission",
        "diagnostics": ["Hypoacousie neurosensorielle (presbyacousie, traumatisme sonore) vs transmission", "Bilan ORL de baisse auditive / acouphènes"],
        "ssp_codes": ["S1.12", "S1.13", "S7.5", "O3.6"],
        "queries": ["audiogram sensorineural hearing loss 4000 Hz", "audiogram conductive hearing loss"],
    },
]


def strip_html(raw: str) -> str:
    if not raw:
        return ""
    text = re.sub(r"<[^>]+>", " ", str(raw))
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:180]


def norm_key(text: str) -> str:
    s = unicodedata.normalize("NFD", str(text or "").lower())
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def extract_wiki_filename(url_or_title: str) -> str:
    s = urllib.parse.unquote(str(url_or_title or "").strip())
    if not s:
        return ""
    m = re.search(r"File:([^#?&/]+)", s, flags=re.IGNORECASE)
    if m:
        return m.group(1).replace(" ", "_").lower()
    if "upload.wikimedia.org" in s.lower():
        base = s.split("?")[0].rstrip("/").split("/")[-1]
        if re.match(r"^\d+px-", base):
            parts = s.split("?")[0].rstrip("/").split("/")
            if len(parts) >= 2:
                base = parts[-2]
        return base.replace(" ", "_").lower()
    return ""


_API_LOCK = threading.Lock()
_LAST_API_TS = 0.0
_VERIFY_LOCK = threading.Lock()
_LAST_VERIFY_TS = 0.0


def _throttle_api(min_interval: float = 0.25) -> None:
    global _LAST_API_TS
    with _API_LOCK:
        now = time.monotonic()
        wait = min_interval - (now - _LAST_API_TS)
        if wait > 0:
            time.sleep(wait)
        _LAST_API_TS = time.monotonic()


def _throttle_verify(min_interval: float = 0.35) -> None:
    global _LAST_VERIFY_TS
    with _VERIFY_LOCK:
        now = time.monotonic()
        wait = min_interval - (now - _LAST_VERIFY_TS)
        if wait > 0:
            time.sleep(wait)
        _LAST_VERIFY_TS = time.monotonic()


def http_get_json(url: str, timeout: float = 20.0, retries: int = 4) -> Optional[Dict[str, Any]]:
    for attempt in range(retries):
        _throttle_api(0.25)
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                if resp.status == 200:
                    return json.loads(resp.read().decode("utf-8", errors="replace"))
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                ra = e.headers.get("Retry-After") if e.headers else None
                delay = float(ra) if (ra and ra.isdigit()) else (2.0 * (attempt + 1))
                time.sleep(min(delay, 10.0))
                continue
            return None
        except Exception:
            if attempt < retries - 1:
                time.sleep(1.5 * (attempt + 1))
                continue
            return None
    return None


def verify_image_url(url: str, timeout: float = 15.0) -> Tuple[bool, str, int]:
    """Vérifie HTTP 200/206 + Content-Type image/jpeg|png|webp (HEAD puis fallback GET Range)."""
    if ".svg" in url.lower():
        return False, "", 0
    for method in ("HEAD", "GET"):
        for attempt in range(3):
            _throttle_verify(0.30)
            headers = {"User-Agent": USER_AGENT}
            if method == "GET":
                headers["Range"] = "bytes=0-1023"
            req = urllib.request.Request(url, headers=headers, method=method)
            try:
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    code = resp.status
                    ctype = str(resp.headers.get("Content-Type") or "").split(";")[0].strip().lower()
                    if code in (200, 206) and ctype.startswith(ALLOWED_CONTENT_PREFIXES):
                        return True, ctype, code
                    break
            except urllib.error.HTTPError as e:
                if e.code in (429, 503) and attempt < 2:
                    ra = e.headers.get("Retry-After") if e.headers else None
                    delay = float(ra) if (ra and ra.isdigit()) else (2.5 * (attempt + 1))
                    time.sleep(min(delay, 10.0))
                    continue
                if method == "HEAD" and e.code in (403, 405, 501):
                    break
                return False, "", e.code
            except Exception:
                if attempt < 2:
                    time.sleep(1.0)
                    continue
                break
    return False, "", 0


def parse_license(extmeta: Dict[str, Any]) -> Optional[str]:
    short = strip_html((extmeta.get("LicenseShortName") or {}).get("value", ""))
    usage = strip_html((extmeta.get("UsageTerms") or {}).get("value", ""))
    lic_url = strip_html((extmeta.get("LicenseUrl") or {}).get("value", ""))
    combined = f"{short} | {usage} | {lic_url}"
    if not short and not usage:
        return None
    if FORBIDDEN_LICENSE_RE.search(combined):
        return None
    if not ALLOWED_LICENSE_RE.search(combined):
        return None
    return short or usage


def search_wikimedia_candidates(query: str, is_slot_18: bool) -> List[Dict[str, Any]]:
    is_exact_file = query.strip().startswith("File:")
    if is_exact_file:
        params = {
            "action": "query",
            "titles": query.strip(),
            "prop": "imageinfo",
            "iiprop": "url|extmetadata|mime|size",
            "iiurlwidth": "1280",
            "format": "json",
        }
    else:
        params = {
            "action": "query",
            "generator": "search",
            "gsrnamespace": "6",
            "gsrsearch": f"{query} filetype:bitmap",
            "gsrlimit": "12",
            "prop": "imageinfo",
            "iiprop": "url|extmetadata|mime|size",
            "iiurlwidth": "1280",
            "format": "json",
        }
    url = f"{WIKIMEDIA_API}?{urllib.parse.urlencode(params)}"
    data = http_get_json(url)
    if not data:
        return []
    pages = (data.get("query") or {}).get("pages") or {}
    cands: List[Dict[str, Any]] = []
    q_tokens = {t for t in norm_key(query).split() if len(t) >= 3}
    noise_re = NOISE_RE_STRICT_18 if is_slot_18 else NOISE_RE_19

    for page in pages.values():
        title = str(page.get("title") or "")
        if ".svg" in title.lower():
            continue
        infos = page.get("imageinfo") or []
        if not infos:
            continue
        ii = infos[0]
        mime = str(ii.get("mime") or "").lower()
        if mime not in ALLOWED_MIMES:
            continue

        width = int(ii.get("width") or 0)
        height = int(ii.get("height") or 0)
        if width < 320 or height < 220:
            continue
        ratio = width / float(height) if height else 0.0
        if ratio < 0.25 or ratio > 3.8:
            continue

        ext = ii.get("extmetadata") or {}
        licence = parse_license(ext)
        if not licence:
            continue

        desc = strip_html((ext.get("ImageDescription") or {}).get("value", ""))
        obj_name = strip_html((ext.get("ObjectName") or {}).get("value", ""))
        if noise_re.search(title) or noise_re.search(obj_name):
            continue
        if is_slot_18 and re.search(
            r"\b(schematic|diagram|vector|illustration|drawing|cartoon|infographic|chart|graph|plot|sketch)\b",
            desc,
            re.I,
        ):
            continue

        orig_url = str(ii.get("url") or "").split("?")[0]
        thumb_url = str(ii.get("thumburl") or "").split("?")[0]
        if ".svg" in orig_url.lower():
            continue
        if (width > 2400 or height > 2400) and thumb_url and thumb_url.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            direct_url = thumb_url
            out_w = int(ii.get("thumbwidth") or width)
            out_h = int(ii.get("thumbheight") or height)
        else:
            direct_url = orig_url
            out_w, out_h = width, height

        if not direct_url.startswith("https://") or ".svg" in direct_url.lower():
            continue

        author = strip_html((ext.get("Artist") or {}).get("value", "")) or "Wikimedia Commons contributor"
        source_url = str(ii.get("descriptionurl") or f"https://commons.wikimedia.org/wiki/{urllib.parse.quote(title.replace(' ', '_'))}")

        # Score de pertinence lexicale + qualité
        text_norm = norm_key(f"{title} {obj_name} {desc}")
        tok_hits = sum(1 for t in q_tokens if t in text_norm)
        score = tok_hits * 10
        if is_exact_file:
            score += 50
        if mime == "image/jpeg" and is_slot_18:
            score += 6  # Les photos cliniques réelles sont très majoritairement en JPEG
        if 500 <= out_w <= 2000:
            score += 4

        cands.append(
            {
                "title": title,
                "url": direct_url,
                "source_url": source_url,
                "licence": licence,
                "auteur": author,
                "mime": mime,
                "dimensions": f"{out_w}x{out_h}",
                "wiki_file": extract_wiki_filename(title) or extract_wiki_filename(direct_url),
                "score": score,
            }
        )

    cands.sort(key=lambda x: (-x["score"], x["title"]))
    return cands


def acquire_spec(
    spec: Dict[str, Any],
    used_urls: Set[str],
    used_files: Set[str],
    lock: threading.Lock,
) -> Tuple[Optional[Dict[str, Any]], str]:
    is_slot_18 = spec["slot"] == "lesion_18"
    for q in spec["queries"]:
        cands = search_wikimedia_candidates(q, is_slot_18=is_slot_18)
        for cand in cands[:6]:
            u = cand["url"]
            wf = cand["wiki_file"]
            with lock:
                if u in used_urls or (wf and wf in used_files):
                    continue
            ok, ctype, code = verify_image_url(u)
            if not ok:
                continue
            with lock:
                if u in used_urls or (wf and wf in used_files):
                    continue
                used_urls.add(u)
                if wf:
                    used_files.add(wf)
            entry = {
                "id": spec["id"],
                "slot": spec["slot"],
                "source_corpus": "Wikimedia_Commons_OpenAccess_C2",
                "chemin_ou_url": u,
                "source_url": cand["source_url"],
                "modalite": spec["modalite"],
                "domaine_19": spec.get("domaine_19", ""),
                "onglet_ippa": spec.get("onglet_ippa", "inspection"),
                "type_comparaison": "pathologique_brut",
                "ssp_rattaches": spec["ssp_codes"],
                "diagnostics_rattaches": spec["diagnostics"],
                "titre": spec["titre"],
                "licence": cand["licence"],
                "auteur": cand["auteur"],
                "region": spec["region"],
                "http_verified": True,
                "http_code": code,
                "content_type": ctype,
                "dimensions": cand["dimensions"],
                "query_matched": q,
                "wiki_title": cand["title"],
            }
            return entry, "OK"
    return None, "NOT_FOUND"


def main() -> int:
    inv = json.loads(INVENTAIRE_PATH.read_text(encoding="utf-8"))
    existing_cliches = inv.get("cliches", [])

    # Charger le cache existant s'il existe
    cached_by_id: Dict[str, Dict[str, Any]] = {}
    if CACHE_PATH.exists():
        try:
            old_cache = json.loads(CACHE_PATH.read_text(encoding="utf-8"))
            for item in old_cache.get("cliches", []):
                if item.get("http_verified") and item.get("chemin_ou_url") and ".svg" not in item["chemin_ou_url"].lower():
                    cached_by_id[item["id"]] = item
        except Exception:
            pass

    used_urls: Set[str] = set()
    used_files: Set[str] = set()
    for c in existing_cliches:
        u = str(c.get("chemin_ou_url") or "")
        if u.startswith("http"):
            used_urls.add(u)
            wf = extract_wiki_filename(u)
            if wf:
                used_files.add(wf)
        su = str(c.get("source_url") or "")
        wf2 = extract_wiki_filename(su)
        if wf2:
            used_files.add(wf2)

    for item in cached_by_id.values():
        used_urls.add(item["chemin_ou_url"])
        wf = extract_wiki_filename(item.get("wiki_title") or item["chemin_ou_url"])
        if wf:
            used_files.add(wf)

    all_specs = CATALOG_18 + CATALOG_19
    results: List[Dict[str, Any]] = []
    missing: List[Dict[str, Any]] = []
    lock = threading.Lock()

    t0 = time.monotonic()
    for idx, spec in enumerate(all_specs, start=1):
        sid = spec["id"]
        if sid in cached_by_id:
            # Mettre à jour les métadonnées SSP/titre/domaine sans re-requêter le réseau
            item = dict(cached_by_id[sid])
            item["ssp_rattaches"] = spec["ssp_codes"]
            item["diagnostics_rattaches"] = spec["diagnostics"]
            item["titre"] = spec["titre"]
            item["region"] = spec["region"]
            item["modalite"] = spec["modalite"]
            item["domaine_19"] = spec.get("domaine_19", "")
            item["onglet_ippa"] = spec.get("onglet_ippa", "inspection")
            results.append(item)
            continue

        entry, status = acquire_spec(spec, used_urls, used_files, lock)
        if entry:
            results.append(entry)
            print(f"[{idx:03d}/{len(all_specs)}] OK   {sid} ({spec['slot']}) -> {entry['wiki_title'][:60]} [{entry['content_type']}]", flush=True)
        else:
            missing.append(spec)
            print(f"[{idx:03d}/{len(all_specs)}] MISS {sid} ({spec['slot']}) -> {spec['titre'][:60]}", flush=True)

        # Sauvegarde incrémentale tous les 10 items
        if idx % 10 == 0:
            _write_cache(results, missing)

    _write_cache(results, missing)
    elapsed = time.monotonic() - t0
    n18 = sum(1 for r in results if r["slot"] == "lesion_18")
    n19 = sum(1 for r in results if r["slot"] == "paraclinique_19")
    print(
        f"\n[DONE] Acquisition Chantier 2 terminée en {elapsed:.1f}s : "
        f"{len(results)}/{len(all_specs)} acquis (100% HTTP 200 bitmap) — "
        f"#18={n18}/{len(CATALOG_18)}, #19={n19}/{len(CATALOG_19)}, manquants={len(missing)}."
    )
    return 0


def _write_cache(results: List[Dict[str, Any]], missing: List[Dict[str, Any]]) -> None:
    doc = {
        "_meta": {
            "version": "2.0.0",
            "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "total_acquis": len(results),
            "acquis_18": sum(1 for r in results if r["slot"] == "lesion_18"),
            "acquis_19": sum(1 for r in results if r["slot"] == "paraclinique_19"),
            "manquants": [m["id"] for m in missing],
        },
        "cliches": results,
        "manquants_details": [
            {
                "id": m["id"],
                "slot": m["slot"],
                "ssp_codes": m["ssp_codes"],
                "onglet_ippa": m.get("onglet_ippa", "inspection"),
                "titre": m["titre"],
                "diagnostics": m["diagnostics"],
                "region": m["region"],
            }
            for m in missing
        ],
    }
    CACHE_PATH.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
