#!/usr/bin/env python3
"""Construit le bundle autonome de l'application Pentade (5 espaces).

Sources lues en LECTURE SEULE dans Jeux_45_Spec :
  - conception/outils/systemes.py (14 systèmes, 124 organes, volets, glossaire)
  - conception/outils/transversales.py (12 lentilles cliniques)
  - conception/prototypes/moteur/tetrade.json (1083 nœuds rédigés, glossaire 210 termes)
  - conception/donnees/tetrade/sons.json (catalogue audio auscultation)
  - projets/lots/1_Tetrade_Fondation/3_Pharmacologie/T33_*.json (VIT-DIT-CAFé)

Sorties écrites UNIQUEMENT dans ce dossier (p7_pentade_5_espaces/) :
  - pentade_site/pentade-data.json
  - registre_pentade_ready.json
"""
from __future__ import annotations

import json
import pathlib
import re
import sys
import unicodedata
from datetime import datetime, timezone

HERE = pathlib.Path(__file__).resolve().parent
SITE_DIR = HERE / "pentade_site"
SRC_JEUX = pathlib.Path(r"c:\Users\viald\OneDrive\Documents\02_Projets_IA_et_Code\Jeux_45_Spec")
SRC_OUTILS = SRC_JEUX / "conception" / "outils"
SRC_MOTEUR = SRC_JEUX / "conception" / "prototypes" / "moteur"
SRC_TETRADE = SRC_JEUX / "conception" / "donnees" / "tetrade"
SRC_PHARM_LOT = SRC_JEUX / "projets" / "lots" / "1_Tetrade_Fondation" / "3_Pharmacologie"
REGISTRE_RESEAU = (
    pathlib.Path(r"c:\Users\viald\OneDrive\Documents\DOSSIER_LOCAL_Examen_Fédéral\_worktree_frontend_optimo")
    / "reseau"
    / "registre.json"
)


def slug(text: str) -> str:
    norm = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "_", norm).strip("_")[:36]


def court(text: str) -> str:
    return text.split(" (")[0].strip()


# Catalogue pharmacologique suisse (5e pilier Pentade) relié à pharmaco-reseau (#ouvrir=<id>)
PHARMACO_PAR_SYSTEME: dict[str, list[dict]] = {
    "sys_cardiovasculaire": [
        {
            "id": "cv_ieca",
            "classe": "Inhibiteurs de l'ECA (IECA)",
            "cible": "Enzyme de conversion de l'angiotensine (SRAA)",
            "vitdit": "V · Vasculaire / Hémodynamique",
            "molecules": ["Ramipril (Triatec)", "Lisinopril (Zestril)", "Enalapril (Reniten)", "Perindopril (Coversum)"],
            "indications": "HTA, ICFEr (réduction mortalité), post-SCA, néphroprotection diabétique.",
            "surveillance": "Créatinine, DFGe et K+ à J7-14 ; toux sèche (bradykinine), angio-œdème, grossesse CI.",
            "pharmacoId": "ramipril",
        },
        {
            "id": "cv_sartans",
            "classe": "Antagonistes AT1 (Sartans / ARA-II)",
            "cible": "Récepteur AT1 de l'angiotensine II",
            "vitdit": "V · Vasculaire / Hémodynamique",
            "molecules": ["Candésartan (Atacand)", "Valsartan (Diovan)", "Losartan (Cosaar)", "Sacubitril/Valsartan (Entresto)"],
            "indications": "HTA, ICFEr (ARNI en 1re ligne si toléré), néphropathie diabétique.",
            "surveillance": "K+, fonction rénale, PA ; wash-out 36 h obligatoire entre IECA et sacubitril/valsartan.",
            "pharmacoId": "candesartan",
        },
        {
            "id": "cv_bb",
            "classe": "Bêtabloquants cardiosélectifs",
            "cible": "Récepteurs bêta-1 adrénergiques myocardiques et nodaux",
            "vitdit": "F · Fonctionnel / Rythmologie",
            "molecules": ["Bisoprolol (Concor)", "Métoprolol succinate (Beloc ZOK)", "Carvédilol (Dilatrend)", "Nébivolol (Nebilet)"],
            "indications": "ICFEr, cardiopathie ischémique, contrôle de fréquence FA, HTA.",
            "surveillance": "FC (cible 55-65/min), PA, BAV II-III, ne jamais arrêter brutalement (effet rebond).",
            "pharmacoId": "bisoprolol",
        },
        {
            "id": "cv_diur",
            "classe": "Diurétiques (anse, thiazides, ARM)",
            "cible": "NKCC2 (anse), NCC (TCD), récepteur minéralocorticoïde",
            "vitdit": "V · Volémie / Congestion",
            "molecules": ["Torasémide (Torem)", "Furosémide (Lasix)", "Hydrochlorothiazide", "Spironolactone (Aldactone)", "Éplérénone (Inspra)"],
            "indications": "Congestion / OAP (anse), HTA (thiazides/indapamide), ICFEr (ARM).",
            "surveillance": "Ionogramme (Na+, K+), créatinine, volémie, acide urique, gynécomastie (spironolactone).",
            "pharmacoId": "torasemide",
        },
        {
            "id": "cv_antithromb",
            "classe": "Antithrombotiques (AAP et AOD)",
            "cible": "COX-1, P2Y12, Facteur Xa, Thrombine (IIa)",
            "vitdit": "V · Thrombose artérielle et veineuse",
            "molecules": ["Acide acétylsalicylique (Aspirine Cardio)", "Clopidogrel (Plavix)", "Ticagrélor (Brilique)", "Apixaban (Eliquis)", "Rivaroxaban (Xarelto)"],
            "indications": "SCA, prévention secondaire athérothrombotique, FA non valvulaire, MTEV (TVP/EP).",
            "surveillance": "Risque hémorragique, clairance créatinine (Cockcroft-Gault pour AOD), interactions CYP3A4/P-gp.",
            "pharmacoId": "apixaban",
        },
        {
            "id": "cv_statines",
            "classe": "Hypolipémiants (Statines, Ézétimibe, PCSK9)",
            "cible": "HMG-CoA réductase, NPC1L1, PCSK9",
            "vitdit": "D · Athérosclérose dégénérative",
            "molecules": ["Atorvastatine (Sortis)", "Rosuvastatine (Crestor)", "Ézétimibe (Ezetrol)", "Évolocumab (Repatha)"],
            "indications": "Prévention cardiovasculaire primaire et secondaire (cible LDL-C selon risque AGLA/ESC).",
            "surveillance": "Bilan lipidique à 6-8 semaines, myalgies/CK si symptômes, ALAT initial.",
            "pharmacoId": "atorvastatine",
        },
    ],
    "sys_respiratoire": [
        {
            "id": "resp_broncho",
            "classe": "Bronchodilatateurs inhalés (SABA, LABA, LAMA)",
            "cible": "Récepteurs bêta-2 bronchiques et muscariniques M3",
            "vitdit": "F · Bronchospasme / Obstruction",
            "molecules": ["Salbutamol (Ventolin)", "Formotérol (Oxis)", "Tiotropium (Spiriva)", "Glycopyrronium (Seebri)"],
            "indications": "Asthme (jamais LABA seul sans CSI), BPCO (LAMA/LABA en 1re ligne).",
            "surveillance": "Technique d'inhalation, tremblements, tachycardie, hypokaliémie (SABA), glaucome/rétention urinaire (LAMA).",
            "pharmacoId": "salbutamol",
        },
        {
            "id": "resp_csi",
            "classe": "Corticostéroïdes inhalés (CSI) et biothérapies",
            "cible": "Récepteur glucocorticoïde nucléaire, IL-4/13, IL-5, IgE",
            "vitdit": "I · Inflammation bronchique",
            "molecules": ["Budésonide/Formotérol (Symbicort)", "Fluticasone (Axotide)", "Dupilumab (Dupixent)", "Omalizumab (Xolair)"],
            "indications": "Traitement de fond de l'asthme (GINA : CSI-formotérol MART), BPCO éosinophilique.",
            "surveillance": "Rinçage buccal (candidose oropharyngée), dysphonie, risque de pneumonie (BPCO).",
            "pharmacoId": "budesonide",
        },
        {
            "id": "resp_o2",
            "classe": "Oxygénothérapie et mucolytiques / antifibrosants",
            "cible": "Transport d'O2 alvéolo-capillaire, récepteurs tyrosine kinase",
            "vitdit": "D · Insuffisance respiratoire / Fibrose",
            "molecules": ["Oxygène médical (cible SpO2 88-92 % si BPCO)", "Nintédanib (Ofev)", "Pirfénidone (Esbriet)"],
            "indications": "Hypoxémie aiguë ou chronique, fibrose pulmonaire idiopathique.",
            "surveillance": "Gazométrie artérielle en kPa (risque d'hypercapnie si BPCO), transaminases (antifibrosants).",
            "pharmacoId": "oxygene",
        },
    ],
    "sys_neurologique": [
        {
            "id": "neuro_antiepi",
            "classe": "Antiépileptiques de 1re ligne",
            "cible": "Protéine SV2A, canaux Na+ voltage-dépendants, GABA-A",
            "vitdit": "F · Hyperexcitabilité corticale",
            "molecules": ["Lévétiracétam (Keppra)", "Lamotrigine (Lamictal)", "Lacosamide (Vimpat)", "Lorazépam (Temesta IV)"],
            "indications": "Crises focales et généralisées, état de mal épileptique (benzodiazépine IV immédiate).",
            "surveillance": "Troubles comportementaux (lévétiracétam), rash/Stevens-Johnson (titration lente lamotrigine), tératogénicité (valproate CI femme en âge de procréer).",
            "pharmacoId": "levetiracetam",
        },
        {
            "id": "neuro_park",
            "classe": "Antiparkinsoniens dopaminergiques",
            "cible": "Voie nigro-striée (DOPA-décarboxylase, récepteurs D2/D3, MAO-B)",
            "vitdit": "D · Neurodégénérescence dopaminergique",
            "molecules": ["Lévodopa/Bensérazide (Madopar)", "Pramipexole (Sifrol)", "Rasagiline (Azilect)"],
            "indications": "Maladie de Parkinson (akinésie, rigidité, tremblement de repos).",
            "surveillance": "Hypotension orthostatique, dyskinésies, hallucinations, troubles du contrôle des impulsions (agonistes D2).",
            "pharmacoId": "levodopa",
        },
        {
            "id": "neuro_migraine",
            "classe": "Antimigraineux (crise et prophylaxie)",
            "cible": "Récepteurs 5-HT1B/1D, voie CGRP",
            "vitdit": "V · Neurovasculaire trigémino-vasculaire",
            "molecules": ["Sumatriptan (Imigran)", "Érénumab (Aimovig)", "Topiramate (Topamax)", "Propranolol (Inderal)"],
            "indications": "Crise migraineuse modérée à sévère (triptans), prophylaxie si >= 4 jours/mois.",
            "surveillance": "CI cardiovasculaire des triptans (coronaropathie, HTA non contrôlée), céphalées par abus médicamenteux.",
            "pharmacoId": "sumatriptan",
        },
    ],
    "sys_psyche_psychiatrie": [
        {
            "id": "psy_isrs",
            "classe": "Antidépresseurs (ISRS, IRSN)",
            "cible": "Transporteurs SERT et NET (sérotonine / noradrénaline)",
            "vitdit": "F · Humeur et anxiété",
            "molecules": ["Sertraline (Zoloft)", "Escitalopram (Cipralex)", "Venlafaxine (Efexor)", "Duloxétine (Cymbalta)"],
            "indications": "Épisode dépressif caractérisé, troubles anxieux, TOC, PTSD.",
            "surveillance": "Délai d'action 2-4 semaines, risque suicidaire initial, hyponatrémie (SIADH), allongement QTc (citalopram/escitalopram), syndrome sérotoninergique.",
            "pharmacoId": "sertraline",
        },
        {
            "id": "psy_ap",
            "classe": "Antipsychotiques atypiques et thymorégulateurs",
            "cible": "Récepteurs D2, 5-HT2A, voie inositol / GSK-3 (lithium)",
            "vitdit": "F · Psychose et trouble bipolaire",
            "molecules": ["Rispéridone (Risperdal)", "Quétiapine (Seroquel)", "Aripiprazole (Abilify)", "Lithium (Quilonorm)"],
            "indications": "Schizophrénie, manie aiguë, prophylaxie bipolaire.",
            "surveillance": "Syndrome métabolique (poids, glycémie, lipides), QTc, symptômes extrapyramidaux ; lithémie (0,6-0,8 mmol/l), créatinine, TSH.",
            "pharmacoId": "quetiapine",
        },
    ],
    "sys_endocrinien_metabolique": [
        {
            "id": "endo_diab",
            "classe": "Antidiabétiques (Metformine, iSGLT2, aGLP-1, Insuline)",
            "cible": "AMPK hépatique, SGLT2 rénal, récepteur GLP-1, récepteur insuline",
            "vitdit": "é · Métabolisme glucidique",
            "molecules": ["Metformine (Glucophage)", "Empagliflozine (Jardiance)", "Sémaglutide (Ozempic)", "Insuline glargine (Lantus)"],
            "indications": "Diabète de type 2 (protection cardio-rénale iSGLT2/aGLP-1 selon SSED), diabète de type 1 (insuline).",
            "surveillance": "DFGe (< 30 ml/min : arrêt metformine), acidocétose euglycémique (iSGLT2), hypoglycémies (insuline/sulfonylurées), HbA1c.",
            "pharmacoId": "metformine",
        },
        {
            "id": "endo_thyro",
            "classe": "Hormones thyroïdiennes et antithyroïdiens",
            "cible": "Récepteurs nucléaires TR-alpha/bêta, thyroperoxydase (TPO)",
            "vitdit": "é · Axe thyréotrope",
            "molecules": ["Lévothyroxine (Eltroxin / Euthyrox)", "Carbimazole (Néo-Mercazole)", "Propylthiouracile"],
            "indications": "Hypothyroïdie (substitution à jeun), hyperthyroïdie (Basedow).",
            "surveillance": "TSH à 6-8 semaines ; agranulocytose (NFS immédiate si fièvre/angine sous carbimazole), hépatotoxicité.",
            "pharmacoId": "levothyroxine",
        },
    ],
    "sys_digestif_hepatobiliaire": [
        {
            "id": "dig_ipp",
            "classe": "Inhibiteurs de la pompe à protons (IPP)",
            "cible": "Pompe H+/K+-ATPase des cellules pariétales gastriques",
            "vitdit": "I · Acido-peptique",
            "molecules": ["Pantoprazole (Pantozol)", "Oméprazole (Antramups)", "Ésoméprazole (Nexium)"],
            "indications": "RGO, ulcère gastroduodénal, éradication H. pylori, gastroprotection sous AINS à risque.",
            "surveillance": "Réévaluation régulière (smarter medicine), hypomagnésémie, carence B12, risque C. difficile.",
            "pharmacoId": "pantoprazole",
        },
        {
            "id": "dig_hepato",
            "classe": "Traitements de l'HTP et des MICI",
            "cible": "Récepteurs bêta-1/2 splanchniques, TNF-alpha, intégrine alpha4-bêta7",
            "vitdit": "A · Inflammation digestive / Cirrhose",
            "molecules": ["Carvédilol (HTP)", "Lactulose (Duphalac)", "Rifaximine (Xifaxan)", "Infliximab (Remicade)"],
            "indications": "Prévention rupture varices œsophagiennes, encéphalopathie hépatique, maladie de Crohn / RCUH.",
            "surveillance": "PA/FC, 2-3 selles molles/j (lactulose), dépistage TB/VHB avant anti-TNF.",
            "pharmacoId": "lactulose",
        },
    ],
    "sys_renal_uro_genital": [
        {
            "id": "ren_nephro",
            "classe": "Néphroprotecteurs et urologie (alpha-bloquants)",
            "cible": "SRAA, SGLT2 tubulaire proximal, récepteurs alpha-1A prostatiques",
            "vitdit": "D · Néphroprotection / Obstruction",
            "molecules": ["Dapagliflozine (Forxiga)", "Tamsulosine (Pradif)", "Finastéride (Proscar)", "Époétine alpha"],
            "indications": "Maladie rénale chronique protéinurique, hyperplasie bénigne de la prostate, anémie rénale.",
            "surveillance": "DFGe, kaliémie, albuminurie, hypotension orthostatique et syndrome de l'iris flasque (tamsulosine).",
            "pharmacoId": "tamsulosine",
        },
    ],
    "sys_hematologique_oncologique": [
        {
            "id": "hem_hemostase",
            "classe": "Anticoagulants parentéraux et facteurs de croissance",
            "cible": "Antithrombine III (Xa/IIa), récepteur G-CSF, ferroportine",
            "vitdit": "V · Hémostase et hématopoïèse",
            "molecules": ["Énoxaparine (Clexane)", "Héparine non fractionnée (Liquemin)", "Fer carboxymaltose (Ferinject)", "Filgrastim (Neupogen)"],
            "indications": "Thromboprophylaxie, EP/TVP, anémie ferriprive sévère, neutropénie fébrile.",
            "surveillance": "Plaquettes (TIH), anti-Xa / aPTT, hypophosphatémie (Ferinject), douleurs osseuses (G-CSF).",
            "pharmacoId": "enoxaparine",
        },
    ],
    "sys_infectieux_immunitaire": [
        {
            "id": "inf_ab",
            "classe": "Antibiotiques essentiels (directives SSI suisses)",
            "cible": "PLP (paroi bactérienne), ribosome 50S/30S, ADN gyrase",
            "vitdit": "I · Infections bactériennes",
            "molecules": ["Amoxicilline/Ac. clavulanique (Co-Amoxi)", "Ceftriaxone (Rocéphine)", "Pipéracilline/Tazobactam", "Vancomycine"],
            "indications": "PAC, pyélonéphrite, sepsis, méningite bactérienne, infections nosocomiales.",
            "surveillance": "Allergie vraie aux bêta-lactamines, désescalade à 48-72 h selon antibiogramme, taux résiduel (vancomycine), fonction rénale.",
            "pharmacoId": "amoxicilline",
        },
    ],
    "sys_locomoteur_rhumatologique": [
        {
            "id": "loc_antalg",
            "classe": "Antalgiques, AINS, DMARDs et anti-ostéoporotiques",
            "cible": "COX-1/2, DHFR/adénosine (MTX), RANKL / ostéoclastes",
            "vitdit": "A · Inflammation articulaire et os",
            "molecules": ["Paracétamol (Dafalgan)", "Ibuprofène (Irfen)", "Méthotrexate (MTX)", "Alendronate (Fosamax)", "Dénosumab (Prolia)"],
            "indications": "Douleur aiguë/chronique, polyarthrite rhumatoïde, ostéoporose fracturaire.",
            "surveillance": "Dose max paracétamol 4 g/j (2-3 g si cirrhose), rein/estomac/CV (AINS), acide folique + NFS/ALAT (MTX), rebond fracturaire si arrêt dénosumab.",
            "pharmacoId": "ibuprofene",
        },
    ],
    "sys_dermatologique": [
        {
            "id": "derm_top",
            "classe": "Dermocorticoïdes et immunomodulateurs topiques",
            "cible": "Récepteur glucocorticoïde cutané, calcineurine, IL-4/13",
            "vitdit": "A · Dermatoses inflammatoires",
            "molecules": ["Mométasone (Elocom, classe III)", "Clobétasol (Dermovate, classe IV)", "Tacrolimus topique (Protopic)", "Isotrétinoïne (Roaccutane)"],
            "indications": "Eczéma atopique, psoriasis, acné nodulo-kystique sévère.",
            "surveillance": "Atrophie cutanée (visage/plis : éviter classe IV), règle de l'unité phalangette ; programme strict de prévention de grossesse (isotrétinoïne).",
            "pharmacoId": "mometasone",
        },
    ],
    "sys_ophtalmologique_orl": [
        {
            "id": "orl_opht",
            "classe": "Collyres antiglaucomateux et sprays ORL",
            "cible": "Récepteurs FP prostaglandines, anhydrase carbonique, H1",
            "vitdit": "F · Pression intraoculaire et muqueuses ORL",
            "molecules": ["Latanoprost (Xalatan)", "Timolol collyre", "Mométasone nasal (Nasonex)", "Bétahistine (Betaserc)"],
            "indications": "Glaucome à angle ouvert, rhinite allergique, maladie de Ménière.",
            "surveillance": "Passage systémique des bêtabloquants en collyre (asthme, bradycardie), coloration de l'iris (latanoprost).",
            "pharmacoId": "latanoprost",
        },
    ],
    "sys_gyneco_obstetrical": [
        {
            "id": "gyn_horm",
            "classe": "Contraception, utérotoniques et tocolytiques",
            "cible": "Axe gonadotrope, récepteurs ocytocine, canaux calciques",
            "vitdit": "é · Obstétrique et gynécologie",
            "molecules": ["Lévonorgestrel SIU (Mirena)", "Ocytocine (Syntocinon)", "Nifédipine (tocolyse)", "Sulfate de magnésium (prééclampsie)"],
            "indications": "Contraception, hémorragie du post-partum, menace d'accouchement prématuré, éclampsie.",
            "surveillance": "Risque thromboembolique (œstroprogestatifs), réflexes ostéotendineux et FR sous MgSO4.",
            "pharmacoId": "ocytocine",
        },
    ],
    "sys_pediatrique_croissance_et": [
        {
            "id": "ped_base",
            "classe": "Posologies pédiatriques (mg/kg) et prophylaxies",
            "cible": "Adaptation pondérale, métabolisme vitamine D, immunité vaccinale",
            "vitdit": "C · Croissance et développement",
            "molecules": ["Paracétamol (15 mg/kg/dose, max 60 mg/kg/j)", "Ibuprofène (10 mg/kg/dose > 3 mois)", "Vitamine D3 (400 UI/j < 1 an)", "Salbutamol spray + chambre d'inhalation"],
            "indications": "Fièvre/douleur de l'enfant, rachitisme (prophylaxie OFSP), asthme/bronchiolite.",
            "surveillance": "Toujours calculer en mg/kg sans dépasser la dose adulte ; CI aspirine (syndrome de Reye) et codéine (< 12 ans).",
            "pharmacoId": "paracetamol",
        },
    ],
}

# Organes partagés : une seule maison, renvoi explicite LIENS sans duplication
SHARED_LINKS: dict[tuple[str, str], dict] = {
    ("Respiratoire", "Circulation pulmonaire"): {
        "cibleSysteme": "sys_cardiovasculaire",
        "cibleOrgane": "cv_circulation_pulmonaire",
        "label": "Voir Cardiovasculaire → Circulation pulmonaire",
    },
    ("Digestif & hépatobiliaire", "Pharynx"): {
        "cibleSysteme": "sys_respiratoire",
        "cibleOrgane": "resp_pharynx",
        "label": "Voir Respiratoire → Pharynx",
    },
    ("Hématologique & oncologique", "Thymus"): {
        "cibleSysteme": "sys_endocrinien_metabolique",
        "cibleOrgane": "org_endocr_thymus",
        "label": "Voir Endocrinien → Thymus",
    },
    ("Ophtalmologique & ORL", "Larynx"): {
        "cibleSysteme": "sys_respiratoire",
        "cibleOrgane": "resp_larynx",
        "label": "Voir Respiratoire → Larynx",
    },
}

# Repères 3D BodyParts3D par ancre anatomique
ANCHOR_3D: dict[str, dict] = {
    "coeur": {
        "label": "Cœur et gros vaisseaux (médiastin moyen)",
        "vues": ["Vue antérieure (face sternocostale)", "Vue latérale gauche (pointe et aorte)", "Vue postérieure (oreillette gauche et œsophage)", "Vue supérieure (crosse aortique)"],
        "reperes": [
            "Le cœur repose sur le centre tendineux du diaphragme, pointe en avant, en bas et à gauche (5e EIC ligne médioclaviculaire).",
            "L'aorte ascendante naît du VG, forme la crosse au-dessus de la bronche souche gauche puis descend contre le rachis.",
            "L'oreillette gauche est en contact direct avec l'œsophage (fenêtre privilégiée de l'échographie transœsophagienne).",
        ],
        "radio": "Rx thorax PA : bord droit = OD ; bord gauche = VG ; bouton aortique = crosse. CT injecté et IRM 4 cavités.",
    },
    "aorte": {
        "label": "Aorte thoracique, crosse et troncs supra-aortiques",
        "vues": ["Vue antérieure (crosse et 3 troncs)", "Vue latérale gauche (isthme aortique)", "Vue postérieure (aorte descendante)"],
        "reperes": [
            "Trois branches naissent de la crosse : tronc artériel brachiocéphalique, carotide commune gauche, sous-clavière gauche.",
            "L'isthme aortique (juste après la sous-clavière gauche) est le siège classique des ruptures traumatiques par décélération.",
            "L'aorte traverse le hiatus diaphragmatique en T12 et se bifurque en L4.",
        ],
        "radio": "Angio-CT aortique (examen de référence en urgence pour dissection ou rupture d'anévrisme).",
    },
    "poumon_d": {
        "label": "Poumons, arbre bronchique et plèvre",
        "vues": ["Vue antérieure (lobes et scissures)", "Vue médiastinale (hile pulmonaire)", "Vue postérieure (bases pulmonaires)"],
        "reperes": [
            "Poumon droit : 3 lobes (supérieur, moyen, inférieur) et 2 scissures ; poumon gauche : 2 lobes (lingula) et 1 scissure oblique.",
            "La bronche souche droite est plus courte, plus large et plus verticale (corps étrangers inhalés préférentiellement à droite).",
            "Les culs-de-sac costodiaphragmatiques postérieurs descendent jusqu'en T10-T12.",
        ],
        "radio": "Rx thorax PA + profil, CT thoracique haute résolution (HRCT) pour les pneumopathies interstitielles.",
    },
    "trachee": {
        "label": "Larynx, trachée et région cervicale antérieure",
        "vues": ["Vue antérieure (anneaux cartilagineux et thyroïde)", "Vue postérieure (membraneuse trachéale)"],
        "reperes": [
            "La trachée s'étend de C6 (cartilage cricoïde) à T4-T5 (carène, angle de Louis).",
            "L'isthme thyroïdien croise les 2e à 4e anneaux trachéaux ; les nerfs laryngés récurrents cheminent dans le sillon trachéo-œsophagien.",
        ],
        "radio": "CT cervical/thoracique, fibroscopie bronchique, échographie thyroïdienne.",
    },
    "cerveau": {
        "label": "Encéphale, tronc cérébral et polygone de Willis",
        "vues": ["Vue latérale (lobes et scissures)", "Vue médiane (corps calleux, tronc, cervelet)", "Vue inférieure (nerfs crâniens I-XII et Willis)"],
        "reperes": [
            "Lobe frontal (motricité, langage Broca), pariétal (sensibilité), temporal (audition, Wernicke, hippocampe), occipital (vision).",
            "Le polygone de Willis anastomose les systèmes carotidien interne et vertébro-basilaire autour de la selle turcique.",
        ],
        "radio": "CT cérébral sans contraste en urgence (exclure hémorragie), IRM cérébrale avec diffusion (AVC ischémique aigu).",
    },
    "rachis": {
        "label": "Rachis, moelle épinière et racines nerveuses",
        "vues": ["Vue latérale (courbures physiologiques)", "Coupe transversale (substance grise/blanche, faisceaux)"],
        "reperes": [
            "Le cône terminal médullaire se termine en L1-L2 chez l'adulte : ponction lombaire en L3-L4 ou L4-L5 sous la ligne bicrête.",
            "Cordons postérieurs (sensibilité profonde), tractus spinothalamique (thermo-algique), faisceau corticospinal (motricité).",
        ],
        "radio": "IRM médullaire en urgence devant tout syndrome de compression médullaire ou queue de cheval.",
    },
    "estomac": {
        "label": "Estomac, duodénum et carrefour épigastrique",
        "vues": ["Vue antérieure (fundus, corps, antre, pylore)", "Vue postérieure (arrière-cavité des épiploons)"],
        "reperes": [
            "La petite courbure est vascularisée par les artères gastriques gauche et droite ; le duodénum entoure la tête du pancréas.",
            "L'artère gastroduodénale chemine derrière le premier duodénum (risque d'hémorragie massive d'ulcère postérieur).",
        ],
        "radio": "Œso-gastro-duodénoscopie (OGD) en 1re intention ; CT abdominal injecté si suspicion de perforation.",
    },
    "foie": {
        "label": "Foie (segments de Couinaud), voies biliaires et système porte",
        "vues": ["Vue antérieure (lobes droit/gauche, ligament falciforme)", "Vue viscérale inférieure (hile hépatique et vésicule)"],
        "reperes": [
            "Double vascularisation : 75 % veine porte (sang digestif riche en nutriments), 25 % artère hépatique propre (O2).",
            "Huit segments fonctionnels de Couinaud ; la triade porte réunit veine porte, artère hépatique et voie biliaire principale.",
        ],
        "radio": "Échographie abdominale en 1re intention (voies biliaires, stéatose, cirrhose), IRM hépatique / MRCP.",
    },
    "reins": {
        "label": "Reins, loge rétropéritonéale et surrénales",
        "vues": ["Vue antérieure (pédicules rénaux)", "Coupe frontale (cortex, médullaire, calices, bassinet)"],
        "reperes": [
            "Organes rétropéritonéaux (T12-L3), le rein droit étant légèrement plus bas que le gauche sous le foie.",
            "La veine rénale gauche est longue et passe dans la pince aorto-mésentérique (syndrome casse-noisette).",
        ],
        "radio": "Échographie rénale (dilatation pyélocalicielle), CT low-dose sans contraste (lithiase urinaire).",
    },
    "bassin": {
        "label": "Petit bassin, organes pelviens et hanche",
        "vues": ["Vue antérieure (ceinture pelvienne)", "Coupe sagittale médiane (vessie, utérus/prostate, rectum)"],
        "reperes": [
            "Le plancher pelvien (muscle élévateur de l'anus) soutient vessie, utérus et rectum.",
            "Les vaisseaux iliaques internes et les uretères longent la paroi pelvienne latérale.",
        ],
        "radio": "Échographie pelvienne/endovaginale, IRM pelvienne (endométriose, stadification tumorale).",
    },
    "femur": {
        "label": "Membres, axes vasculaires et appareil locomoteur",
        "vues": ["Vue antérieure (axes artérioveineux et nerfs)", "Vue articulaire (genou, hanche, cheville)"],
        "reperes": [
            "Artère fémorale au pli de l'aine (milieu de l'arcade crurale), poplitée au creux poplité, tibiale postérieure et pédieuse.",
            "Le réseau veineux profond accompagne les artères ; les saphènes drainent le réseau superficiel.",
        ],
        "radio": "Écho-Doppler artériel/veineux (IPS, TVP), radiographie standard 2 incidences, IRM ostéo-articulaire.",
    },
}

COURBES_CATALOGUE: list[dict] = [
    {"id": "wiggers", "titre": "Cycle cardiaque (diagramme de Wiggers)", "systeme": "sys_cardiovasculaire", "unites": "mmHg · ml · ms"},
    {"id": "pv", "titre": "Boucle pression-volume du VG", "systeme": "sys_cardiovasculaire", "unites": "mmHg · ml"},
    {"id": "starling", "titre": "Couplage Frank-Starling & Guyton", "systeme": "sys_cardiovasculaire", "unites": "mmHg · l/min"},
    {"id": "ecg", "titre": "ECG 12 dérivations & QTc (Bazett/Fridericia)", "systeme": "sys_cardiovasculaire", "unites": "ms · mmol/l · °"},
    {"id": "pa", "titre": "Potentiel d'action cardiaque & antiarythmiques", "systeme": "sys_cardiovasculaire", "unites": "mV · ms"},
    {"id": "hemodyn", "titre": "Hémodynamique (PAM, Poiseuille, Laplace, Windkessel)", "systeme": "sys_cardiovasculaire", "unites": "mmHg · Wood · mm"},
    {"id": "starling_cap", "titre": "Échanges capillaires de Starling & œdème", "systeme": "sys_cardiovasculaire", "unites": "mmHg"},
    {"id": "do2", "titre": "Transport d'O2 (DO2 / VO2 / extraction)", "systeme": "sys_cardiovasculaire", "unites": "kPa · g/l · ml/min"},
    {"id": "bernoulli", "titre": "Équation de Bernoulli & continuité (RA)", "systeme": "sys_cardiovasculaire", "unites": "m/s · mmHg · cm2"},
    {"id": "ips", "titre": "Index de pression systolique (IPS / AOMI)", "systeme": "sys_cardiovasculaire", "unites": "mmHg · ratio"},
    {"id": "odc", "titre": "Dissociation de l'hémoglobine (Bohr / P50)", "systeme": "sys_respiratoire", "unites": "kPa · %"},
    {"id": "hh", "titre": "Henderson-Hasselbalch (équilibre acide-base)", "systeme": "sys_respiratoire", "unites": "kPa · mmol/l · pH"},
    {"id": "alveolaire", "titre": "Équation des gaz alvéolaires (altitude CH 1000 m)", "systeme": "sys_respiratoire", "unites": "kPa"},
    {"id": "gazometrie", "titre": "Lecture systématique des gaz du sang (Winter)", "systeme": "sys_respiratoire", "unites": "kPa · mmol/l · pH"},
    {"id": "spiro", "titre": "Spirométrie : boucle débit-volume", "systeme": "sys_respiratoire", "unites": "l · l/s"},
    {"id": "voies_centrales", "titre": "Voies aériennes centrales & Poiseuille", "systeme": "sys_respiratoire", "unites": "l · l/s · mm"},
    {"id": "compliance", "titre": "Compliance poumon-paroi & CRF", "systeme": "sys_respiratoire", "unites": "cmH2O · l"},
    {"id": "vq", "titre": "Rapport V/Q, effet shunt & espace mort", "systeme": "sys_respiratoire", "unites": "kPa · %"},
]


def load_python_module_ns(path: pathlib.Path) -> dict:
    ns: dict = {"__file__": str(path)}
    code = path.read_text(encoding="utf-8")
    exec(compile(code, str(path), "exec"), ns)
    return ns


def build_quiz_items(nodes_by_id: dict[str, dict], systems: list[dict]) -> list[dict]:
    """Génère des items de pratique active à partir des données rédigées (0 token)."""
    items: list[dict] = []
    # 1. Questions physiopathologie & sémiologie issues de tetrade.json
    patho_nodes = [n for n in nodes_by_id.values() if n.get("nature") == "Pathologie" and isinstance(n.get("bulle"), dict)]
    sign_atyp = [n for n in nodes_by_id.values() if n.get("type") == "Signe" and n.get("presentation") == "atypique"]

    # Map node -> systemeId
    def find_sys(nid: str) -> str:
        cur = nodes_by_id.get(nid)
        seen = set()
        while cur and cur.get("id") not in seen:
            seen.add(cur["id"])
            if cur.get("nature") == "Système":
                return cur["id"]
            parents = cur.get("de") or []
            if not parents:
                break
            cur = nodes_by_id.get(parents[0])
        return "sys_cardiovasculaire"

    # Build distractors pool from pathology names
    all_patho_names = [p["texte"] for p in patho_nodes]
    for idx, p in enumerate(patho_nodes[:36]):
        b = p["bulle"]
        clue = b.get("def") or b.get("pourquoi") or ""
        if len(clue) < 30:
            continue
        sys_id = find_sys(p["id"])
        correct = p["texte"]
        distractors = [nm for nm in all_patho_names if nm != correct][idx % 10 : (idx % 10) + 3]
        if len(distractors) < 3:
            distractors = [nm for nm in all_patho_names if nm != correct][:3]
        choices = [correct] + distractors[:3]
        # Deterministic rotation so answer isn't always index 0
        rot = idx % 4
        choices = choices[rot:] + choices[:rot]
        ans_idx = choices.index(correct)
        items.append(
            {
                "id": f"pq_patho_{idx}",
                "systemeId": sys_id,
                "espace": "physiopathologie",
                "palier": p.get("type", "Diagnostic"),
                "question": f"Quelle pathologie correspond le mieux à ce mécanisme : « {clue} » ?",
                "options": choices,
                "correct": ans_idx,
                "explication": b.get("retenir") or b.get("pourquoi") or clue,
            }
        )

    # 2. Questions signes atypiques (drapeaux rouges)
    for idx, sg in enumerate(sign_atyp[:20]):
        b = sg.get("bulle") or {}
        clue = b.get("pourquoi") or b.get("def") or ""
        if len(clue) < 25:
            continue
        sys_id = find_sys(sg["id"])
        correct = sg["texte"]
        other_signs = [s["texte"] for s in sign_atyp if s["texte"] != correct]
        distractors = other_signs[idx % max(1, len(other_signs) - 3) :][:3]
        if len(distractors) < 3:
            distractors = other_signs[:3]
        choices = [correct] + distractors[:3]
        rot = (idx + 1) % len(choices)
        choices = choices[rot:] + choices[:rot]
        items.append(
            {
                "id": f"pq_semio_{idx}",
                "systemeId": sys_id,
                "espace": "semiologie",
                "palier": "Signe atypique (rouge)",
                "question": f"Quel signe atypique est expliqué par : « {clue} » ?",
                "options": choices,
                "correct": choices.index(correct),
                "explication": b.get("retenir") or b.get("confusion") or clue,
            }
        )

    # 3. Questions Pharmacologie suisse AIPS
    all_classes = [c["classe"] for lst in PHARMACO_PAR_SYSTEME.values() for c in lst]
    q_idx = 0
    for sys_id, classes in PHARMACO_PAR_SYSTEME.items():
        for cl in classes:
            distractors = [nm for nm in all_classes if nm != cl["classe"]][q_idx % 12 : (q_idx % 12) + 3]
            if len(distractors) < 3:
                distractors = [nm for nm in all_classes if nm != cl["classe"]][:3]
            choices = [cl["classe"]] + distractors[:3]
            rot = (q_idx + 2) % 4
            choices = choices[rot:] + choices[:rot]
            items.append(
                {
                    "id": f"pq_pharm_{q_idx}",
                    "systemeId": sys_id,
                    "espace": "pharmacologie",
                    "palier": "Pharmacologie suisse (AIPS)",
                    "question": f"Quelle classe thérapeutique agit sur « {cl['cible']} » (ex. {cl['molecules'][0]}) ?",
                    "options": choices,
                    "correct": choices.index(cl["classe"]),
                    "explication": f"Indications : {cl['indications']} Surveillance : {cl['surveillance']}",
                }
            )
            q_idx += 1

    return items


def main() -> int:
    SITE_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Lire systemes.py et transversales.py en lecture seule
    sys_ns = load_python_module_ns(SRC_OUTILS / "systemes.py")
    tr_ns = load_python_module_ns(SRC_OUTILS / "transversales.py")
    raw_systemes: dict = sys_ns["SYSTEMES"]
    volets_anat: list[str] = sys_ns["VOLETS_ANATOMIE"]
    volets_physio: list[str] = sys_ns["VOLETS_PHYSIOLOGIE"]
    glossaire_sys: dict = sys_ns.get("GLOSSAIRE", {})
    lentilles_12: list[dict] = tr_ns["LENTILLES"]

    # 2. Lire tetrade.json, sons.json, T33 VIT-DIT-CAFé
    tetrade = json.loads((SRC_MOTEUR / "tetrade.json").read_text(encoding="utf-8"))
    sons_raw = json.loads((SRC_TETRADE / "sons.json").read_text(encoding="utf-8"))
    t33_raw = json.loads((SRC_PHARM_LOT / "T33_Pharmacologie_VIT-DIT-CAFe_par_organe.json").read_text(encoding="utf-8"))
    vit_dit_cafe = next(iter(t33_raw["fichiers"].values())).get("elements", [])

    nodes = tetrade.get("noeuds", [])
    nodes_by_id = {n["id"]: n for n in nodes}

    # Index children by parent id
    children_map: dict[str, list[str]] = {}
    for n in nodes:
        for pid in n.get("de") or []:
            children_map.setdefault(pid, []).append(n["id"])

    # Match system nodes from tetrade.json
    sys_nodes = [n for n in nodes if n.get("nature") == "Système"]
    sys_node_by_name = {n["texte"].lower(): n for n in sys_nodes}

    # Build structured 14 systems + 124 organes
    systems_out: list[dict] = []
    organes_total = 0
    for sys_name, org_list in raw_systemes.items():
        short_sys = court(sys_name).replace("&", "et")
        snode = sys_node_by_name.get(short_sys.lower())
        sid = snode["id"] if snode else "sys_" + slug(sys_name)
        scolor = (snode or {}).get("couleur", "#7a3fa0")
        sanchor = (snode or {}).get("organe", "coeur")

        # Organe nodes linked to this system in tetrade.json
        tet_org_ids = children_map.get(sid, [])
        tet_org_by_text = {nodes_by_id[oid]["texte"].lower(): nodes_by_id[oid] for oid in tet_org_ids if oid in nodes_by_id}

        organes_out = []
        for idx, (org_nom, org_ancre, org_topo) in enumerate(org_list):
            short_org = court(org_nom)
            onode = tet_org_by_text.get(short_org.lower())
            if not onode and idx < len(tet_org_ids):
                cand = nodes_by_id.get(tet_org_ids[idx])
                if cand and cand.get("nature") == "Organe":
                    onode = cand
            oid = onode["id"] if onode else f"org_{slug(sys_name)[:6]}_{slug(org_nom)}"
            lien_partage = SHARED_LINKS.get((sys_name, short_org)) or SHARED_LINKS.get((sys_name, org_nom))

            # Collect subtree per space for this organe
            espaces_nodes = {"anatomie": [], "physiologie": [], "semiologie": [], "physiopathologie": []}
            for cid in children_map.get(oid, []):
                cn = nodes_by_id.get(cid)
                if not cn:
                    continue
                esp = cn.get("espace")
                if esp in espaces_nodes:
                    sub_items = []
                    for gcid in children_map.get(cid, []):
                        gcn = nodes_by_id.get(gcid)
                        if gcn:
                            sub_items.append(
                                {
                                    "id": gcn["id"],
                                    "texte": gcn.get("texte", ""),
                                    "type": gcn.get("type", ""),
                                    "nature": gcn.get("nature", ""),
                                    "couleur": gcn.get("couleur", scolor),
                                    "presentation": gcn.get("presentation", ""),
                                    "fenetre": gcn.get("fenetre", ""),
                                    "son": gcn.get("son", ""),
                                    "bulle": gcn.get("bulle", {}),
                                }
                            )
                    espaces_nodes[esp].append(
                        {
                            "id": cn["id"],
                            "texte": cn.get("texte", ""),
                            "type": cn.get("type", ""),
                            "nature": cn.get("nature", ""),
                            "couleur": cn.get("couleur", scolor),
                            "bulle": cn.get("bulle", {}),
                            "items": sub_items,
                        }
                    )

            redige = any(len(v) > 0 for v in espaces_nodes.values())
            organes_out.append(
                {
                    "id": oid,
                    "nom": short_org,
                    "nomComplet": org_nom,
                    "systemeId": sid,
                    "ancre3d": org_ancre or sanchor,
                    "topo": org_topo,
                    "redige": redige,
                    "lienPartage": lien_partage,
                    "bulle": (onode or {}).get("bulle")
                    or {
                        "def": f"{org_nom} : structure du système {short_sys.lower()}.",
                        "retenir": "Explore les 5 espaces (Anatomie, Physiologie, Sémiologie, Physiopathologie, Pharmacologie) ci-dessous.",
                    },
                    "espaces": espaces_nodes,
                }
            )
            organes_total += 1

        systems_out.append(
            {
                "id": sid,
                "nom": short_sys,
                "nomComplet": sys_name,
                "couleur": scolor,
                "ancre3d": sanchor,
                "bulle": (snode or {}).get("bulle", {}),
                "organes": organes_out,
                "pharmacologie": PHARMACO_PAR_SYSTEME.get(sid, []),
            }
        )

    # Merge glossaire (tetrade.json + systemes.py)
    glossaire = dict(tetrade.get("glossaire", {}))
    glossaire.update(glossaire_sys)

    # Lentilles colors
    lentille_colors = {
        "PED": "#d63384",
        "GER": "#6f42c1",
        "GYN": "#b83280",
        "CHI": "#4a5568",
        "PSY": "#2f855a",
        "URG": "#c53030",
        "ONC": "#805ad5",
        "IMG": "#2b6cb0",
        "PAT": "#975a16",
        "REA": "#319795",
        "VOY": "#dd6b20",
        "PHA": "#b5482b",
    }
    lentilles_out = [
        {
            **l,
            "couleur": lentille_colors.get(l["id"], "#1f5fa8"),
        }
        for l in lentilles_12
    ]

    quiz_items = build_quiz_items(nodes_by_id, systems_out)

    bundle = {
        "meta": {
            "application": "Pentade — Sciences fondamentales (5 espaces)",
            "version": "1.0.0-p7",
            "genereLe": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "systemesCount": len(systems_out),
            "organesCount": organes_total,
            "noeudsTetradeCount": len(nodes),
            "courbesCount": len(COURBES_CATALOGUE),
            "lentillesCount": len(lentilles_out),
            "pharmacoClassesCount": sum(len(s["pharmacologie"]) for s in systems_out),
            "quizCount": len(quiz_items),
            "glossaireCount": len(glossaire),
            "pharmacoBaseUrl": "https://vialdjoukang-spec.github.io/Jeux_45_Spec/jeux/pharmaco-reseau/",
            "sonsBaseUrl": "https://vialdjoukang-spec.github.io/Jeux_45_Spec/conception/prototypes/moteur/",
            "model3dUrl": "https://vialdjoukang-spec.github.io/Jeux_45_Spec/conception/prototypes/moteur/corps.glb",
        },
        "espaces": [
            {"id": "anatomie", "numero": 1, "nom": "Anatomie", "icone": "🦴", "description": "14 systèmes → 124 organes, 6 volets structurels, renvois LIENS et visualiseur 3D"},
            {"id": "physiologie", "numero": 2, "nom": "Physiologie", "icone": "📈", "description": "Paramètres du simple au complexe et 18 courbes interactives calculées (kPa / mmHg)"},
            {"id": "semiologie", "numero": 3, "nom": "Sémiologie", "icone": "🩺", "description": "Temps IPPA, signes typiques vs atypiques en rouge, infobulles 4 rubriques et auscultation"},
            {"id": "physiopathologie", "numero": 4, "nom": "Physiopathologie", "icone": "⚡", "description": "4 paliers diagnostiques (Très fréquentes · Fréquentes · Urgences · Pièges) et bilan suisse"},
            {"id": "pharmacologie", "numero": 5, "nom": "Pharmacologie", "icone": "💊", "description": "Classes, cibles moléculaires, VIT-DIT-CAFé et molécules AIPS Swissmedic (#ouvrir=)"},
        ],
        "voletsAnatomie": volets_anat,
        "voletsPhysiologie": volets_physio,
        "rubriques": tetrade.get("rubriques", {}),
        "lentilles": lentilles_out,
        "vitDitCafe": vit_dit_cafe,
        "ancres3d": ANCHOR_3D,
        "courbes": COURBES_CATALOGUE,
        "sons": sons_raw.get("elements", []),
        "glossaire": glossaire,
        "systemes": systems_out,
        "pratique": quiz_items,
    }

    data_path = SITE_DIR / "pentade-data.json"
    data_path.write_text(json.dumps(bundle, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # Préparer le patch registre_pentade_ready.json (sans toucher à reseau/registre.json)
    registre_patch = {
        "note": "Patch prêt à appliquer sur reseau/registre.json lors de la publication de jeux/pentade/ dans Jeux_45_Spec.",
        "plateforme_id": "pentade",
        "entree_mise_a_jour": {
            "id": "pentade",
            "onglet": "Sciences fondamentales (Pentade)",
            "titre": "Anatomie, physiologie, sémiologie, physiopathologie, pharmacologie",
            "page": "https://vialdjoukang-spec.github.io/Jeux_45_Spec/jeux/pentade/",
            "depot": "Jeux_45_Spec",
            "sources_json": [
                "projets/lots/1_Tetrade_Fondation/",
                "conception/donnees/tetrade/",
                "conception/prototypes/moteur/tetrade.json",
                "conception/outils/systemes.py",
            ],
            "etat": f"en ligne : 5 espaces ({len(systems_out)} systèmes, {organes_total} organes, {len(COURBES_CATALOGUE)} courbes, {len(lentilles_out)} lentilles)",
            "icone": "🧬",
            "couleur": "#7a3fa0",
            "pages_associees": {
                "Plan de conception": "https://vialdjoukang-spec.github.io/Jeux_45_Spec/jeux/plans/pentade.html"
            },
        },
    }
    if REGISTRE_RESEAU.exists():
        reg = json.loads(REGISTRE_RESEAU.read_text(encoding="utf-8"))
        for p in reg.get("plateformes", []):
            if p.get("id") == "pentade":
                registre_patch["entree_actuelle"] = p
                break

    patch_path = HERE / "registre_pentade_ready.json"
    patch_path.write_text(json.dumps(registre_patch, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        f"[OK] pentade-data.json ({data_path.stat().st_size:,} octets) | "
        f"{len(systems_out)} systèmes | {organes_total} organes | "
        f"{len(COURBES_CATALOGUE)} courbes | {len(lentilles_out)} lentilles | "
        f"{len(quiz_items)} items Pratique | {len(glossaire)} glossaire"
    )
    print(f"[OK] registre_pentade_ready.json écrit ({patch_path.stat().st_size:,} octets)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
