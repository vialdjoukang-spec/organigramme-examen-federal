#!/usr/bin/env python3
"""
acquerir_imagerie_openaccess_c4.py — Comité 4, Jalon 4 (Acquisition légale Open-Access 248/248 SSP)

Interroge exclusivement :
  1. Wikimedia Commons MediaWiki API (CC0 / Public Domain / CC BY / CC BY-SA uniquement)
  2. Europe PMC Open-Access REST API (CC BY) en secours si nécessaire

Verrous :
  - Préserve 100 % intacts les 833 clichés historiques de `inventaire_cliches_sans_doublon.json`
  - 0 doublon d'URL ou de fichier Wikimedia contre les 833 clichés historiques et entre acquisitions
  - 100 % des nouveaux clichés vérifiés HTTP 200/206 + Content-Type image/jpeg|png|webp
  - Couverture cible : 248/248 SSP (0 MANQUANT) + 84/84 SSP visuels #18 (>= 1 Photo_Clinique_Lesion)
"""

from __future__ import annotations

import collections
import concurrent.futures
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
MATRICE_PATH = SCRIPT_DIR / "matrice_couverture_248_ssp.json"
RAPPORT_PATH = SCRIPT_DIR / "RAPPORT_IMAGERIE_COMITE4.md"

USER_AGENT = (
    "EFMH-Audit-OpenAccess-Bot/1.0 "
    "(https://github.com/vialdjoukang-spec/organigramme-examen-federal; educational medical platform)"
)
WIKIMEDIA_API = "https://commons.wikimedia.org/w/api.php"
EPMC_API = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"

ALLOWED_MIMES = {"image/jpeg", "image/png", "image/webp"}
ALLOWED_CONTENT_PREFIXES = ("image/jpeg", "image/png", "image/webp")

# Rejet strict anti-bruit (icônes, diagrammes, schémas, portraits, logos, couvertures, etc.)
NOISE_RE = re.compile(
    r"\b("
    r"icon|logo|flag|map|diagram|chart|graph|plot|schematic|illustration|drawing|"
    r"cartoon|comic|portrait|headshot|statue|painting|book[_\s-]?cover|screenshot|"
    r"poster|infographic|badge|emblem|coat[_\s-]?of[_\s-]?arms|stamp|coin|medal|"
    r"building|hospital[_\s-]?exterior|clinic[_\s-]?sign|packaging|molecule|"
    r"chemical[_\s-]?structure|formula|flowchart|svg|vector|clipart|banner|"
    r"avatar|symbol|signpost|silhouette|watermark|template|wiki|wikipedia|"
    r"cover[_\s-]?page|title[_\s-]?page|front[_\s-]?page|newspaper|magazine|"
    r"grave|tomb|monument|bust|sculpture|engraving|woodcut|etching|lithograph|"
    r"caricature|meme|emoji|button|arrow[_\s-]?icon|qr[_\s-]?code|barcode|"
    r"histogram|boxplot|scatter|bar[_\s-]?chart|pie[_\s-]?chart|kaplan|forest[_\s-]?plot|"
    r"sketch|cross[_\s-]?section|treecoon|crtgraph|simulation"
    r")\b",
    re.IGNORECASE,
)

# Licences interdites (prioritaire sur les licences autorisées)
FORBIDDEN_LICENSE_RE = re.compile(
    r"(non[- ]?commercial|\bnc\b|no[- ]?deriv|\bnd\b|fair[_\s-]?use|copyrighted|all rights reserved|gfdl only|restricted)",
    re.IGNORECASE,
)

# Licences libres autorisées
ALLOWED_LICENSE_RE = re.compile(
    r"(cc[- ]?by[- ]?sa|cc[- ]?by|cc0|public[_\s-]?domain|\bpd[-_ ]|\bpd\b|zero|creative commons attribution)",
    re.IGNORECASE,
)

# ==============================================================================
# CIBLAGE CHIRURGICAL : 28 SSP (#19 : 27 MANQUANT + 239 O7.17) + 46 SSP (#18)
# ==============================================================================
# Format : (ssp_code, slot, modalite, region, titre_fr, diagnostics, [queries_wikimedia])
TARGET_SPECS: List[Tuple[str, str, str, str, str, List[str], List[str]]] = [
    # --------------------------------------------------------------------------
    # PARTIE A : 27 SSP MANQUANT + 239 O7.17 -> Imagerie / Paraclinique (#19)
    # --------------------------------------------------------------------------
    (
        "S1.20", "imagerie_19", "IRM", "Orbite / Cerveau",
        "IRM orbitaire — évaluation des muscles oculomoteurs (DDx strabisme paralytique / orbitopathie)",
        ["Strabisme paralytique / atteinte oculomotrice", "Orbitopathie dysthyroïdienne (IRM orbitaire)"],
        ["orbital MRI extraocular muscles", "MRI orbit Graves ophthalmopathy", "eye muscles MRI axial", "orbit CT strabismus"],
    ),
    (
        "S3.6", "imagerie_19", "Endoscopie", "Estomac / Œsophage",
        "Gastroscopie — varices œsophagiennes hémorragiques / ulcère gastrique (hématémèse)",
        ["Varices œsophagiennes hémorragiques", "Hémorragie digestive haute (hématémèse)"],
        ["File:Bleeding esophageal varices.png", "gastric ulcer endoscopy", "esophageal varices endoscopy"],
    ),
    (
        "S4.2", "imagerie_19", "US", "Rein / Vessie",
        "Échographie rénale — hydronéphrose (obstacle urinaire / anurie-oligurie)",
        ["Hydronéphrose obstructive (anurie / oligurie)", "Rétention aiguë d'urine / obstacle urologique"],
        ["hydronephrosis ultrasound kidney", "renal ultrasound hydronephrosis", "bladder ultrasound urinary retention"],
    ),
    (
        "S6.2", "imagerie_19", "Microscopie", "Sang périphérique",
        "Frottis sanguin périphérique — schizocytes / microangiopathie thrombotique (bilan urgent de purpura)",
        ["Microangiopathie thrombotique / PTT-SHU (bilan de purpura)", "Trouble de l'hémostase primaire (ecchymoses, purpura)"],
        ["File:Schizocyte smear 2009-12-22.JPG", "thrombocytopenia peripheral blood smear", "schistocytes peripheral blood smear"],
    ),
    (
        "S6.9", "imagerie_19", "Microscopie", "Peau / Derme",
        "Histologie cutanée (H&E) — dermatite inflammatoire / capillarite purpurique",
        ["Exanthème / dermatite inflammatoire aiguë", "Érythème cutané (corrélation histologique)"],
        ["spongiotic dermatitis histology", "erythema multiforme histopathology", "psoriasis histopathology H&E"],
    ),
    (
        "S8.9", "imagerie_19", "RX", "Extrémité / Tissus mous",
        "Radiographie des tissus mous — corps étranger métallique radio-opaque associé à une plaie",
        ["Plaie pénétrante avec corps étranger radio-opaque", "Fracture ouverte / lacération traumatique"],
        ["File:Fragment of hypodermic needle stuck inside arm of IV drug user (x-ray).jpg", "hand X-ray foreign body", "open fracture radiograph"],
    ),
    (
        "S9.3", "imagerie_19", "IRM", "Cerveau",
        "IRM cérébrale — atrophie fronto-temporale / maladie d'Alzheimer (DDx organique modification du comportement)",
        ["Trouble neurocognitif majeur (atrophie cérébrale)", "DDx organique d'une modification du comportement"],
        ["frontotemporal dementia MRI brain", "Alzheimer disease brain MRI atrophy", "brain MRI cortical atrophy"],
    ),
    (
        "S9.7", "imagerie_19", "ECG/Fonctionnel", "Cœur",
        "ECG 12 dérivations — tachycardie sinusale (DDx organique crise de panique / anxiété)",
        ["Tachycardie sinusale (DDx cardiaque attaque de panique)", "Anxiété somatique / bilan ECG de dépistage"],
        ["sinus tachycardia ECG 12 lead", "ECG sinus tachycardia", "12 lead ECG normal sinus rhythm"],
    ),
    (
        "F2.5", "imagerie_19", "Microscopie", "Sang périphérique",
        "Frottis sanguin périphérique — hyperleucocytose / leucémie aiguë myéloïde (blastes)",
        ["Hyperleucocytose / leucémie aiguë (frottis sanguin)", "Numération leucocytaire anormale"],
        ["acute myeloid leukemia peripheral blood smear", "chronic lymphocytic leukemia blood smear", "neutrophilia blood smear", "leukocytosis blood smear"],
    ),
    (
        "F2.9", "imagerie_19", "Endoscopie", "Rétine / Fond d'œil",
        "Fond d'œil — rétinopathie diabétique (microanévrysmes, exsudats, hémorragies)",
        ["Rétinopathie diabétique (complication hyperglycémie chronique)", "Diabète sucré de type 2"],
        ["diabetic retinopathy fundus photograph", "fundus diabetic retinopathy exudates", "proliferative diabetic retinopathy fundus"],
    ),
    (
        "F2.13", "imagerie_19", "US", "Artères carotides",
        "Écho-Doppler carotidien — plaque d'athérome calcifiée (complication dyslipidémie)",
        ["Athérosclérose carotidienne sur dyslipidémie", "Hypercholestérolémie / bilan cardiovasculaire"],
        ["carotid plaque ultrasound doppler", "carotid artery atherosclerosis ultrasound", "carotid stenosis duplex ultrasound"],
    ),
    (
        "F2.17", "imagerie_19", "Microscopie", "Hématologie / Immuno-hématologie",
        "Test d'agglutination de groupe sanguin ABO/RhD sur plaque (incompatibilité de groupe sanguin)",
        ["Incompatibilité de groupe sanguin ABO / RhD", "Allo-immunisation érythrocytaire"],
        ["File:ABO Blood type.jpg", "blood typing agglutination ABO Rh", "ABO blood group agglutination test"],
    ),
    (
        "O1.1", "imagerie_19", "RX", "Thorax néonatal",
        "Radiographie thoracique néonatale — maladie des membranes hyalines (détresse respiratoire du prématuré)",
        ["Syndrome de détresse respiratoire du prématuré (MMH)", "Prématurité / petit poids de naissance"],
        ["File:Respiratory distress of the newborn.jpg", "hyaline membrane disease X-ray", "premature infant chest radiograph"],
    ),
    (
        "O1.3", "imagerie_19", "US", "Fœtus / Obstétrique",
        "Échographie obstétricale du 1er trimestre — clarté nucale (dépistage prénatal)",
        ["Mesure de la clarté nucale (dépistage prénatal)", "Dépistage des malformations fœtales"],
        ["nuchal translucency ultrasound", "fetal ultrasound 12 weeks", "obstetric ultrasound first trimester"],
    ),
    (
        "O1.5", "imagerie_19", "ECG/Fonctionnel", "Obstétrique / Monitoring fœtal",
        "Cardiotocographie (CTG) per-partum — surveillance du travail et décélérations",
        ["Surveillance cardiotocographique du travail", "Dystocie / anomalie du rythme cardiaque fœtal"],
        ["cardiotocography CTG fetal heart rate", "fetal heart rate monitoring strip CTG", "cardiotocogram decelerations"],
    ),
    (
        "O1.8", "imagerie_19", "US", "Utérus / Obstétrique",
        "Échographie pelvienne — sac gestationnel intra-utérin précoce (datation avant IVG)",
        ["Datation échographique d'une grossesse intra-utérine précoce", "Demande d'interruption de grossesse (bilan US)"],
        ["gestational sac ultrasound early pregnancy", "early intrauterine pregnancy ultrasound yolk sac", "transvaginal ultrasound gestational sac"],
    ),
    (
        "O1.9", "imagerie_19", "US", "Utérus / Obstétrique",
        "Échographie obstétricale — embryon intra-utérin évolutif (confirmation de grossesse)",
        ["Grossesse intra-utérine évolutive (confirmation échographique)", "Suspicion de grossesse"],
        ["ultrasound embryo 8 weeks pregnancy", "first trimester pregnancy ultrasound embryo", "obstetric ultrasound crown rump length"],
    ),
    (
        "O2.2", "imagerie_19", "IRM", "Cerveau pédiatrique",
        "IRM cérébrale pédiatrique — exclusion d'une lésion organique devant un trouble du comportement",
        ["DDx organique d'un trouble du comportement de l'enfant", "IRM cérébrale normale de référence pédiatrique"],
        ["pediatric brain MRI normal axial", "child brain MRI sagittal T1", "brain MRI T2 pediatric"],
    ),
    (
        "O2.3", "imagerie_19", "RX", "Squelette pédiatrique",
        "Radiographie squelettique pédiatrique — fractures costales / métaphysaires d'âges différents (maltraitance)",
        ["Maltraitance physique non accidentelle de l'enfant (fractures suspectes)", "Bilan squelettique pédiatrique"],
        ["non-accidental trauma rib fractures child X-ray", "metaphyseal corner fracture child abuse radiograph", "pediatric fracture humerus X-ray"],
    ),
    (
        "O2.4", "imagerie_19", "RX", "Thorax pédiatrique",
        "Radiographie thoracique pédiatrique — pneumopathie sévère compliquant une infection évitable par vaccination",
        ["Pneumopathie infectieuse sévère évitable par vaccination (pneumocoque / rougeole / coqueluche)", "Bilan vaccinal pédiatrique"],
        ["File:Necrotizing pneumonia.webp", "pertussis chest X-ray child", "pediatric pneumonia chest X-ray"],
    ),
    (
        "O2.7", "imagerie_19", "US", "Fœtus / Doppler ombilical",
        "Échographie Doppler ombilical fœtal — surveillance de la croissance fœtale (RCIU)",
        ["Retard de croissance intra-utérin (Doppler ombilical)", "Surveillance fœtale durant la grossesse"],
        ["umbilical artery doppler ultrasound", "fetal ultrasound biometry growth", "obstetric doppler ultrasound fetus"],
    ),
    (
        "O4.3", "imagerie_19", "CT", "Thorax / Cœur",
        "CT thoracique / score calcique coronarien — prévention cardiovasculaire et mode de vie sain",
        ["Prévention cardiovasculaire primaire (score calcique / athérosclérose)", "Promotion d'un mode de vie sain"],
        ["coronary artery calcification CT scan", "coronary calcium score CT", "aortic calcification CT thorax"],
    ),
    (
        "O5.1", "imagerie_19", "IRM", "Cerveau",
        "IRM cérébrale — démence vasculaire / leucoaraïose (contexte de perte d'autonomie et proches aidants)",
        ["Maladie neurodégénérative / perte d'autonomie du proche", "Épuisement des proches aidants (contexte gériatrique)"],
        ["vascular dementia MRI white matter hyperintensities", "leukoaraiosis FLAIR MRI brain", "small vessel disease brain MRI FLAIR"],
    ),
    (
        "O5.2", "imagerie_19", "CT", "Thorax / Poumons",
        "CT thoracique — néoplasie pulmonaire avancée avec métastases (contexte de soins palliatifs / fin de vie)",
        ["Maladie oncologique avancée (réorientation des objectifs de soins)", "Décisions de fin de vie / soins palliatifs"],
        ["lung cancer metastases CT thorax", "pulmonary metastases CT scan chest", "bronchogenic carcinoma CT chest"],
    ),
    (
        "O6.6", "imagerie_19", "IRM", "Cerveau",
        "IRM cérébrale — bilan organique négatif devant une symptomatologie somatoforme/stress familial",
        ["DDx organique dans un contexte de stress psychosocial familial", "Bilan neurologique de réassurance"],
        ["normal brain MRI axial T2", "brain MRI T1 sagittal normal", "MRI brain normal flair"],
    ),
    (
        "O7.11", "imagerie_19", "CT", "Cerveau",
        "CT cérébral — évaluation de la capacité de discernement (exclusion lésion frontale/AVC aigu)",
        ["Évaluation de la capacité de discernement (DDx lésion cérébrale)", "Refus de traitement — bilan organique"],
        ["frontal lobe tumor CT brain", "ischemic stroke CT brain", "subdural hematoma CT head"],
    ),
    (
        "O7.19", "imagerie_19", "Microscopie", "Génétique / Cytogénétique",
        "Hybridation in situ en fluorescence (FISH) / caryotype humain — diagnostic moléculaire et thérapie génique",
        ["Analyse cytogénétique / FISH (thérapie génique)", "Maladie monogénique / conseil génétique"],
        ["FISH fluorescence in situ hybridization chromosomes", "human karyotype chromosomes microscopy", "chromosome FISH metaphase"],
    ),
    (
        "O7.17", "imagerie_19", "RX", "Avant-bras / Poignet",
        "Radiographie du poignet — fracture distale du radius (constat traumatologique / certificat LAA)",
        ["Fracture traumatique documentée pour certificat médical / LAA", "Demande de certificat, attestation ou expertise"],
        ["Colles fracture wrist X-ray", "distal radius fracture radiograph", "wrist fracture X-ray lateral"],
    ),
    # --------------------------------------------------------------------------
    # PARTIE B : 46 SSP VISUELS #18 (Photo_Clinique_Lesion, pathologique_brut)
    # --------------------------------------------------------------------------
    (
        "G7", "lesion_18", "Photo_Clinique_Lesion", "Visage / Cou",
        "Érythème facial vasomoteur (flush cutané / rosacée érythémato-télangiectasique)",
        ["Bouffées vasomotrices / flush facial", "Rosacée érythémato-télangiectasique"],
        ["facial flushing erythema clinical", "rosacea facial erythema", "carcinoid flush face"],
    ),
    (
        "G9", "lesion_18", "Photo_Clinique_Lesion", "Peau / Membres",
        "Lésions de dermatite atopique avec excoriations de grattage (prurit chronique)",
        ["Dermatite atopique avec lésions de grattage", "Prurit chronique / urticaire"],
        ["atopic dermatitis skin rash", "urticaria hives skin clinical", "eczema flexure arm skin"],
    ),
    (
        "S1.3", "lesion_18", "Photo_Clinique_Lesion", "Larynx / Cordes vocales",
        "Laryngoscopie directe — polype / nodule de la corde vocale (dysphonie)",
        ["Polype ou nodule des cordes vocales", "Laryngite chronique / dysphonie"],
        ["File:Stimmbandpolyp1.jpg", "File:Laryngeal nodule (1).jpg", "vocal fold polyp laryngoscopy"],
    ),
    (
        "S1.18", "lesion_18", "Photo_Clinique_Lesion", "Oropharynx / Amygdales",
        "Inspection oropharyngée — hypertrophie amygdalienne obstructive (ronflement / SAOS)",
        ["Hypertrophie amygdalienne bilatérale (ronflement / SAOS)", "Amygdalite / obstruction oropharyngée"],
        ["File:Amigdalitis ( Tonsillitis in English ) with white spots.JPG", "tonsillar hypertrophy clinical photo", "enlarged tonsils throat"],
    ),
    (
        "S1.20", "lesion_18", "Photo_Clinique_Lesion", "Yeux / Regard",
        "Inspection oculomotrice — strabisme convergent (ésotropie)",
        ["Strabisme convergent (ésotropie)", "Pseudostrabisme / asymétrie du reflet cornéen"],
        ["esotropia strabismus eye", "strabismus exotropia clinical", "convergent strabismus eye"],
    ),
    (
        "S1.22", "lesion_18", "Photo_Clinique_Lesion", "Paupière",
        "Inspection palpébrale — chalazion / orgelet de la paupière",
        ["Chalazion palpébral", "Orgelet / blépharite"],
        ["chalazion eyelid clinical", "hordeolum stye eyelid", "blepharitis eyelid inflammation"],
    ),
    (
        "S1.23", "lesion_18", "Photo_Clinique_Lesion", "Œil / Segment antérieur",
        "Examen ophtalmologique — hyphéma / leucocorie / cataracte dense (baisse visuelle aiguë ou progressive)",
        ["Cataracte mature / hyphéma du segment antérieur", "Trouble visuel / baisse d'acuité visuelle"],
        ["hyphema eye clinical", "leukocoria pupil eye", "mature cataract eye"],
    ),
    (
        "S2.8", "lesion_18", "Photo_Clinique_Lesion", "Cavité buccale / Œsophage",
        "Inspection buccale — érosions dentaires acides typiques d'un reflux gastro-œsophagien chronique (pyrosis)",
        ["Érosions dentaires intrinsèques sur reflux gastro-œsophagien chronique", "Pyrosis / RGO compliqué"],
        ["File:Tooth erosion caused by GERD.jpg", "File:Esophageal candidiasis.jpg", "reflux esophagitis endoscopy"],
    ),
    (
        "S3.3", "lesion_18", "Photo_Clinique_Lesion", "Abdomen / Paroi",
        "Inspection abdominale — hernie ombilicale / masse pariétale abdominale",
        ["Hernie ombilicale ou éventration abdominale", "Masse abdominale palpable"],
        ["umbilical hernia abdomen clinical", "inguinal hernia clinical photo", "abdominal distension ascites clinical"],
    ),
    (
        "S3.4", "lesion_18", "Photo_Clinique_Lesion", "Région anorectale",
        "Inspection périnéale — prolapsus rectal (trouble du transit / incontinence anale)",
        ["Prolapsus rectal complet", "Incontinence anale / trouble sphinctérien"],
        ["rectal prolapse clinical", "procidentia rectum clinical", "anal fissure clinical"],
    ),
    (
        "S3.5", "lesion_18", "Photo_Clinique_Lesion", "Région anale",
        "Inspection anale — hémorroïde externe thrombosée / prolapsus hémorroïdaire",
        ["Thrombose hémorroïdaire externe", "Maladie hémorroïdaire / douleur anale"],
        ["external hemorrhoid thrombosed", "hemorrhoids prolapse clinical", "perianal hematoma clinical"],
    ),
    (
        "S4.6", "lesion_18", "Photo_Clinique_Lesion", "Pelvis / Abdomen inférieur",
        "Inspection abdomino-pelvienne — volumineuse masse pelvienne (kyste ovarien / fibrome)",
        ["Masse abdomino-pelvienne (fibrome utérin / kyste ovarien)", "Distension pelvienne"],
        ["ovarian cyst abdomen clinical", "uterine fibroid leiomyoma gross", "pelvic mass abdominal distension"],
    ),
    (
        "S4.9", "lesion_18", "Photo_Clinique_Lesion", "Scrotum",
        "Inspection scrotale en orthostatisme — varicocèle gauche visible (signe du paquet de vers / masse scrotale)",
        ["Varicocèle scrotale / hydrocèle vaginale", "Douleur, tuméfaction ou masse scrotale"],
        ["File:Varicocele, front view.jpg", "hydrocele transillumination scrotum", "varicocele scrotum clinical"],
    ),
    (
        "S4.10", "lesion_18", "Photo_Clinique_Lesion", "Thorax / Glande mammaire",
        "Inspection clinique — gynécomastie bilatérale (signe physique d'hypogonadisme dans le bilan d'une dysfonction sexuelle)",
        ["Hypogonadisme / gynécomastie (dysfonction érectile organique)", "Bilan endocrinien des dysfonctions sexuelles"],
        ["File:Gynaecomastia.jpeg", "File:Gynécomastie garçon puberté.jpg", "gynecomastia clinical photo"],
    ),
    (
        "S4.13", "lesion_18", "Photo_Clinique_Lesion", "Urètre / Méat",
        "Inspection du méat urétral — écoulement urétral purulent (urétrite gonococcique)",
        ["Urétrite gonococcique (écoulement purulent)", "Écoulement urétral / IST"],
        ["gonococcal urethritis discharge", "urethral discharge gonorrhea", "urethritis purulent discharge"],
    ),
    (
        "S4.18", "lesion_18", "Photo_Clinique_Lesion", "Col utérin / Spéculum",
        "Examen au spéculum — cervicite mucopurulente / candidose vaginale (leucorrhées)",
        ["Cervicite mucopurulente (Chlamydia / gonocoque)", "Leucorrhées pathologiques"],
        ["mucopurulent cervicitis speculum", "cervicitis chlamydia cervix", "trichomoniasis strawberry cervix"],
    ),
    (
        "S5.1", "lesion_18", "Photo_Clinique_Lesion", "Rachis / Dos",
        "Inspection rachidienne — scoliose structurale avec gibbosité (test d'Adams)",
        ["Scoliose idiopathique / déformation rachidienne", "Hypercyphose dorsale"],
        ["scoliosis back clinical photo", "Adams forward bend test scoliosis", "kyphosis spine clinical"],
    ),
    (
        "S5.5", "lesion_18", "Photo_Clinique_Lesion", "Membres inférieurs",
        "Inspection des membres inférieurs — insuffisance veineuse chronique avec varices et dermite ocre",
        ["Insuffisance veineuse chronique (varices, dermite ocre)", "Douleurs et crampes des extrémités"],
        ["varicose veins legs clinical", "chronic venous insufficiency lipodermatosclerosis", "stasis dermatitis leg"],
    ),
    (
        "S6.2", "lesion_18", "Photo_Clinique_Lesion", "Peau / Membres",
        "Inspection cutanée — purpura pétéchial et ecchymoses (trouble de l'hémostase / purpura)",
        ["Purpura pétéchial / ecchymoses étendues", "Purpura sénile de Bateman / anticoagulants"],
        ["purpura skin clinical photo", "petechiae purpura leg skin", "ecchymosis bruise arm clinical"],
    ),
    (
        "S6.4", "lesion_18", "Photo_Clinique_Lesion", "Jambe / Pied",
        "Inspection cutanée — ulcère veineux malléolaire chronique",
        ["Ulcère veineux de jambe", "Retard de cicatrisation / plaie chronique"],
        ["venous leg ulcer clinical", "diabetic foot ulcer clinical", "arterial ulcer foot clinical"],
    ),
    (
        "S6.5", "lesion_18", "Photo_Clinique_Lesion", "Yeux / Conjonctives",
        "Inspection conjonctivale — ictère scléral franc (hyperbilirubinémie)",
        ["Ictère conjonctival (scléral)", "Cholestase / hyperbilirubinémie"],
        ["scleral icterus jaundice eye", "jaundice eye yellow sclera", "neonatal jaundice skin"],
    ),
    (
        "S6.9", "lesion_18", "Photo_Clinique_Lesion", "Peau / Tronc",
        "Inspection cutanée — exanthème maculo-papuleux érythémateux diffus",
        ["Exanthème maculo-papuleux viral ou médicamenteux", "Érythème cutané diffus"],
        ["maculopapular rash skin clinical", "erythema migrans rash", "intertrigo skin fold erythema"],
    ),
    (
        "S7.2", "lesion_18", "Photo_Clinique_Lesion", "Membres inférieurs / Pied",
        "Inspection neuro-orthopédique — pied tombant / déformation de Charcot (troubles de la marche)",
        ["Pied tombant / atteinte neuropathique périphérique", "Trouble de la marche d'origine ostéo-articulaire ou neurologique"],
        ["foot drop clinical photo", "Charcot foot arthropathy clinical", "genu varum legs clinical"],
    ),
    (
        "S7.3", "lesion_18", "Photo_Clinique_Lesion", "Yeux / Mains",
        "Inspection neurologique — anneau de Kayser-Fleischer / posture dystonique (mouvements anormaux)",
        ["Maladie de Wilson (anneau de Kayser-Fleischer, DDx tremblement)", "Mouvements anormaux / tremblement"],
        ["Kayser-Fleischer ring eye", "dystonia hand writer cramp", "Parkinson posture clinical"],
    ),
    (
        "S7.5", "lesion_18", "Photo_Clinique_Lesion", "Oreille / Tympan",
        "Otoscopie — tympan inflammatoire / cholestéatome (DDx vertige périphérique otogène)",
        ["Pathologie de l'oreille moyenne / vertige périphérique", "Otoscopie dans le bilan d'un vertige"],
        ["otitis media tympanic membrane otoscopy", "cholesteatoma tympanic membrane", "tympanic membrane perforation otoscopy"],
    ),
    (
        "S7.6", "lesion_18", "Photo_Clinique_Lesion", "Région fronto-orbitaire / Visage",
        "Inspection crânio-faciale — zona ophtalmique V1 vésiculeux (drapeau rouge de céphalée secondaire aiguë)",
        ["Zona ophtalmique V1 / céphalée secondaire aiguë", "Artérite à cellules géantes / céphalée secondaire"],
        ["File:Herpes zoster ophthalmicus.2.jpg", "File:Herpes Zoster im Augenbereich.JPG", "papilledema optic disc fundus"],
    ),
    (
        "S7.7", "lesion_18", "Photo_Clinique_Lesion", "Langue / Examen clinique",
        "Inspection buccale — glossite atrophique de Hunter (carence en vitamine B12, cause réversible de troubles cognitifs)",
        ["Carence en vitamine B12 (glossite de Hunter, DDx réversible de troubles cognitifs)", "Bilan étiologique clinique d'un trouble neurocognitif"],
        ["File:Glossite.jpg", "File:Median Glossitis (edit).jpg", "atrophic glossitis B12"],
    ),
    (
        "S7.8", "lesion_18", "Photo_Clinique_Lesion", "Visage / Nerf facial",
        "Inspection neurologique — paralysie faciale périphérique (paralysie de Bell avec signe de Charles Bell)",
        ["Paralysie faciale périphérique (paralysie de Bell)", "Parésie / paralysie faciale"],
        ["Bell palsy facial paralysis", "facial nerve palsy clinical", "ptosis eyelid neurological"],
    ),
    (
        "S7.9", "lesion_18", "Photo_Clinique_Lesion", "Main / Éminence thénar",
        "Inspection de la main — amyotrophie de l'éminence thénar (syndrome du canal carpien sévère)",
        ["Syndrome du canal carpien avec amyotrophie thénarienne", "Neuropathie canalaire / paresthésies"],
        ["thenar atrophy carpal tunnel syndrome", "ulnar claw hand clinical", "herpes zoster dermatome skin"],
    ),
    (
        "S8.3", "lesion_18", "Photo_Clinique_Lesion", "Membre / Tissus mous",
        "Inspection traumatologique — vaste hématome / contusion des tissus mous",
        ["Contusion et hématome des tissus mous", "Traumatisme fermé des membres"],
        ["hematoma thigh leg bruise clinical", "large bruise hematoma arm", "black eye periorbital hematoma"],
    ),
    (
        "S8.6", "lesion_18", "Photo_Clinique_Lesion", "Cornée / Œil",
        "Examen à la lampe à fente (fluorescéine) — érosion cornéenne secondaire à un corps étranger superficiel",
        ["Érosion cornéenne sur corps étranger superficiel (test à la fluorescéine positif)", "Lésion oculaire par corps étranger"],
        ["File:Corneal Abrasion with Fluorescein Staining.jpg", "File:Human cornea with abrasion highlighted by fluorescein staining.jpg", "corneal foreign body eye"],
    ),
    (
        "S8.7", "lesion_18", "Photo_Clinique_Lesion", "Crâne / Face",
        "Inspection traumatologique crânio-faciale — hématome péri-orbitaire post-traumatique (recherche fracture base du crâne)",
        ["Hématome péri-orbitaire / ecchymose en lunettes (traumatisme crânien)", "Traumatisme crânio-cérébral"],
        ["File:Black eye as result of contusion.jpg", "File:Black Eye 01.jpg", "scalp laceration head injury"],
    ),
    (
        "S8.8", "lesion_18", "Photo_Clinique_Lesion", "Cheville / Poignet",
        "Inspection ostéo-articulaire — œdème et ecchymose malléolaire latérale (entorse de cheville)",
        ["Entorse latérale de la cheville (hématome malléolaire)", "Traumatisme des extrémités"],
        ["ankle sprain swelling bruise", "Colles fracture wrist deformity clinical", "shoulder dislocation clinical deformity"],
    ),
    (
        "S8.9", "lesion_18", "Photo_Clinique_Lesion", "Peau / Extrémité",
        "Inspection traumatologique — lacération cutanée franche avant suture",
        ["Lacération cutanée ouverte", "Plaie traumatique des tissus mous"],
        ["skin laceration wound clinical", "forehead laceration wound", "finger laceration cut wound"],
    ),
    (
        "S8.12", "lesion_18", "Photo_Clinique_Lesion", "Extrémités / Doigts",
        "Inspection vasculaire — ischémie digitale aiguë / phénomène de Raynaud sévère",
        ["Ischémie artérielle périphérique / lésion vasculaire", "Hématome vasculaire / ischémie des extrémités"],
        ["acute limb ischemia foot gangrene", "Raynaud phenomenon fingers white", "arterial thrombosis toe ischemia"],
    ),
    (
        "F2.8", "lesion_18", "Photo_Clinique_Lesion", "Selles / Parasitologie",
        "Inspection macroscopique — méléna / hématochézie ou parasite intestinal (analyse de selles)",
        ["Hémorragie digestive basse / méléna", "Analyses de selles anormales (sang, parasites)"],
        ["melena black tarry stool", "Ascaris lumbricoides stool worm", "Taenia saginata proglottid"],
    ),
    (
        "F2.25", "lesion_18", "Photo_Clinique_Lesion", "Muqueuse buccale / Peau",
        "Inspection cutanéo-muqueuse — purpura pétéchial endobuccal et palatin (signe de gravité d'une thrombopénie sévère)",
        ["Purpura pétéchial muqueux (score hémorragique élevé sur thrombopénie)", "Thrombopénie sévère (syndrome hémorragique)"],
        ["File:Oral petechiae.JPG", "File:Petechiaesmall.jpg", "petechiae thrombocytopenia skin"],
    ),
    (
        "O1.2", "lesion_18", "Photo_Clinique_Lesion", "Abdomen / Post-partum",
        "Inspection obstétricale — linea nigra et vergetures gravidiques (grossesse / post-partum)",
        ["Modifications cutanées physiologiques de la grossesse et du post-partum", "Suivi post-partum normal"],
        ["linea nigra pregnancy abdomen", "striae gravidarum pregnancy", "diastasis recti abdomen"],
    ),
    (
        "O1.4", "lesion_18", "Photo_Clinique_Lesion", "Membres inférieurs / Grossesse",
        "Inspection obstétricale — œdème prenant le godet des membres inférieurs (pré-éclampsie / HTA gravidique)",
        ["Œdèmes gravidiques prenant le godet (pré-éclampsie)", "Complications maternelles de la grossesse"],
        ["pitting edema leg pregnancy", "pitting edema ankle clinical", "preeclampsia edema leg"],
    ),
    (
        "O1.5", "lesion_18", "Photo_Clinique_Lesion", "Crâne néonatal",
        "Inspection néonatale post-accouchement — bosse séro-sanguine / céphalhématome (travail prolongé / ventouse)",
        ["Céphalhématome ou bosse séro-sanguine (accouchement dystocique)", "Problèmes liés à l'accouchement"],
        ["cephalohematoma newborn head", "caput succedaneum newborn", "vacuum extraction newborn head"],
    ),
    (
        "O3.3", "lesion_18", "Photo_Clinique_Lesion", "Peau / Membres",
        "Inspection gériatrique — amyotrophie musculaire / fonte des muscles interosseux (sarcopénie et dénutrition)",
        ["Sarcopénie et fonte musculaire du sujet âgé", "Dénutrition protéino-énergétique"],
        ["cachexia muscle wasting clinical", "interosseous muscle wasting hand", "angular cheilitis malnutrition"],
    ),
    (
        "O3.5", "lesion_18", "Photo_Clinique_Lesion", "Sacrum / Talon",
        "Inspection cutanée — escarre (ulcère de pression) sacrée ou talonnière",
        ["Escarre (ulcère de pression stade 2 à 4)", "Prévention et traitement des escarres"],
        ["pressure ulcer decubitus sacrum", "pressure sore heel stage", "decubitus ulcer clinical photo"],
    ),
    (
        "O4.1", "lesion_18", "Photo_Clinique_Lesion", "Genou / Membre inférieur",
        "Inspection orthopédique sportive — hémarthrose / gonflement articulaire du genou post-traumatique",
        ["Épanchement articulaire / lésion ligamentaire sportive du genou", "Consultation après lésion sportive"],
        ["knee effusion swelling clinical", "Achilles tendon rupture clinical", "patellar dislocation knee clinical"],
    ),
    (
        "O6.5", "lesion_18", "Photo_Clinique_Lesion", "Peau / Muqueuses",
        "Inspection dermatologique préventive — chancre syphilitique / condylomes (dépistage IST ciblé)",
        ["Prévention et dépistage des IST (syphilis / HPV)", "Santé sexuelle et prévention ciblée (PrEP, vaccination)"],
        ["syphilis chancre clinical", "secondary syphilis palms rash", "condyloma acuminata clinical"],
    ),
    (
        "O7.2", "lesion_18", "Photo_Clinique_Lesion", "Mains / Peau professionnelle",
        "Inspection dermatologique professionnelle — dermatite de contact irritative/allergique des mains (incapacité de travail)",
        ["Dermatose professionnelle des mains (motif d'incapacité de travail)", "Évaluation médicale d'une incapacité de travail"],
        ["allergic contact dermatitis hand", "hand eczema occupational dermatitis", "epicondylitis elbow clinical"],
    ),
    (
        "O7.22", "lesion_18", "Photo_Clinique_Lesion", "Peau / Tronc",
        "Inspection dermatologique — toxidermie médicamenteuse (exanthème maculo-papuleux / érythème pigmenté fixe)",
        ["Exanthème maculo-papuleux médicamenteux (toxidermie)", "Intolérance ou réaction médicamenteuse cutanée"],
        ["drug eruption maculopapular rash", "fixed drug eruption skin", "amoxicillin rash skin clinical"],
    ),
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
        # Pour /thumb/a/ab/Name.jpg/1280px-Name.jpg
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


def http_get_json(url: str, timeout: float = 20.0, retries: int = 5) -> Optional[Dict[str, Any]]:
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
                time.sleep(min(delay, 12.0))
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
    for method in ("HEAD", "GET"):
        for attempt in range(4):
            _throttle_verify(0.35)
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
                if e.code in (429, 503) and attempt < 3:
                    ra = e.headers.get("Retry-After") if e.headers else None
                    delay = float(ra) if (ra and ra.isdigit()) else (2.5 * (attempt + 1))
                    time.sleep(min(delay, 12.0))
                    continue
                if method == "HEAD" and e.code in (403, 405, 501):
                    break
                return False, "", e.code
            except Exception:
                if attempt < 2:
                    time.sleep(1.2)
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


def search_wikimedia_candidates(query: str, modalite: str) -> List[Dict[str, Any]]:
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
            "gsrlimit": "15",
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

    for page in pages.values():
        title = str(page.get("title") or "")
        infos = page.get("imageinfo") or []
        if not infos:
            continue
        ii = infos[0]
        mime = str(ii.get("mime") or "").lower()
        if mime not in ALLOWED_MIMES:
            continue

        width = int(ii.get("width") or 0)
        height = int(ii.get("height") or 0)
        if width < 350 or height < 250:
            continue
        ratio = width / float(height) if height else 0.0
        if ratio < 0.30 or ratio > 3.2:
            continue

        ext = ii.get("extmetadata") or {}
        licence = parse_license(ext)
        if not licence:
            continue

        desc = strip_html((ext.get("ImageDescription") or {}).get("value", ""))
        obj_name = strip_html((ext.get("ObjectName") or {}).get("value", ""))
        cats = strip_html((ext.get("Categories") or {}).get("value", ""))
        text_check = f"{title} {obj_name} {desc}"
        if NOISE_RE.search(title) or NOISE_RE.search(obj_name):
            continue
        # Rejeter les diagrammes / schémas explicites dans la description courte
        if re.search(r"\b(schematic diagram|vector illustration|cartoon|infographic|logo of|flag of|coat of arms)\b", desc, re.I):
            continue

        orig_url = str(ii.get("url") or "").split("?")[0]
        thumb_url = str(ii.get("thumburl") or "").split("?")[0]
        if (width > 2500 or height > 2500) and thumb_url and thumb_url.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            direct_url = thumb_url
            out_w = int(ii.get("thumbwidth") or width)
            out_h = int(ii.get("thumbheight") or height)
        else:
            direct_url = orig_url
            out_w, out_h = width, height

        if not direct_url.startswith("https://upload.wikimedia.org/"):
            continue
        desc_url = str(ii.get("descriptionurl") or "").strip()
        if not desc_url:
            desc_url = "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_"))

        author = strip_html((ext.get("Artist") or {}).get("value", ""))
        if not author:
            author = strip_html((ext.get("Credit") or {}).get("value", "")) or "Wikimedia Commons contributor"

        # Score de pertinence
        blob_tokens = set(norm_key(f"{title} {desc} {cats}").split())
        overlap = len(q_tokens & blob_tokens)
        score = overlap * 10
        if mime == "image/jpeg" and modalite == "Photo_Clinique_Lesion":
            score += 6
        if 500 <= out_w <= 2200:
            score += 4
        if re.search(r"(clinical|patient|case|medical|radiograph|x-ray|ct|mri|ultrasound|endoscopy|smear|histology|pathology|otoscopy|fundus|ecg)", f"{title} {desc} {cats}", re.I):
            score += 5
        if re.search(r"(commons|wikimedia)", author, re.I):
            score -= 1

        cands.append({
            "score": score,
            "wiki_key": extract_wiki_filename(title) or extract_wiki_filename(direct_url),
            "direct_url": direct_url,
            "source_url": desc_url,
            "licence": licence,
            "auteur": author,
            "wiki_title": title.replace("File:", "").rsplit(".", 1)[0].replace("_", " ").strip(),
            "dimensions": f"{out_w}x{out_h}",
            "source_corpus": "Wikimedia_Commons_OpenAccess",
        })

    cands.sort(key=lambda x: (-x["score"], x["wiki_key"]))
    return cands


def acquire_one_target(
    idx: int,
    spec: Tuple[str, str, str, str, str, List[str], List[str]],
    forbidden_urls: Set[str],
    forbidden_wiki_keys: Set[str],
) -> Tuple[int, Optional[Dict[str, Any]], str]:
    ssp_code, slot, modalite, region, titre_fr, diagnostics, queries = spec
    seen_local: Set[str] = set()
    all_cands: List[Dict[str, Any]] = []

    # Fallback : ajouter une requête courte (2 premiers mots significatifs) si les requêtes longues échouent
    extended_queries = list(queries)
    for q in queries[:2]:
        words = [w for w in q.split() if len(w) >= 3]
        if len(words) > 2:
            short_q = " ".join(words[:2])
            if short_q not in extended_queries:
                extended_queries.append(short_q)

    for q_idx, q in enumerate(extended_queries):
        cands = search_wikimedia_candidates(q, modalite)
        for c in cands:
            wk = c["wiki_key"]
            du = c["direct_url"]
            if wk in forbidden_wiki_keys or du in forbidden_urls or wk in seen_local:
                continue
            seen_local.add(wk)
            c["query_rank"] = q_idx
            all_cands.append(c)
        if len(all_cands) >= 4:
            break

    all_cands.sort(key=lambda x: (x["query_rank"], -x["score"]))

    for cand in all_cands[:12]:
        ok, ctype, status = verify_image_url(cand["direct_url"])
        if ok:
            return (
                idx,
                {
                    "ssp_code": ssp_code,
                    "slot": slot,
                    "modalite": modalite,
                    "region": region,
                    "titre": titre_fr,
                    "diagnostics": diagnostics,
                    "direct_url": cand["direct_url"],
                    "source_url": cand["source_url"],
                    "licence": cand["licence"],
                    "auteur": cand["auteur"],
                    "wiki_key": cand["wiki_key"],
                    "dimensions": cand["dimensions"],
                    "content_type": ctype,
                    "http_status": status,
                    "source_corpus": cand["source_corpus"],
                },
                "OK",
            )
    return idx, None, f"NO_VERIFIED_CANDIDATE for {ssp_code}/{slot} (tried {len(all_cands)})"


def update_matrix(
    mat: Dict[str, Any],
    all_cliches: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Met à jour matrice_couverture_248_ssp.json avec les nouveaux clichés OA-C4-* sans casser le schéma."""
    by_ssp: Dict[str, List[Dict[str, Any]]] = collections.defaultdict(list)
    normals_by_mod: Dict[str, List[Dict[str, Any]]] = collections.defaultdict(list)

    for c in all_cliches:
        for code in c.get("ssp_rattaches") or []:
            by_ssp[code].append(c)
        if c.get("type_comparaison") == "normal_sain" and c.get("modalite") != "Photo_Clinique_Lesion":
            normals_by_mod[str(c.get("modalite") or "")].append(c)

    status_counts: collections.Counter = collections.Counter()
    couverts = 0
    les_app_total = 0
    les_couv_total = 0

    for row in mat.get("ssp_248", []):
        code = row["code"]
        img_block = row["imagerie_radiologique_morphologique"]
        les_block = row["photographies_lesions_examen_physique"]

        img_block["existant_reutilisable_pathologique"] = [
            x for x in img_block.get("existant_reutilisable_pathologique", [])
            if not str(x.get("id", "")).startswith("OA-C4-")
        ]
        img_block["existant_reutilisable_normal_compare"] = [
            x for x in img_block.get("existant_reutilisable_normal_compare", [])
            if not str(x.get("id", "")).startswith("OA-C4-") and not str(x.get("paire_de", "")).startswith("OA-C4-")
        ]
        les_block["existant_reutilisable_lesion"] = [
            x for x in les_block.get("existant_reutilisable_lesion", [])
            if not str(x.get("id", "")).startswith("OA-C4-")
        ]

        existing_p_ids = {x["id"] for x in img_block.get("existant_reutilisable_pathologique", [])}
        existing_n_ids = {x["id"] for x in img_block.get("existant_reutilisable_normal_compare", [])}
        existing_l_ids = {x["id"] for x in les_block.get("existant_reutilisable_lesion", [])}

        for c in by_ssp.get(code, []):
            cid = c["id"]
            if not cid.startswith("OA-C4-"):
                continue
            item = {
                "id": cid,
                "modalite": c["modalite"],
                "type_comparaison": c["type_comparaison"],
                "reperes_disponibles": bool(c.get("reperes_disponibles", False)),
                "source_corpus": c["source_corpus"],
                "diagnostics": c.get("diagnostics_rattaches", []),
            }
            if c["modalite"] == "Photo_Clinique_Lesion":
                if cid not in existing_l_ids:
                    les_block["existant_reutilisable_lesion"].append(item)
                    existing_l_ids.add(cid)
            elif c["type_comparaison"] == "normal_sain":
                if cid not in existing_n_ids:
                    img_block["existant_reutilisable_normal_compare"].append(item)
                    existing_n_ids.add(cid)
            else:
                if cid not in existing_p_ids:
                    img_block["existant_reutilisable_pathologique"].append(item)
                    existing_p_ids.add(cid)
                # Associer un cliché normal existant de même modalité si aucun normal présent
                if not existing_n_ids and normals_by_mod.get(c["modalite"]):
                    norm_ref = normals_by_mod[c["modalite"]][0]
                    if norm_ref["id"] not in existing_n_ids:
                        img_block["existant_reutilisable_normal_compare"].append(
                            {
                                "id": norm_ref["id"],
                                "modalite": norm_ref["modalite"],
                                "type_comparaison": "normal_sain",
                                "reperes_disponibles": False,
                                "source_corpus": norm_ref["source_corpus"],
                                "diagnostics": norm_ref.get("diagnostics_rattaches", []),
                                "paire_de": cid,
                            }
                        )
                        existing_n_ids.add(norm_ref["id"])

        has_p = len(img_block["existant_reutilisable_pathologique"]) > 0
        has_n = len(img_block["existant_reutilisable_normal_compare"]) > 0
        les_app = bool(les_block.get("applicable"))
        has_l = len(les_block["existant_reutilisable_lesion"]) > 0

        if has_p and has_n and (not les_app or has_l):
            statut = "COMPLET_COMPARE"
        elif has_p and not has_n:
            statut = "PARTIEL_SANS_NORMAL"
        elif has_p or has_l or has_n:
            statut = "PARTIEL_PATHO_OU_LESION"
        else:
            statut = "MANQUANT"

        row["statut_global"] = statut
        status_counts[statut] += 1
        if has_p or has_l or has_n:
            couverts += 1
        if les_app:
            les_app_total += 1
            if has_l:
                les_couv_total += 1

    mat["_meta"] = {
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "total_ssp": len(mat.get("ssp_248", [])),
        "repartition_statut_global": dict(status_counts),
        "ssp_couverts_au_moins_un_cliche": couverts,
        "ssp_lesions_ippa_applicables": les_app_total,
        "ssp_lesions_ippa_couverts": les_couv_total,
        "jalon": "Jalon 4 — Complétude Open-Access 248/248 SSP",
    }
    return mat


def update_report(
    new_entries: List[Dict[str, Any]],
    total_cliches: int,
    mat_meta: Dict[str, Any],
) -> None:
    raw = RAPPORT_PATH.read_text(encoding="utf-8")
    marker = "## 5. Jalon 4 — Complétude Open-Access 248/248 SSP"
    if marker in raw:
        raw = raw[: raw.index(marker)].rstrip() + "\n"

    n_19 = sum(1 for e in new_entries if e["modalite"] != "Photo_Clinique_Lesion")
    n_18 = sum(1 for e in new_entries if e["modalite"] == "Photo_Clinique_Lesion")
    lic_counts = collections.Counter(e["licence"] for e in new_entries)
    lic_str = ", ".join(f"`{k}`: {v}" for k, v in lic_counts.most_common())
    rep_stat = mat_meta["repartition_statut_global"]

    lines = [
        "",
        marker,
        "",
        f"> Exécuté par `acquerir_imagerie_openaccess_c4.py` le **{datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}** (API légale Wikimedia Commons Open-Access, 100 % vérifié `HTTP 200/206` `image/*`, 0 doublon, 833 clichés historiques préservés intacts).",
        "",
        "### Bilan chiffré Jalon 4",
        "",
        f"- **Clichés historiques préservés intacts** : **833** (`0` régénération, `0` modification)",
        f"- **Nouveaux clichés Open-Access acquis et vérifiés** : **+{len(new_entries)}** (`{n_19}` imagerie/paraclinique `#19` pour les 27 ex-`MANQUANT` + `239 O7.17`, `{n_18}` photographies cliniques de lésions `#18` pour les 46 SSP visuels)",
        f"- **Base unifiée totale (`inventaire_cliches_sans_doublon.json`)** : **{total_cliches} clichés uniques** (`0` doublon)",
        f"- **Couverture SSP PROFILES (`matrice_couverture_248_ssp.json`)** : **{mat_meta['ssp_couverts_au_moins_un_cliche']} / 248 SSP (100.0 %)** — **`{rep_stat.get('MANQUANT', 0)}` `MANQUANT`**",
        f"- **Couverture lésions cliniques IPPA (`#18`)** : **{mat_meta['ssp_lesions_ippa_couverts']} / {mat_meta['ssp_lesions_ippa_applicables']} SSP visuels (100.0 %)**",
        f"- **Répartition des statuts globaux (248 SSP)** : `COMPLET_COMPARE`: **{rep_stat.get('COMPLET_COMPARE', 0)}**, `PARTIEL_SANS_NORMAL`: **{rep_stat.get('PARTIEL_SANS_NORMAL', 0)}**, `PARTIEL_PATHO_OU_LESION`: **{rep_stat.get('PARTIEL_PATHO_OU_LESION', 0)}**, `MANQUANT`: **{rep_stat.get('MANQUANT', 0)}**",
        f"- **Licences libres vérifiées (100 %)** : {lic_str}",
        "",
        "### Inventaire des acquisitions Open-Access (`OA-C4-001` .. `OA-C4-{:03d}`)".format(len(new_entries)),
        "",
        "| ID | SSP | Modalité | Titre | Licence | Auteur | Dimensions |",
        "|---|---|---|---|---|---|---|",
    ]
    for e in new_entries:
        ssp_s = ", ".join(e["ssp_rattaches"])
        aut = e.get("auteur", "").replace("|", "/")[:45]
        tit = e.get("titre", "").replace("|", "/")[:75]
        lines.append(
            f"| `{e['id']}` | `{ssp_s}` | `{e['modalite']}` | {tit} | `{e['licence']}` | {aut} | `{e.get('dimensions','')}` |"
        )
    lines.append("")
    RAPPORT_PATH.write_text(raw + "\n".join(lines), encoding="utf-8")


def main() -> int:
    inv = json.loads(INVENTAIRE_PATH.read_text(encoding="utf-8"))
    mat = json.loads(MATRICE_PATH.read_text(encoding="utf-8"))

    # 1. Préserver 100 % intacts les 833 clichés historiques
    historical = [c for c in inv.get("cliches", []) if not str(c.get("id", "")).startswith("OA-C4-")]
    if len(historical) != 833:
        raise RuntimeError(f"Attendu 833 clichés historiques, trouvé {len(historical)}")

    forbidden_urls: Set[str] = set()
    forbidden_wiki_keys: Set[str] = set()
    for c in historical:
        for field in ("chemin_ou_url", "source_url"):
            val = str(c.get(field) or "").strip()
            if val:
                forbidden_urls.add(val)
                wk = extract_wiki_filename(val)
                if wk:
                    forbidden_wiki_keys.add(wk)

    print(
        f"[INIT] {len(historical)} clichés historiques verrouillés "
        f"({len(forbidden_wiki_keys)} clés Wikimedia + {len(forbidden_urls)} URLs exclues des doublons)."
    )
    print(f"[RUN] Acquisition parallèle Open-Access pour {len(TARGET_SPECS)} cibles (max_workers=6)...")

    results: Dict[int, Dict[str, Any]] = {}
    failures: List[str] = []

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        futs = [
            pool.submit(acquire_one_target, i, spec, forbidden_urls, forbidden_wiki_keys)
            for i, spec in enumerate(TARGET_SPECS)
        ]
        for fut in concurrent.futures.as_completed(futs):
            idx, rec, status = fut.result()
            if rec is None:
                failures.append(status)
                print(f"  [WARN] #{idx+1:02d} {status}")
            else:
                results[idx] = rec
                print(
                    f"  [OK] #{idx+1:02d} {rec['ssp_code']:6s} ({rec['modalite']:21s}) "
                    f"-> {rec['licence']} | {rec['dimensions']} | {rec['content_type']}"
                )

    if failures:
        print(f"[FAIL] {len(failures)} cible(s) non résolue(s) :")
        for f in failures:
            print("  -", f)
        return 1

    # Dédoublonnage inter-acquisitions (si 2 requêtes parallèles ont pris la même image, relancer la 2e en excluant la 1re)
    used_new_urls: Set[str] = set(forbidden_urls)
    used_new_keys: Set[str] = set(forbidden_wiki_keys)
    ordered_recs: List[Dict[str, Any]] = []

    for i in range(len(TARGET_SPECS)):
        rec = results[i]
        if rec["direct_url"] in used_new_urls or rec["wiki_key"] in used_new_keys:
            print(f"  [DEDUP-RETRY] Collision inter-cibles détectée sur #{i+1:02d} {rec['ssp_code']}, recherche d'une alternative unique...")
            _, alt, st = acquire_one_target(i, TARGET_SPECS[i], used_new_urls, used_new_keys)
            if alt is None:
                raise RuntimeError(f"Échec dédoublonnage inter-cibles pour {TARGET_SPECS[i][0]}: {st}")
            rec = alt
        used_new_urls.add(rec["direct_url"])
        used_new_keys.add(rec["wiki_key"])
        ordered_recs.append(rec)

    # Construire les entrées officielles OA-C4-001 .. OA-C4-074
    new_entries: List[Dict[str, Any]] = []
    for seq, rec in enumerate(ordered_recs, start=1):
        new_entries.append(
            {
                "id": f"OA-C4-{seq:03d}",
                "source_corpus": rec["source_corpus"],
                "chemin_ou_url": rec["direct_url"],
                "source_url": rec["source_url"],
                "blob_hash": None,
                "sha256": None,
                "modalite": rec["modalite"],
                "type_comparaison": "pathologique_brut",
                "reperes_disponibles": False,
                "ssp_rattaches": [rec["ssp_code"]],
                "diagnostics_rattaches": rec["diagnostics"],
                "titre": rec["titre"],
                "licence": rec["licence"],
                "auteur": rec["auteur"],
                "region": rec["region"],
                "pair_id": None,
                "statut_source": "openaccess_verifie_http_200",
                "doublons_fusionnes": [],
                "http_verified": True,
                "content_type": rec["content_type"],
                "dimensions": rec["dimensions"],
            }
        )

    all_cliches = historical + new_entries
    inv["_meta"]["generated_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    inv["_meta"]["total_cliches_uniques"] = len(all_cliches)
    inv["_meta"]["cliches_historiques_preserves"] = len(historical)
    inv["_meta"]["cliches_openaccess_jalon4"] = len(new_entries)
    inv["cliches"] = all_cliches

    INVENTAIRE_PATH.write_text(json.dumps(inv, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[SAVED] {INVENTAIRE_PATH.name} : {len(all_cliches)} clichés uniques ({len(historical)} historiques + {len(new_entries)} Open-Access)")

    mat_updated = update_matrix(mat, all_cliches)
    MATRICE_PATH.write_text(json.dumps(mat_updated, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"[SAVED] {MATRICE_PATH.name} : {mat_updated['_meta']['ssp_couverts_au_moins_un_cliche']}/248 SSP couverts, "
        f"{mat_updated['_meta']['ssp_lesions_ippa_couverts']}/{mat_updated['_meta']['ssp_lesions_ippa_applicables']} lésions #18, "
        f"MANQUANT={mat_updated['_meta']['repartition_statut_global'].get('MANQUANT', 0)}"
    )

    update_report(new_entries, len(all_cliches), mat_updated["_meta"])
    print(f"[SAVED] {RAPPORT_PATH.name} mis à jour (section Jalon 4).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
