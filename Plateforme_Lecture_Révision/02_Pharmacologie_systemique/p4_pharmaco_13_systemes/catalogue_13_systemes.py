# -*- coding: utf-8 -*-
"""
Catalogue structuré des 13 systèmes pharmacologiques restants (pratique suisse 100 % sourcée).
Chaque molécule est croisée dynamiquement avec aips_corpus_index.json par build_pharmaco_13_systemes.py.
Toutes les phrases sont verbales, sans italique, sans source étrangère isolée.
"""

GLOSSAIRE_BASE = {
    "AIPS": "L'AIPS désigne l'Information professionnelle officielle des médicaments publiée par Swissmedic (Refdata/SIMIS).",
    "DCI": "La dénomination commune internationale (DCI) identifie le principe actif indépendamment du nom de marque suisse.",
    "DFG": "Le débit de filtration glomérulaire (DFG) estime la fonction rénale en ml/min/1,73 m² pour adapter les posologies.",
    "ClCr": "La clairance de la créatinine (ClCr) estime l'élimination rénale d'un médicament selon la formule de Cockcroft-Gault.",
    "Child-Pugh": "Le score de Child-Pugh classe la gravité d'une cirrhose hépatique en stades A, B ou C pour guider l'adaptation posologique.",
    "CYP": "Les cytochromes P450 (CYP) sont des enzymes hépatiques qui métabolisent de nombreux médicaments et causent des interactions.",
    "ICFEr": "L'insuffisance cardiaque à fraction d'éjection réduite (ICFEr) correspond à une FEVG inférieure ou égale à 40 %.",
    "FEVG": "La fraction d'éjection ventriculaire gauche (FEVG) mesure le pourcentage de sang éjecté par le ventricule gauche à chaque battement.",
    "BPCO": "La bronchopneumopathie chronique obstructive (BPCO) associe une obstruction bronchique persistante et un déclin ventilatoire.",
    "CSI": "Les corticostéroïdes inhalés (CSI) réduisent localement l'inflammation bronchique dans l'asthme et certaines BPCO.",
    "SABA": "Les bêta-2-agonistes à courte durée d'action (SABA) assurent une bronchodilatation rapide en traitement de secours.",
    "LABA": "Les bêta-2-agonistes à longue durée d'action (LABA) maintiennent une bronchodilatation prolongée sur 12 à 24 heures.",
    "LAMA": "Les anticholinergiques muscariniques à longue durée d'action (LAMA) bloquent les récepteurs M3 bronchiques de façon prolongée.",
    "IPP": "Les inhibiteurs de la pompe à protons (IPP) bloquent de manière irréversible la pompe H+/K+-ATPase des cellules pariétales gastriques.",
    "MICI": "Les maladies inflammatoires chroniques de l'intestin (MICI) regroupent la maladie de Crohn et la rectocolite hémorragique.",
    "ISRS": "Les inhibiteurs sélectifs de la recapture de la sérotonine (ISRS) augmentent la disponibilité synaptique de la sérotonine.",
    "IRSN": "Les inhibiteurs de la recapture de la sérotonine et de la noradrénaline (IRSN) renforcent la neurotransmission monoaminergique.",
    "AINS": "Les anti-inflammatoires non stéroïdiens (AINS) inhibent les cyclo-oxygénases COX-1 et COX-2 pour réduire douleur et inflammation.",
    "DMARD": "Les traitements de fond antirhumatismaux (DMARD) freinent la destruction articulaire dans la polyarthrite rhumatoïde.",
    "HbA1c": "L'hémoglobine glyquée (HbA1c) reflète l'équilibre glycémique moyen sur les deux à trois derniers mois.",
    "SGLT2": "Le cotransporteur sodium-glucose de type 2 (SGLT2) assure la réabsorption rénale du glucose dans le tubule proximal.",
    "GLP-1": "Le glucagon-like peptide-1 (GLP-1) stimule la sécrétion d'insuline glucose-dépendante et ralentit la vidange gastrique.",
    "TSH": "La thyréostimuline (TSH) hypophysaire régule la sécrétion des hormones thyroïdiennes T4 et T3.",
    "QT": "L'intervalle QT sur l'électrocardiogramme mesure la durée de dépolarisation et de repolarisation ventriculaire.",
    "BAV": "Le bloc auriculo-ventriculaire (BAV) traduit un ralentissement ou une interruption de la conduction entre oreillettes et ventricules.",
    "PAS": "La pression artérielle systolique (PAS) représente la pression maximale exercée dans les artères lors de la contraction cardiaque.",
    "AVC": "L'accident vasculaire cérébral (AVC) correspond à un déficit neurologique focal aigu d'origine ischémique ou hémorragique.",
    "AOD": "Les anticoagulants oraux directs (AOD) inhibent sélectivement le facteur Xa ou la thrombine sans contrôle INR systématique.",
    "HBPM": "Les héparines de bas poids moléculaire (HBPM) potentialisent l'antithrombine avec une activité principalement anti-Xa.",
    "HNF": "L'héparine non fractionnée (HNF) potentialise l'antithrombine contre la thrombine et le facteur Xa avec suivi du TCA.",
    "VEMS": "Le volume expiratoire maximal par seconde (VEMS) quantifie l'obstruction bronchique lors d'une spirométrie.",
    "CRP": "La protéine C réactive (CRP) est un marqueur biologique sensible d'inflammation aiguë ou d'infection bactérienne.",
    "SRO": "Les sels de réhydratation orale (SRO) corrigent les pertes hydriques et électrolytiques lors d'une gastro-entérite.",
    "TDAH": "Le trouble du déficit de l'attention avec ou sans hyperactivité (TDAH) associe inattention, impulsivité et agitation motrice.",
    "BMR": "Les bactéries multirésistantes (BMR) résistent à plusieurs classes d'antibiotiques et exigent une antibiothérapie ciblée.",
    "SwissPedDose": "SwissPedDose est la base nationale suisse harmonisée de posologies pédiatriques mandatée par l'OFSP.",
    "OFSP": "L'Office fédéral de la santé publique (OFSP) édicte les recommandations sanitaires et vaccinales fédérales en Suisse.",
    "VIT DIT CAFÉ": "VIT DIT CAFÉ classe les atteintes en dix familles : Vasculaire, Infectieux, Traumatique, Dégénératif, Inflammatoire, Tumoral, Congénital, Auto-immun, Fonctionnel et Endocrinien.",
    "HTA": "L'hypertension artérielle (HTA) désigne une élévation chronique de la pression artérielle au-delà des seuils suisses.",
    "TSV": "La tachycardie supraventriculaire (TSV) naît au-dessus des ventricules, souvent par réentrée intranodale.",
    "SCA": "Le syndrome coronarien aigu (SCA) regroupe l'angor instable et l'infarctus du myocarde avec ou sans sus-décalage ST.",
    "EP": "L'embolie pulmonaire (EP) résulte de l'obstruction aiguë d'une artère pulmonaire par un embole généralement fibrino-cruorique.",
    "TVP": "La thrombose veineuse profonde (TVP) correspond à la formation d'un caillot dans une veine profonde, le plus souvent des membres inférieurs.",
    "FA": "La fibrillation auriculaire (FA) est une arythmie supraventriculaire caractérisée par une activation atriale chaotique.",
    "IRC": "L'insuffisance rénale chronique (IRC) traduit une baisse persistante du DFG ou une atteinte structurelle rénale durant plus de trois mois.",
    "HBP": "L'hyperplasie bénigne de la prostate (HBP) correspond à une augmentation non cancéreuse du volume prostatique gênant la miction.",
    "VIH": "Le virus de l'immunodéficience humaine (VIH) détruit progressivement les lymphocytes T CD4 sans traitement antirétroviral.",
    "VHB": "Le virus de l'hépatite B (VHB) infecte les hépatocytes et expose au risque de cirrhose et de carcinome hépatocellulaire.",
    "HSV": "Le virus Herpès simplex (HSV) provoque des lésions vésiculeuses récidivantes cutanéo-muqueuses ou des atteintes viscérales.",
    "PIO": "La pression intraoculaire (PIO) reflète l'équilibre entre production et drainage de l'humeur aqueuse dans l'œil.",
    "OMA": "L'otite moyenne aiguë (OMA) est une infection aiguë de l'oreille moyenne fréquente chez le jeune enfant.",
    "HPP": "L'hémorragie du post-partum (HPP) désigne une perte sanguine excessive après l'accouchement nécessitant une prise en charge immédiate.",
    "INR": "Le rapport international normalisé (INR) standardise la mesure du temps de prothrombine sous antivitamines K.",
    "TCA": "Le temps de céphaline activée (TCA) surveille l'anticoagulation par héparine non fractionnée.",
    "AOMI": "L'artériopathie oblitérante des membres inférieurs (AOMI) réduit le flux artériel périphérique par athérosclérose.",
}

# =====================================================================
# MOLÉCULES DES 13 SYSTÈMES RESTANTS
# Chaque entrée définit :
#   id, dci, marque, aips_queries (mots-clés pour matcher aips_corpus_index.json),
#   systeme, mecanisme, posologie[], adaptation{foie, rein}, CI[], EI[],
#   interactions[], piege, confusion
# =====================================================================
MOLECULES_13 = [
    # ---------- 1. RESPIRATOIRE ----------
    {
        "id": "salbutamol",
        "dci": "salbutamol",
        "marque": "Ventolin®",
        "aips_queries": ["ventolin", "salbutamol"],
        "systeme": "respiratoire",
        "mecanisme": "Le salbutamol stimule sélectivement les récepteurs bêta-2-adrénergiques bronchiques, ce qui relâche rapidement le muscle lisse des voies aériennes.",
        "posologie": [
            {"situation": "Crise d'asthme aiguë (adulte)", "dose": "100 à 200 µg (1 à 2 bouffées) en inhalation, renouvelable selon la réponse clinique."},
            {"situation": "Exacerbation sévère en nébulisation", "dose": "2,5 à 5 mg en nébulisation sous oxygène selon protocole HUG/CHUV."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation systématique n'est exigée en cas d'insuffisance hépatique.",
            "rein": "Aucune adaptation systématique n'est exigée en cas d'insuffisance rénale."
        },
        "CI": ["Hypersensibilité au salbutamol ou à un excipient", "Tachyarythmie sévère non contrôlée"],
        "EI": ["Tremblements fins des extrémités et tachycardie sinusale", "Hypokaliémie lors de doses répétées en nébulisation"],
        "interactions": ["Bêtabloquants non sélectifs : ils antagonisent la bronchodilatation et exposent au bronchospasme", "Diurétiques de l'anse ou thiazidiques : le cumul majore le risque d'hypokaliémie"],
        "piege": "Un usage isolé et fréquent de SABA sans corticostéroïde inhalé masque l'inflammation et augmente la mortalité de l'asthme.",
        "confusion": "Le salbutamol est un bronchodilatateur de secours rapide ; il ne remplace jamais le traitement de fond anti-inflammatoire."
    },
    {
        "id": "budesonide_formoterol",
        "dci": "budésonide + formotérol",
        "marque": "Symbicort® Turbuhaler®",
        "aips_queries": ["symbicort", "budesonide", "formoterol"],
        "systeme": "respiratoire",
        "mecanisme": "Le budésonide freine l'inflammation bronchique locale et le formotérol assure une bronchodilatation bêta-2 rapide et prolongée.",
        "posologie": [
            {"situation": "Asthme (stratégie MART, adulte)", "dose": "200/6 µg : 1 inhalation à la demande et 1 à 2 inhalations 2×/j en traitement de fond selon le palier."},
            {"situation": "BPCO symptomatique avec exacerbations", "dose": "200/6 µg ou 400/12 µg : 1 inhalation 2×/j selon la gravité."}
        ],
        "adaptation": {
            "foie": "L'insuffisance hépatique sévère augmente l'exposition systémique au budésonide et impose une surveillance clinique.",
            "rein": "Aucune adaptation posologique n'est requise en cas d'insuffisance rénale."
        },
        "CI": ["Hypersensibilité au budésonide, au formotérol ou au lactose inhalé"],
        "EI": ["Candidose oropharyngée et dysphonie évitées par le rinçage buccal après chaque prise", "Palpitations, tremblements et risque accru de pneumonie dans la BPCO"],
        "interactions": ["Inhibiteurs puissants du CYP3A4 (ritonavir, itraconazole) : ils élèvent l'exposition systémique au budésonide", "Bêtabloquants : ils réduisent l'effet bronchodilatateur du formotérol"],
        "piege": "Le patient doit se rincer la bouche à l'eau et recracher après chaque inhalation pour éviter une candidose buccale.",
        "confusion": "Le formotérol agit aussi vite qu'un SABA tout en restant un LABA, ce qui autorise son emploi en traitement de secours combiné au CSI."
    },
    {
        "id": "tiotropium",
        "dci": "tiotropium",
        "marque": "Spiriva® Respimat®",
        "aips_queries": ["spiriva", "tiotropium"],
        "systeme": "respiratoire",
        "mecanisme": "Le tiotropium bloque durablement les récepteurs muscariniques M3 bronchiques, ce qui diminue le tonus cholinergique et réduit la dyspnée.",
        "posologie": [
            {"situation": "BPCO et asthme sévère en ajout", "dose": "5 µg (2 bouffées de 2,5 µg Respimat®) 1×/j à heure fixe."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation n'est nécessaire en cas d'insuffisance hépatique.",
            "rein": "Si la ClCr descend sous 50 ml/min, le médecin évalue le rapport bénéfice-risque car l'élimination est surtout rénale."
        },
        "CI": ["Hypersensibilité à l'atropine ou à ses dérivés anticholinergiques"],
        "EI": ["Sécheresse buccale fréquente", "Rétention urinaire en cas d'HBP et poussée de glaucome à angle fermé"],
        "interactions": ["Autres anticholinergiques : l'association cumule les effets atropiniques et reste déconseillée"],
        "piege": "Le tiotropium ne soulage pas un bronchospasme aigu immédiat ; il sert exclusivement de traitement de fond.",
        "confusion": "Contrairement à l'ipratropium à courte durée d'action, le tiotropium se prend une seule fois par jour."
    },
    {
        "id": "fluticasone_inhal",
        "dci": "fluticasone propionate (inhalé)",
        "marque": "Axotide®",
        "aips_queries": ["axotide", "fluticasone"],
        "systeme": "respiratoire",
        "mecanisme": "La fluticasone inhibe la transcription des médiateurs pro-inflammatoires dans la muqueuse bronchique et diminue l'hyperréactivité.",
        "posologie": [
            {"situation": "Asthme persistant (adulte)", "dose": "100 à 500 µg 2×/j selon la sévérité clinique."}
        ],
        "adaptation": {
            "foie": "Une insuffisance hépatique sévère peut ralentir la clairance systémique de la fraction absorbée.",
            "rein": "Aucune adaptation rénale n'est nécessaire."
        },
        "CI": ["Hypersensibilité au principe actif ; ne traite pas un état de mal asthmatique isolé"],
        "EI": ["Candidose buccale et raucité vocale", "Freination surrénalienne aux doses élevées prolongées"],
        "interactions": ["Ritonavir et cobicistat : ils bloquent le CYP3A4 et déclenchent un syndrome de Cushing iatrogène"],
        "piege": "L'association avec le ritonavir est contre-indiquée en pratique à cause du risque d'insuffisance surrénalienne secondaire.",
        "confusion": "La fluticasone inhalée se distingue de la forme nasale utilisée dans la rhinite allergique."
    },
    {
        "id": "amoxicilline_clavulanate",
        "dci": "amoxicilline + acide clavulanique",
        "marque": "Augmentin®",
        "aips_queries": ["augmentin", "co-amoxicilline", "amoxicilline"],
        "systeme": "respiratoire",
        "mecanisme": "L'amoxicilline inhibe la synthèse de la paroi bactérienne et l'acide clavulanique neutralise les bêta-lactamases bactériennes.",
        "posologie": [
            {"situation": "Pneumonie communautaire ambulatoire avec comorbidités", "dose": "625 mg à 1 g (875/125 mg) 2 à 3×/j pendant 5 à 7 jours selon les recommandations suisses SSI."},
            {"situation": "Exacerbation bactérienne de BPCO", "dose": "625 mg 3×/j ou 1 g 2×/j pendant 5 jours."}
        ],
        "adaptation": {
            "foie": "Surveiller les transaminases en cas d'atteinte hépatique préalable ; arrêter si ictère cholestatique.",
            "rein": "Si le DFG descend sous 30 ml/min, espacer les prises toutes les 12 heures et éviter les comprimés à 1 g."
        },
        "CI": ["Allergie immédiate grave aux pénicillines ou aux bêta-lactamines", "Antécédent d'ictère ou d'hépatite cholestatique sous co-amoxicilline"],
        "EI": ["Diarrhée et colite à Clostridioides difficile", "Éruption cutanée et hépatite cholestatique retardée"],
        "interactions": ["Antivitamines K : l'INR peut s'élever et exige un contrôle", "Méthotrexate : l'excrétion rénale du méthotrexate diminue"],
        "piege": "Une pneumonie communautaire simple sans comorbidité se traite d'abord par amoxicilline seule afin d'épargner l'acide clavulanique.",
        "confusion": "L'éruption maculo-papuleuse sous amoxicilline au cours d'une mononucléose infectieuse ne constitue pas une allergie vraie aux pénicillines."
    },
    {
        "id": "nintedanib",
        "dci": "nintédanib",
        "marque": "Ofev®",
        "aips_queries": ["ofev", "nintedanib"],
        "systeme": "respiratoire",
        "mecanisme": "Le nintédanib inhibe les récepteurs tyrosine-kinase VEGFR, FGFR et PDGFR, ce qui ralentit la prolifération fibroblastique pulmonaire.",
        "posologie": [
            {"situation": "Fibrose pulmonaire idiopathique (adulte)", "dose": "150 mg 2×/j au cours d'un repas (réduction à 100 mg 2×/j si mauvaise tolérance)."}
        ],
        "adaptation": {
            "foie": "Contre-indiqué dans l'insuffisance hépatique modérée à sévère (Child-Pugh B ou C) ; réduire à 100 mg 2×/j en Child-Pugh A.",
            "rein": "Aucune adaptation n'est requise si la ClCr dépasse 30 ml/min."
        },
        "CI": ["Grossesse et allaitement (effet tératogène)", "Hypersensibilité à l'arachide ou au soja selon la formulation"],
        "EI": ["Diarrhée fréquente gérée par hydratation et lopéramide", "Élévation des transaminases et risque hémorragique ou thromboembolique"],
        "interactions": ["Inhibiteurs puissants de la P-gp (kétoconazole) : ils augmentent l'exposition au nintédanib", "Anticoagulants : ils augmentent le risque de saignement"],
        "piege": "Le nintédanib ralentit le déclin de la capacité vitale forcée mais ne guérit pas la fibrose déjà constituée.",
        "confusion": "Il ne doit pas être confondu avec les immunosuppresseurs, qui sont délétères dans la fibrose pulmonaire idiopathique pure."
    },

    # ---------- 2. DIGESTIF ET HÉPATOBILIAIRE ----------
    {
        "id": "omeprazole",
        "dci": "oméprazole",
        "marque": "Antramups®",
        "aips_queries": ["antramups", "omeprazol", "oméprazole"],
        "systeme": "digestif_hepatobiliaire",
        "mecanisme": "L'oméprazole bloque de façon irréversible la pompe H+/K+-ATPase des cellules pariétales gastriques, ce qui supprime la sécrétion acide.",
        "posologie": [
            {"situation": "Reflux gastro-œsophagien symptomatique", "dose": "20 mg 1×/j le matin 30 minutes avant le petit-déjeuner pendant 4 à 8 semaines."},
            {"situation": "Ulcère gastroduodénal", "dose": "20 à 40 mg 1×/j pendant 4 à 8 semaines, avec éradication d'Helicobacter pylori si présent."}
        ],
        "adaptation": {
            "foie": "Limiter la posologie à 10 à 20 mg/j en cas d'insuffisance hépatique sévère.",
            "rein": "Aucune adaptation rénale n'est nécessaire."
        },
        "CI": ["Hypersensibilité aux benzimidazolés substitués", "Association concomitante avec le nelfinavir"],
        "EI": ["Céphalées, nausées et diarrhée", "Hypomagnésémie, carence en vitamine B12 et risque de fracture ou d'infection à C. difficile au long cours"],
        "interactions": ["Clopidogrel : l'oméprazole inhibe le CYP2C19 et réduit l'activation du clopidogrel (préférer le pantoprazole)", "Méthotrexate à forte dose : son élimination diminue"],
        "piege": "Un traitement prolongé sans réévaluation expose à un effet rebond acide lors d'un arrêt brutal et à des effets indésirables évitables.",
        "confusion": "Chez un patient sous clopidogrel, le pantoprazole se préfère à l'oméprazole car il inhibe peu le CYP2C19."
    },
    {
        "id": "pantoprazole",
        "dci": "pantoprazole",
        "marque": "Pantozol®",
        "aips_queries": ["pantozol", "pantoprazol", "pantoprazole"],
        "systeme": "digestif_hepatobiliaire",
        "mecanisme": "Le pantoprazole inhibe sélectivement la pompe à protons gastrique avec un faible potentiel d'interaction sur le CYP2C19.",
        "posologie": [
            {"situation": "RGO, œsophagite érosive ou protection gastrique sous AINS", "dose": "20 à 40 mg 1×/j avant le repas du matin."},
            {"situation": "Hémorragie ulcéreuse haute (voie IV)", "dose": "80 mg IV en bolus puis 8 mg/h en perfusion continue pendant 72 heures selon protocole HUG/CHUV."}
        ],
        "adaptation": {
            "foie": "Ne pas dépasser 20 mg/j en cas d'insuffisance hépatique sévère.",
            "rein": "Aucune adaptation n'est nécessaire (ne pas dépasser 40 mg/j)."
        },
        "CI": ["Hypersensibilité au pantoprazole ou aux benzimidazolés"],
        "EI": ["Troubles digestifs mineurs et céphalées", "Néphrite interstitielle aiguë rare et hypomagnésémie au long cours"],
        "interactions": ["Médicaments dépendants du pH gastrique (kétoconazole, atazanavir) : leur absorption diminue"],
        "piege": "La voie intraveineuse ne se justifie que lorsque la voie orale est impossible ou dans l'hémorragie digestive haute prouvée.",
        "confusion": "Le pantoprazole possède la même efficacité anti-sécrétoire que l'oméprazole mais interagit moins avec le clopidogrel."
    },
    {
        "id": "mesalazine",
        "dci": "mésalazine",
        "marque": "Pentasa® / Asacol®",
        "aips_queries": ["pentasa", "asacol", "salofalk", "mesalazin", "mésalazine"],
        "systeme": "digestif_hepatobiliaire",
        "mecanisme": "La mésalazine (5-ASA) exerce un effet anti-inflammatoire topique sur la muqueuse colique en inhibant les prostaglandines et leucotriènes.",
        "posologie": [
            {"situation": "Poussée légère à modérée de rectocolite hémorragique", "dose": "2 à 4 g/j par voie orale, associés à une forme rectale (suppositoire ou lavement 1 g/j)."},
            {"situation": "Maintien de la rémission", "dose": "1,5 à 2 g/j en prise unique quotidienne."}
        ],
        "adaptation": {
            "foie": "Prudence et suivi des transaminases en cas d'atteinte hépatique.",
            "rein": "Contre-indiquée si l'insuffisance rénale est sévère ; contrôler la créatinine avant puis régulièrement pendant le traitement."
        },
        "CI": ["Hypersensibilité aux salicylés", "Insuffisance rénale ou hépatique sévère"],
        "EI": ["Néphrite interstitielle chronique rare mais réversible si détectée tôt", "Céphalées, douleurs abdominales et pancréatite aiguë rare"],
        "interactions": ["Azathioprine ou 6-mercaptopurine : le risque de myélosuppression augmente"],
        "piege": "Une diarrhée paradoxale fébrile dans les premières semaines peut traduire une intolérance aiguë à la mésalazine plutôt qu'une poussée de MICI.",
        "confusion": "La mésalazine est le traitement de référence de la rectocolite hémorragique, mais son efficacité reste limitée dans la maladie de Crohn."
    },
    {
        "id": "infliximab",
        "dci": "infliximab",
        "marque": "Remicade® / Remsima®",
        "aips_queries": ["remicade", "remsima", "inflectra", "infliximab"],
        "systeme": "digestif_hepatobiliaire",
        "mecanisme": "L'infliximab est un anticorps monoclonal chimérique qui neutralise le TNF-alpha soluble et membranaire pour éteindre l'inflammation muqueuse.",
        "posologie": [
            {"situation": "Maladie de Crohn ou RCH modérée à sévère", "dose": "5 mg/kg IV aux semaines 0, 2 et 6 en induction, puis toutes les 8 semaines en entretien."}
        ],
        "adaptation": {
            "foie": "Surveiller les transaminases et dépister l'hépatite B avant l'instauration.",
            "rein": "Aucune adaptation rénale n'est requise."
        },
        "CI": ["Tuberculose active ou infection bactérienne sévère non contrôlée", "Insuffisance cardiaque modérée à sévère (NYHA III-IV)"],
        "EI": ["Réactions à la perfusion et infections opportunistes (réactivation tuberculeuse)", "Apparition d'anticorps anti-infliximab réduisant l'efficacité"],
        "interactions": ["Vaccins vivants atténués : ils sont contre-indiqués sous anti-TNF", "Autres biothérapies immunosuppressives : cumul du risque infectieux"],
        "piege": "Un bilan pré-thérapeutique incluant dépistage de la tuberculose latente (IGRA) et sérologie VHB est obligatoire avant la première perfusion.",
        "confusion": "Contrairement à l'adalimumab administré en sous-cutané, l'infliximab s'administre en perfusion intraveineuse (ou relais SC dédié)."
    },
    {
        "id": "lactulose",
        "dci": "lactulose",
        "marque": "Duphalac®",
        "aips_queries": ["duphalac", "lactulose", "gatinar"],
        "systeme": "digestif_hepatobiliaire",
        "mecanisme": "Le lactulose est un disaccharide osmotique non absorbé que la flore colique acidifie, piégeant l'ammoniac sous forme d'ammonium éliminé dans les selles.",
        "posologie": [
            {"situation": "Constipation chronique", "dose": "15 à 30 ml/j par voie orale, à adapter selon la consistance des selles."},
            {"situation": "Encéphalopathie hépatique", "dose": "30 à 45 ml 3 à 4×/j afin d'obtenir 2 à 3 selles molles quotidiennes."}
        ],
        "adaptation": {
            "foie": "Indiqué spécifiquement dans l'encéphalopathie hépatique sans réduction de dose.",
            "rein": "Aucune adaptation rénale n'est nécessaire."
        },
        "CI": ["Occlusion intestinale ou risque de perforation digestive", "Galactosémie congénitale"],
        "EI": ["Ballonnements, flatulences et crampes abdominales en début de traitement", "Diarrhée et déshydratation hypernatrémique en cas de surdosage"],
        "interactions": ["Antibiotiques à large spectre non absorbés : ils peuvent réduire la fermentation colique du lactulose"],
        "piege": "Un surdosage provoque une déshydratation qui aggrave paradoxalement l'encéphalopathie hépatique.",
        "confusion": "Dans la cirrhose, le lactulose sert à abaisser l'ammoniémie et non seulement à traiter la constipation."
    },
    {
        "id": "acide_ursodesoxycholique",
        "dci": "acide ursodésoxycholique",
        "marque": "Ursofalk®",
        "aips_queries": ["ursofalk", "ursodesoxychol", "ursodésoxycholique"],
        "systeme": "digestif_hepatobiliaire",
        "mecanisme": "L'acide ursodésoxycholique remplace les acides biliaires hydrophobes toxiques, protège les cholangiocytes et diminue la saturation biliaire en cholestérol.",
        "posologie": [
            {"situation": "Cholangite biliaire primitive", "dose": "13 à 15 mg/kg/j répartis en 2 à 3 prises au cours des repas."},
            {"situation": "Dissolution de calculs cholestéroliques radiotransparents", "dose": "10 mg/kg/j le soir au coucher."}
        ],
        "adaptation": {
            "foie": "Surveiller les enzymes hépatiques tous les mois pendant les 3 premiers mois.",
            "rein": "Aucune adaptation rénale n'est exigée."
        },
        "CI": ["Cholécystite aiguë, angiocholite ou obstruction complète des voies biliaires", "Calculs biliaires calcifiés radio-opaques"],
        "EI": ["Selles pâteuses ou diarrhée modérée", "Calcification rare de calculs biliaires"],
        "interactions": ["Cholestyramine et antiacides à l'aluminium : ils lient le médicament dans l'intestin et imposent un délai de 2 heures"],
        "piege": "La cholécystectomie reste le traitement de référence de la lithiase biliaire symptomatique ; l'acide ursodésoxycholique ne remplace pas la chirurgie.",
        "confusion": "Son indication majeure fondée sur les preuves est la cholangite biliaire primitive et non la colique hépatique aiguë."
    },

    # ---------- 3. NEUROLOGIQUE ----------
    {
        "id": "levetiracetam",
        "dci": "lévétiracétam",
        "marque": "Keppra®",
        "aips_queries": ["keppra", "levetiracetam", "lévétiracétam"],
        "systeme": "neurologique",
        "mecanisme": "Le lévétiracétam se lie à la protéine vésiculaire synaptique SV2A, ce qui module la libération des neurotransmetteurs et limite l'hyperexcitabilité neuronale.",
        "posologie": [
            {"situation": "Épilepsie focale ou généralisée (adulte)", "dose": "Débuter à 500 mg 2×/j, puis titrer jusqu'à 1500 mg 2×/j selon la réponse."},
            {"situation": "État de mal épileptique (2e ligne IV)", "dose": "60 mg/kg IV (max 4500 mg) sur 10 minutes selon protocole CHUV/HUG."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation en Child-Pugh A ou B ; réduire de moitié si Child-Pugh C avec ClCr < 60 ml/min.",
            "rein": "Adapter impérativement à la ClCr : 250 à 750 mg 2×/j si ClCr 30–49 ml/min, 250 à 500 mg 2×/j si ClCr < 30 ml/min."
        },
        "CI": ["Hypersensibilité au lévétiracétam ou aux dérivés de la pyrrolidone"],
        "EI": ["Somnolence, asthénie et vertiges", "Irritabilité, labilité émotionnelle et troubles psychiatriques comportementaux"],
        "interactions": ["Très peu d'interactions CYP ; le méthotrexate à haute dose peut voir sa clairance ralentie"],
        "piege": "Une irritabilité sévère ou des idées suicidaires imposent une réévaluation psychiatrique et un changement d'antiépileptique.",
        "confusion": "Contrairement à la carbamazépine ou à la phénytoïne, le lévétiracétam n'induit pas les cytochromes hépatiques."
    },
    {
        "id": "levodopa_benserazide",
        "dci": "lévodopa + bensérazide",
        "marque": "Madopar®",
        "aips_queries": ["madopar", "levodopa", "lévodopa"],
        "systeme": "neurologique",
        "mecanisme": "La lévodopa traverse la barrière hémato-encéphalique pour se convertir en dopamine striatale, tandis que le bensérazide bloque sa décarboxylation périphérique.",
        "posologie": [
            {"situation": "Maladie de Parkinson idiopathique (initiation)", "dose": "Débuter à 62,5 mg (50/12,5 mg) 3×/j, puis augmenter progressivement jusqu'à 300 à 800 mg/j de lévodopa répartis en 3 à 4 prises."}
        ],
        "adaptation": {
            "foie": "Surveillance clinique et biologique en cas d'insuffisance hépatique sévère.",
            "rein": "Prudence si insuffisance rénale sévère, sans schéma fixe."
        },
        "CI": ["Glaucome à angle fermé non traité", "Association avec les IMAO non sélectifs", "Psychose sévère décompensée"],
        "EI": ["Nausées, hypotension orthostatique et somnolence diurne", "Dyskinésies et fluctuations motrices (fin de dose) après plusieurs années"],
        "interactions": ["Antipsychotiques neuroleptiques et métoclopramide : ils bloquent les récepteurs D2 et aggravent le syndrome parkinsonien", "Repas riches en protéines : ils diminuent l'absorption digestive de la lévodopa"],
        "piege": "Un arrêt brutal de la lévodopa expose à un syndrome akineto-rigide fébrile proche du syndrome malin des neuroleptiques.",
        "confusion": "En cas de nausées sous lévodopa, seule la dompéridone périphérique convient ; le métoclopramide est formellement contre-indiqué."
    },
    {
        "id": "sumatriptan",
        "dci": "sumatriptan",
        "marque": "Imigran®",
        "aips_queries": ["imigran", "sumatriptan"],
        "systeme": "neurologique",
        "mecanisme": "Le sumatriptan active sélectivement les récepteurs sérotoninergiques 5-HT1B/1D, ce qui réduit la vasodilatation méningée et la libération de CGRP.",
        "posologie": [
            {"situation": "Crise de migraine aiguë (voie orale)", "dose": "50 mg (ou 100 mg) dès le début de la céphalée ; renouvelable une fois après 2 heures (max 300 mg/24 h)."},
            {"situation": "Algie vasculaire de la face ou crise sévère (SC)", "dose": "6 mg en injection sous-cutanée (max 12 mg/24 h)."}
        ],
        "adaptation": {
            "foie": "Limiter à 50 mg en cas d'insuffisance hépatique légère à modérée ; contre-indiqué si sévère.",
            "rein": "Prudence en cas d'insuffisance rénale sévère."
        },
        "CI": ["Cardiopathie ischémique, antécédent d'AVC ou d'AOMI et HTA non contrôlée", "Association dans les 24 heures avec un dérivé ergoté ou un autre triptan"],
        "EI": ["Sensation d'oppression thoracique ou cervicale transitoire (syndrome des triptans)", "Bouffées vasomotrices et céphalées par abus médicamenteux si usage > 10 j/mois"],
        "interactions": ["ISRS et IRSN : vigilance vis-à-vis du syndrome sérotoninergique", "IMAO-A : contre-indication dans les 2 semaines suivant l'arrêt"],
        "piege": "Le sumatriptan se prend au début de la phase céphalalgique et non pendant l'aura visuelle où il reste inefficace.",
        "confusion": "Les triptans traitent la crise aiguë et ne constituent jamais un traitement prophylactique de la migraine."
    },
    {
        "id": "alteplase",
        "dci": "altéplase",
        "marque": "Actilyse®",
        "aips_queries": ["actilyse", "alteplase", "altéplase"],
        "systeme": "neurologique",
        "mecanisme": "L'altéplase est un activateur tissulaire recombinant du plasminogène (rt-PA) qui convertit le plasminogène lié à la fibrine en plasmine fibrinolytique.",
        "posologie": [
            {"situation": "AVC ischémique aigu (< 4,5 h, Stroke Center suisse)", "dose": "0,9 mg/kg IV (max 90 mg) : 10 % en bolus sur 1 minute, puis 90 % en perfusion sur 60 minutes."}
        ],
        "adaptation": {
            "foie": "Contre-indiquée en cas d'insuffisance hépatique sévère avec coagulopathie ou varices œsophagiennes.",
            "rein": "Aucune adaptation posologique spécifique."
        },
        "CI": ["Hémorragie intracrânienne à l'imagerie ou antécédent d'hémorragie cérébrale", "PA > 185/110 mmHg réfractaire ou traitement anticoagulant actif (INR > 1,7, AOD récent)"],
        "EI": ["Hémorragie intracrânienne symptomatique", "Angio-œdème orolingual (surtout sous IEC) et saignements systémiques"],
        "interactions": ["Anticoagulants et antiagrégants : aucun antithrombotique ne s'administre dans les 24 heures suivant la thrombolyse sans imagerie de contrôle"],
        "piege": "L'exclusion formelle d'une hémorragie cérébrale par CT ou IRM et le contrôle de la glycémie précèdent toujours le bolus.",
        "confusion": "La dose d'altéplase diffère entre l'AVC ischémique (0,9 mg/kg max 90 mg) et l'embolie pulmonaire massive (100 mg sur 2 h)."
    },
    {
        "id": "ocrelizumab",
        "dci": "ocrélizumab",
        "marque": "Ocrevus®",
        "aips_queries": ["ocrevus", "ocrelizumab", "ocrélizumab"],
        "systeme": "neurologique",
        "mecanisme": "L'ocrélizumab est un anticorps monoclonal anti-CD20 humanisé qui déplète sélectivement les lymphocytes B impliqués dans la démyélinisation.",
        "posologie": [
            {"situation": "Sclérose en plaques rémittente ou primaire progressive", "dose": "Dose initiale de 600 mg IV fractionnée en deux perfusions de 300 mg à 14 jours d'intervalle, puis 600 mg IV tous les 6 mois."}
        ],
        "adaptation": {
            "foie": "Dépister obligatoirement l'hépatite B active ou occulte avant le traitement.",
            "rein": "Aucune adaptation rénale n'est nécessaire."
        },
        "CI": ["Infection active sévère ou réactivation du VHB", "Immunodépression sévère ou néoplasie active connue"],
        "EI": ["Réactions liées à la perfusion prévenues par prémédication corticoïde et antihistaminique", "Infections respiratoires, herpétiques et hypogammaglobulinémie au long cours"],
        "interactions": ["Vaccins vivants atténués : contre-indiqués ; les vaccins inactivés s'administrent au moins 4 semaines avant la perfusion"],
        "piege": "La réactivation du virus de l'hépatite B peut être fulminante sans dépistage préalable (AgHBs, anti-HBc).",
        "confusion": "L'ocrélizumab cible les lymphocytes B CD20+ et se distingue des interférons bêta par sa haute efficacité sur les poussées."
    },

    # ---------- 4. PSYCHÉ ----------
    {
        "id": "sertraline",
        "dci": "sertraline",
        "marque": "Zoloft® / Sertraline Spirig HC®",
        "aips_queries": ["zoloft", "sertraline"],
        "systeme": "psyche",
        "mecanisme": "La sertraline inhibe sélectivement la recapture neuronale de la sérotonine (ISRS), ce qui restaure progressivement la régulation thymique et anxieuse.",
        "posologie": [
            {"situation": "Épisode dépressif majeur et trouble panique", "dose": "Débuter à 50 mg 1×/j (25 mg/j en trouble panique), puis augmenter par paliers de 50 mg jusqu'à 200 mg/j."}
        ],
        "adaptation": {
            "foie": "Réduire la dose ou espacer les prises en cas d'insuffisance hépatique ; éviter en Child-Pugh C.",
            "rein": "Aucune adaptation rénale n'est nécessaire."
        },
        "CI": ["Association avec un IMAO (respecter un intervalle libre de 14 jours)", "Association avec le pimozide"],
        "EI": ["Nausées initiales, insomnie ou somnolence et dysfonction sexuelle", "Hyponatrémie par SIADH chez le sujet âgé et risque de saignement digestif"],
        "interactions": ["AINS et anticoagulants : ils majorent le risque d'hémorragie digestive haute", "Tramadol, triptans et millepertuis : ils exposent au syndrome sérotoninergique"],
        "piege": "L'effet antidépresseur demande 2 à 4 semaines ; surveiller de près le risque suicidaire en début de traitement chez les jeunes adultes.",
        "confusion": "La sertraline est l'ISRS privilégié après un infarctus du myocarde grâce à son profil cardiovasculaire favorable."
    },
    {
        "id": "venlafaxine",
        "dci": "venlafaxine",
        "marque": "Efexor® ER",
        "aips_queries": ["efexor", "venlafaxin", "venlafaxine"],
        "systeme": "psyche",
        "mecanisme": "La venlafaxine inhibe la recapture de la sérotonine dès les faibles doses puis celle de la noradrénaline au-delà de 150 mg/j (IRSN).",
        "posologie": [
            {"situation": "Dépression majeure et trouble anxieux généralisé", "dose": "75 mg 1×/j à libération prolongée, augmentable jusqu'à 225 mg/j (375 mg/j en milieu spécialisé)."}
        ],
        "adaptation": {
            "foie": "Réduire la dose quotidienne de 50 % en cas d'insuffisance hépatique légère à modérée.",
            "rein": "Réduire la dose de 25 à 50 % si le DFG descend sous 30 ml/min."
        },
        "CI": ["Association avec un IMAO irréversible", "Hypertension artérielle sévère non contrôlée"],
        "EI": ["Élévation dose-dépendante de la pression artérielle et hypersudation", "Syndrome de sevrage marqué (vertiges, décharges électriques) en cas d'arrêt brusque"],
        "interactions": ["Autres sérotoninergiques (tramadol, lithium, millepertuis) : risque de syndrome sérotoninergique"],
        "piege": "La pression artérielle se contrôle avant l'initiation puis après chaque augmentation de palier au-dessus de 150 mg/j.",
        "confusion": "L'arrêt de la venlafaxine doit toujours être progressif sur plusieurs semaines en raison de sa courte demi-vie."
    },
    {
        "id": "risperidone",
        "dci": "rispéridone",
        "marque": "Risperdal®",
        "aips_queries": ["risperdal", "risperidon", "rispéridone"],
        "systeme": "psyche",
        "mecanisme": "La rispéridone bloque préférentiellement les récepteurs sérotoninergiques 5-HT2A et dopaminergiques D2, réduisant les symptômes psychotiques positifs.",
        "posologie": [
            {"situation": "Schizophrénie (adulte)", "dose": "Débuter à 2 mg/j, puis titrer vers 4 à 6 mg/j en 1 à 2 prises."}
        ],
        "adaptation": {
            "foie": "Diviser par deux la dose initiale et les paliers d'augmentation en cas d'atteinte hépatique.",
            "rein": "Diviser par deux la dose initiale et les paliers en cas d'insuffisance rénale."
        },
        "CI": ["Hypersensibilité au principe actif ; prudence extrême dans les démences du sujet âgé (surmortalité cérébrovasculaire)"],
        "EI": ["Hyperprolactinémie (galactorrhée, aménorrhée) et symptômes extrapyramidaux dose-dépendants", "Prise de poids, syndrome métabolique et allongement du QT"],
        "interactions": ["Inhibiteurs du CYP2D6 (fluoxétine, paroxétine) : ils augmentent la concentration de rispéridone", "Lévodopa : antagonisme pharmacologique mutuel"],
        "piege": "Au-delà de 6 mg/j, le risque de syndrome extrapyramidal augmente fortement sans gain d'efficacité antipsychotique.",
        "confusion": "Bien que classée atypique, la rispéridone élève la prolactine plus fortement que la quétiapine ou l'aripiprazole."
    },
    {
        "id": "lithium",
        "dci": "carbonate de lithium",
        "marque": "Quilonorm® / Priadel®",
        "aips_queries": ["quilonorm", "priadel", "lithiofor", "lithium"],
        "systeme": "psyche",
        "mecanisme": "Le lithium module les seconds messagers intracellulaires (inositol, GSK-3bêta), ce qui stabilise l'humeur et réduit spécifiquement le risque suicidaire.",
        "posologie": [
            {"situation": "Trouble bipolaire (prophylaxie et manie)", "dose": "Adapter selon la lithiémie résiduelle à 12 heures : cible 0,6 à 0,8 mmol/l en entretien (0,8 à 1,0 mmol/l en manie)."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation hépatique (élimination exclusivement rénale).",
            "rein": "Contre-indiqué en cas d'insuffisance rénale sévère ; contrôler la créatinine et la TSH tous les 3 à 6 mois."
        },
        "CI": ["Insuffisance rénale sévère ou déshydratation hyponatrémique", "Syndrome de Brugada ou trouble grave du rythme cardiaque"],
        "EI": ["Tremblements fins, polyurie-polydipsie (diabète insipide néphrogénique) et hypothyroïdie", "Intoxication aiguë (ataxie, dysarthrie, confusion, convulsions) dès > 1,5 mmol/l"],
        "interactions": ["AINS, IEC, sartans et diurétiques thiazidiques : ils diminuent l'excrétion rénale du lithium et déclenchent une intoxication"],
        "piege": "Toute déshydratation (fièvre, gastro-entérite) ou prise d'AINS en automédication peut précipiter une intoxication sévère au lithium.",
        "confusion": "La lithiémie se prélève exactement 12 heures après la dernière prise du soir, avant la dose du matin."
    },
    {
        "id": "lorazepam",
        "dci": "lorazépam",
        "marque": "Temesta®",
        "aips_queries": ["temesta", "lorazepam", "lorazépam"],
        "systeme": "psyche",
        "mecanisme": "Le lorazépam potentialise l'action inhibitrice du GABA sur les récepteurs GABA-A, produisant un effet anxiolytique, sédatif et anticonvulsivant rapide.",
        "posologie": [
            {"situation": "Anxiété aiguë sévère ou crise d'agitation", "dose": "0,5 à 1 mg par voie orale ou sublinguale (Expidet®), durée strictement limitée à 2 à 4 semaines."},
            {"situation": "État de mal épileptique (1re ligne IV)", "dose": "4 mg IV lent (0,1 mg/kg), renouvelable une fois après 5 à 10 minutes."}
        ],
        "adaptation": {
            "foie": "Préféré aux autres benzodiazépines grâce à sa glucuronoconjugaison directe, mais prudence si encéphalopathie hépatique.",
            "rein": "Réduire la dose initiale en cas d'insuffisance rénale sévère."
        },
        "CI": ["Myasthénie grave et insuffisance respiratoire sévère", "Syndrome d'apnées du sommeil sévère non appareillé"],
        "EI": ["Sédation, chutes chez le sujet âgé et troubles mnésiques antérogrades", "Dépendance physique et syndrome de sevrage grave à l'arrêt brutal"],
        "interactions": ["Opioïdes et alcool : dépression respiratoire potentiellement fatale"],
        "piege": "Une prescription prolongée de benzodiazépines installe une dépendance rapide ; planifier la décroissance dès l'ordonnance initiale.",
        "confusion": "L'antidote spécifique flumazénil ne s'emploie pas en cas de co-intoxication par antidépresseurs tricycliques en raison du risque convulsif."
    },
    {
        "id": "methylphenidate",
        "dci": "méthylphénidate",
        "marque": "Ritaline® / Concerta®",
        "aips_queries": ["ritalin", "concerta", "medikinet", "methylphenidat", "méthylphénidate"],
        "systeme": "psyche",
        "mecanisme": "Le méthylphénidate inhibe la recapture de la dopamine et de la noradrénaline dans le cortex préfrontal, améliorant l'attention et le contrôle inhibiteur.",
        "posologie": [
            {"situation": "TDAH (enfant >= 6 ans et adulte)", "dose": "Débuter à 10 à 18 mg/j le matin en forme prolongée, puis titrer progressivement (max 60 à 72 mg/j selon la spécialité)."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation spécifique documentée, prudence en atteinte sévère.",
            "rein": "Aucune adaptation rénale n'est exigée."
        },
        "CI": ["Glaucome, phéochromocytome, hyperthyroïdie et cardiopathie structurelle sévère", "Association avec les IMAO non sélectifs ou psychose aiguë"],
        "EI": ["Diminution de l'appétit avec ralentissement pondéral et insomnie d'endormissement", "Élévation modérée de la fréquence cardiaque et de la pression artérielle"],
        "interactions": ["Antihypertenseurs : leur effet tensionnel peut être atténué", "IMAO : risque de crise hypertensive"],
        "piege": "Le suivi inclut systématiquement le poids, la taille (chez l'enfant), la pression artérielle et la fréquence cardiaque tous les 6 mois.",
        "confusion": "En Suisse, le méthylphénidate relève de la loi sur les stupéfiants et exige une ordonnance à souche."
    },
    {
        "id": "acamprosate",
        "dci": "acamprosate",
        "marque": "Campral®",
        "aips_queries": ["campral", "acamprosate"],
        "systeme": "psyche",
        "mecanisme": "L'acamprosate module la transmission glutamatergique NMDA et GABAergique, réduisant l'envie impérieuse de boire après le sevrage alcoolique.",
        "posologie": [
            {"situation": "Maintien de l'abstinence alcoolique (poids >= 60 kg)", "dose": "666 mg (2 comprimés à 333 mg) 3×/j au cours des repas pendant 6 à 12 mois."}
        ],
        "adaptation": {
            "foie": "Utilisable même en cas d'hépatopathie alcoolique (pas de métabolisme hépatique).",
            "rein": "Contre-indiqué si créatininémie > 120 µmol/l (ou ClCr < 30 ml/min) ; réduire à 333 mg 3×/j si ClCr 30–50 ml/min."
        },
        "CI": ["Insuffisance rénale sévère", "Allaitement"],
        "EI": ["Diarrhée modérée transitoire et nausées", "Prurit et éruptions cutanées rares"],
        "interactions": ["Aucune interaction pharmacocinétique significative avec l'alcool ou les benzodiazépines"],
        "piege": "L'acamprosate ne prévient pas le syndrome de sevrage alcoolique aigu ; il s'instaure une fois le sevrage physique terminé.",
        "confusion": "Contrairement au disulfirame, l'acamprosate ne provoque pas d'effet antabuse en cas de reprise d'alcool."
    },

    # ---------- 5. ENDOCRINIEN ET MÉTABOLIQUE ----------
    {
        "id": "metformine",
        "dci": "metformine",
        "marque": "Glucophage®",
        "aips_queries": ["glucophage", "metformin", "metformine"],
        "systeme": "endocrinien_metabolique",
        "mecanisme": "La metformine inhibe la néoglucogenèse hépatique et augmente la sensibilité périphérique à l'insuline sans provoquer d'hypoglycémie.",
        "posologie": [
            {"situation": "Diabète sucré de type 2 (1re ligne SSED)", "dose": "Débuter à 500 mg 1×/j au repas, puis titrer jusqu'à 1000 mg 2×/j selon la tolérance digestive."}
        ],
        "adaptation": {
            "foie": "Contre-indiquée en cas d'insuffisance hépatique sévère (risque d'acidose lactique).",
            "rein": "Si DFG 30–44 ml/min, plafonner à 1000 mg/j ; contre-indiquée de façon absolue si DFG < 30 ml/min."
        },
        "CI": ["DFG < 30 ml/min ou insuffisance rénale aiguë", "Acidocétose diabétique, hypoxie tissulaire sévère ou alcoolisme aigu"],
        "EI": ["Troubles digestifs initiaux (diarrhée, nausées) atténués par la prise aux repas", "Carence en vitamine B12 au long cours et acidose lactique rare mais grave"],
        "interactions": ["Produits de contraste iodés : suspendre la metformine le jour de l'examen si DFG < 45 ml/min et contrôler la créatinine à 48 heures"],
        "piege": "Suspendre temporairement la metformine lors de toute déshydratation, fièvre sévère ou vomissements (règle des jours de maladie).",
        "confusion": "La metformine n'induit pas d'hypoglycémie en monothérapie et favorise une stabilité ou une légère perte pondérale."
    },
    {
        "id": "semaglutide",
        "dci": "sémaglutide",
        "marque": "Ozempic® / Rybelsus®",
        "aips_queries": ["ozempic", "rybelsus", "wegovy", "semaglutid", "sémaglutide"],
        "systeme": "endocrinien_metabolique",
        "mecanisme": "Le sémaglutide active les récepteurs du GLP-1, ce qui stimule l'insulinosécrétion glucose-dépendante, freine le glucagon et réduit l'appétit.",
        "posologie": [
            {"situation": "Diabète sucré de type 2 (voie SC)", "dose": "0,25 mg 1×/semaine pendant 4 semaines, puis 0,5 mg 1×/semaine (jusqu'à 1 mg 1×/semaine si besoin)."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation posologique n'est requise.",
            "rein": "Aucune adaptation jusqu'au DFG 15 ml/min ; non recommandé en dialyse."
        },
        "CI": ["Antécédent personnel ou familial de carcinome médullaire de la thyroïde ou NEM2", "Diabète de type 1 et acidocétose diabétique"],
        "EI": ["Nausées, vomissements et ralentissement de la vidange gastrique", "Lithiase biliaire et aggravation transitoire d'une rétinopathie diabétique lors d'une baisse glycémique trop rapide"],
        "interactions": ["Insuline et sulfonylurées : réduire leur dose pour éviter les hypoglycémies"],
        "piege": "Le ralentissement de la vidange gastrique impose une évaluation anesthésique avant une intervention chirurgicale programmée.",
        "confusion": "La dose initiale de 0,25 mg/semaine sert uniquement à l'adaptation digestive et ne constitue pas une dose d'entretien."
    },
    {
        "id": "insuline_glargine",
        "dci": "insuline glargine",
        "marque": "Lantus® / Toujeo®",
        "aips_queries": ["lantus", "toujeo", "abasaglar", "glargine"],
        "systeme": "endocrinien_metabolique",
        "mecanisme": "L'insuline glargine forme des microprécipités sous-cutanés qui libèrent l'insuline de façon continue sur 24 heures sans pic marqué.",
        "posologie": [
            {"situation": "Diabète de type 2 (initiation basale)", "dose": "Débuter à 10 UI (ou 0,1 à 0,2 UI/kg) SC 1×/j à heure fixe, puis titrer selon la glycémie à jeun."},
            {"situation": "Diabète de type 1 (schéma basal-bolus)", "dose": "Environ 40 à 50 % de la dose totale quotidienne d'insuline en 1 injection SC quotidienne."}
        ],
        "adaptation": {
            "foie": "L'insuffisance hépatique réduit la néoglucogenèse et augmente le risque d'hypoglycémie.",
            "rein": "La clairance rénale de l'insuline baisse en IRC avancée, nécessitant une diminution des doses."
        },
        "CI": ["Hypoglycémie en cours", "Hypersensibilité à l'insuline glargine"],
        "EI": ["Hypoglycémie (sueurs, tremblements, confusion)", "Prise de poids et lipodystrophies aux sites d'injection répétés"],
        "interactions": ["Bêtabloquants : ils masquent la tachycardie et les tremblements d'alerte de l'hypoglycémie"],
        "piege": "L'insuline glargine ne s'injecte jamais par voie intraveineuse et ne se mélange pas dans la même seringue avec une autre insuline.",
        "confusion": "Dans le diabète de type 1, l'insuline basale ne doit jamais être interrompue, même à jeun, sous peine d'acidocétose."
    },
    {
        "id": "levothyroxine",
        "dci": "lévothyroxine sodique",
        "marque": "Euthyrox® / Tirosint®",
        "aips_queries": ["euthyrox", "tirosint", "eltroxin", "levothyroxin", "lévothyroxine"],
        "systeme": "endocrinien_metabolique",
        "mecanisme": "La lévothyroxine fournit de la T4 synthétique convertie en T3 active dans les tissus périphériques pour restaurer l'euthyroïdie.",
        "posologie": [
            {"situation": "Hypothyroïdie franche (adulte jeune sain)", "dose": "1,6 µg/kg/j le matin à jeun 30 minutes avant le petit-déjeuner."},
            {"situation": "Sujet âgé ou coronarien", "dose": "Débuter bas à 12,5 à 25 µg/j et augmenter par paliers toutes les 4 à 6 semaines."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation fixe ; ajuster selon la TSH.",
            "rein": "Aucune adaptation rénale ; ajuster selon la TSH."
        },
        "CI": ["Insuffisance surrénalienne non substituée (substituer l'hydrocortisone d'abord)", "Infarctus du myocarde aigu ou thyrotoxicose non traitée"],
        "EI": ["Symptômes d'hyperthyroïdie en cas de surdosage (tachycardie, FA, perte osseuse)"],
        "interactions": ["Fer, calcium, IPP et sucralfate : ils bloquent l'absorption intestinale et imposent un décalage de 2 à 4 heures"],
        "piege": "La TSH ne se réévalue pas avant 6 semaines après un changement de dose en raison de la demi-vie longue de 7 jours.",
        "confusion": "En cas de grossesse, les besoins en lévothyroxine augmentent de 25 à 30 % dès le premier trimestre."
    },
    {
        "id": "carbimazole",
        "dci": "carbimazole",
        "marque": "Néo-Mercazole®",
        "aips_queries": ["neo-mercazole", "néo-mercazole", "carbimazol", "carbimazole"],
        "systeme": "endocrinien_metabolique",
        "mecanisme": "Le carbimazole est converti en thiamazole qui inhibe la thyroperoxydase et bloque la synthèse des hormones thyroïdiennes T4 et T3.",
        "posologie": [
            {"situation": "Hyperthyroïdie (maladie de Basedow)", "dose": "15 à 40 mg/j en attaque selon la sévérité, puis 5 à 15 mg/j en entretien sur 12 à 18 mois."}
        ],
        "adaptation": {
            "foie": "Surveillance hépatique stricte ; arrêter immédiatement en cas d'ictère ou d'hépatite.",
            "rein": "Aucune adaptation rénale majeure."
        },
        "CI": ["Antécédent d'agranulocytose ou de pancréatite aiguë sous thiamazole/carbimazole", "Insuffisance hépatique sévère"],
        "EI": ["Agranulocytose rare mais grave (fièvre, angine, ulcérations buccales)", "Éruption cutanée, cholestase hépatique et tératogénicité au 1er trimestre"],
        "interactions": ["Antivitamines K : la normalisation thyroïdienne modifie le catabolisme des facteurs de coagulation et l'INR"],
        "piege": "Tout patient sous carbimazole doit consulter en urgence pour une formule sanguine complète en cas de fièvre ou de mal de gorge.",
        "confusion": "Au premier trimestre de grossesse, le propylthiouracile se préfère au carbimazole pour réduire le risque malformatif."
    },
    {
        "id": "alendronate",
        "dci": "acide alendronique",
        "marque": "Fosamax® / Alendronate Sandoz®",
        "aips_queries": ["fosamax", "alendron", "alendronique"],
        "systeme": "endocrinien_metabolique",
        "mecanisme": "L'alendronate se fixe à l'hydroxyapatite osseuse et inhibe la résorption ostéoclastique, ce qui réduit le risque de fracture vertébrale et de hanche.",
        "posologie": [
            {"situation": "Ostéoporose post-ménopausique ou cortisonique (ASCO/SVGO)", "dose": "70 mg 1×/semaine à jeun avec un grand verre d'eau du robinet, en restant debout ou assis 30 minutes."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation hépatique n'est nécessaire.",
            "rein": "Contre-indiqué si le DFG est inférieur à 35 ml/min."
        },
        "CI": ["Anomalie œsophagienne retardant la vidange ou incapacité à rester redressé 30 minutes", "Hypocalcémie non corrigée et DFG < 35 ml/min"],
        "EI": ["Œsophagite érosive si les règles de prise ne sont pas respectées", "Ostéonécrose de la mâchoire et fracture fémorale atypique rares au long cours"],
        "interactions": ["Calcium, magnésium et aliments : ils empêchent l'absorption intestinale de l'alendronate"],
        "piege": "Corriger impérativement une carence en vitamine D et en calcium avant d'initier un bisphosphonate.",
        "confusion": "La prise hebdomadaire de 70 mg ne doit jamais être prise au coucher ni avec de l'eau minérale riche en calcium."
    },
    {
        "id": "hydrocortisone",
        "dci": "hydrocortisone",
        "marque": "Hydrocortone® / Solu-Cortef®",
        "aips_queries": ["hydrocortone", "solu-cortef", "hydrocortison", "hydrocortisone"],
        "systeme": "endocrinien_metabolique",
        "mecanisme": "L'hydrocortisone remplace le cortisol endogène avec une activité glucocorticoïde et minéralocorticoïde physiologique.",
        "posologie": [
            {"situation": "Insuffisance surrénalienne chronique (substitution)", "dose": "15 à 25 mg/j répartis en 2 à 3 prises (dose majeure au réveil, ex. 10-5-5 mg)."},
            {"situation": "Crise surrénalienne aiguë (urgence IV)", "dose": "100 mg IV en bolus immédiat, puis 200 mg/24 h en perfusion continue avec NaCl 0,9 %."}
        ],
        "adaptation": {
            "foie": "Réduire avec prudence en cas de cirrhose sévère si signes d'hypercorticisme.",
            "rein": "Aucune adaptation rénale n'est nécessaire."
        },
        "CI": ["Aucune contre-indication absolue en situation de substitution vitale ou de crise surrénalienne aiguë"],
        "EI": ["Prise de poids, HTA, hyperglycémie et ostéoporose en cas de surdosage chronique"],
        "interactions": ["Inducteurs du CYP3A4 (rifampicine, carbamazépine) : ils accélèrent le catabolisme du cortisol et imposent d'augmenter la dose"],
        "piege": "En cas de fièvre, infection ou stress chirurgical, le patient doit doubler voire tripler sa dose et porter sa carte d'urgence suisse.",
        "confusion": "En crise surrénalienne, la fludrocortisone n'est pas nécessaire tant que l'hydrocortisone dépasse 50 mg/j."
    },

    # ---------- 6. RÉNAL ET URO-GÉNITAL ----------
    {
        "id": "nitrofurantoine",
        "dci": "nitrofurantoïne",
        "marque": "Uvamin® retard / Furadantine®",
        "aips_queries": ["uvamin", "furadantin", "nitrofurantoin", "nitrofurantoïne"],
        "systeme": "renal_uro_genital",
        "mecanisme": "La nitrofurantoïne est réduite par les bactéries urinaires en intermédiaires réactifs qui endommagent l'ADN et les protéines bactériennes.",
        "posologie": [
            {"situation": "Cystite aiguë simple de la femme (SSI Suisse)", "dose": "100 mg (forme retard) 2×/j pendant 5 jours au cours des repas."}
        ],
        "adaptation": {
            "foie": "Arrêter immédiatement en cas d'élévation des transaminases.",
            "rein": "Contre-indiquée si le DFG est inférieur à 45 ml/min (concentration urinaire insuffisante et neurotoxicité)."
        },
        "CI": ["DFG < 45 ml/min", "Déficit en G6PD et fin de grossesse (semaines 38 à 42 : risque d'hémolyse néonatale)"],
        "EI": ["Nausées et coloration brun-jaune bénigne des urines", "Pneumopathie interstitielle, hépatite et neuropathie périphérique en usage prolongé"],
        "interactions": ["Antiacides contenant du trisilicate de magnésium : ils réduisent l'absorption digestive"],
        "piege": "La nitrofurantoïne ne diffuse pas dans le parenchyme rénal ni prostatique : elle ne traite jamais une pyélonéphrite ni une prostatite.",
        "confusion": "Elle se réserve aux infections urinaires basses non compliquées grâce à sa faible pression de sélection de résistance."
    },
    {
        "id": "fosfomycine",
        "dci": "fosfomycine trométamol",
        "marque": "Monuril®",
        "aips_queries": ["monuril", "fosfomycin", "fosfomycine"],
        "systeme": "renal_uro_genital",
        "mecanisme": "La fosfomycine inhibe l'enzyme MurA dès la première étape de la synthèse du peptidoglycane de la paroi bactérienne.",
        "posologie": [
            {"situation": "Cystite aiguë simple de la femme (SSI Suisse)", "dose": "3 g par voie orale en prise unique le soir au coucher, vessie vide et à distance du repas."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation hépatique n'est nécessaire.",
            "rein": "Contre-indiquée par voie orale si la ClCr est inférieure à 10 ml/min."
        },
        "CI": ["Hypersensibilité à la fosfomycine", "Insuffisance rénale terminale (ClCr < 10 ml/min)"],
        "EI": ["Diarrhée transitoire, nausées et vulvovaginite mycosique"],
        "interactions": ["Métoclopramide : il accélère le transit et diminue la concentration urinaire de fosfomycine"],
        "piege": "La prise unique ne convient pas à une pyélonéphrite ni à une infection urinaire masculine.",
        "confusion": "La forme orale (trométamol) diffère de la fosfomycine intraveineuse réservée aux infections hospitalières à BMR."
    },
    {
        "id": "ceftriaxone",
        "dci": "ceftriaxone",
        "marque": "Rocephine®",
        "aips_queries": ["rocephine", "rocéphine", "ceftriaxon", "ceftriaxone"],
        "systeme": "renal_uro_genital",
        "mecanisme": "La ceftriaxone est une céphalosporine de 3e génération qui bloque les protéines liant la pénicilline (PLP) et lyse la paroi bactérienne.",
        "posologie": [
            {"situation": "Pyélonéphrite aiguë hospitalisée ou sepsis urinaire", "dose": "2 g IV 1×/j, puis relais oral adapté à l'antibiogramme."},
            {"situation": "Méningite bactérienne communautaire", "dose": "2 g IV toutes les 12 heures (4 g/j)."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation isolée ; si insuffisance hépatique et rénale sévères combinées, ne pas dépasser 2 g/j.",
            "rein": "Aucune adaptation si ClCr > 10 ml/min grâce à la double élimination biliaire et rénale."
        },
        "CI": ["Allergie immédiate grave aux céphalosporines", "Nouveau-nés hyperbilirubinémiques ou recevant des solutions contenant du calcium IV"],
        "EI": ["Diarrhée, colite à C. difficile et pseudolithiase biliaire réversible", "Éruption cutanée et neutropénie rare"],
        "interactions": ["Solutions intraveineuses contenant du calcium (Ringer lactate) : risque de précipitation dans la tubulure"],
        "piege": "Ne jamais administrer de ceftriaxone dans la même ligne IV qu'une solution calcique, particulièrement en néonatologie.",
        "confusion": "La ceftriaxone ne couvre ni Pseudomonas aeruginosa ni les entérocoques."
    },
    {
        "id": "tamsulosine",
        "dci": "tamsulosine",
        "marque": "Pradif® T / Ocas®",
        "aips_queries": ["pradif", "omnic", "tamsulosin", "tamsulosine"],
        "systeme": "renal_uro_genital",
        "mecanisme": "La tamsulosine bloque sélectivement les récepteurs alpha-1A-adrénergiques prostatiques et du col vésical, ce qui relâche le muscle lisse urétral.",
        "posologie": [
            {"situation": "Hyperplasie bénigne de la prostate symptomatique", "dose": "0,4 mg 1×/j après le premier repas de la journée."}
        ],
        "adaptation": {
            "foie": "Contre-indiquée en cas d'insuffisance hépatique sévère.",
            "rein": "Aucune adaptation n'est nécessaire si ClCr > 10 ml/min."
        },
        "CI": ["Antécédent d'hypotension orthostatique marquée", "Insuffisance hépatique sévère"],
        "EI": ["Éjaculation rétrograde ou anéjaculation fréquente", "Vertiges orthostatiques et syndrome de l'iris flasque peropératoire (IFIS) lors d'une chirurgie de la cataracte"],
        "interactions": ["Inhibiteurs puissants du CYP3A4 et CYP2D6 : ils augmentent l'exposition à la tamsulosine"],
        "piege": "Prévenir impérativement l'ophtalmologue avant toute chirurgie de la cataracte en raison du risque de syndrome de l'iris flasque.",
        "confusion": "La tamsulosine améliore rapidement le débit urinaire mais ne réduit pas le volume prostatique, contrairement au finastéride."
    },
    {
        "id": "finasteride",
        "dci": "finastéride",
        "marque": "Proscar®",
        "aips_queries": ["proscar", "finasterid", "finastéride"],
        "systeme": "renal_uro_genital",
        "mecanisme": "Le finastéride inhibe la 5-alpha-réductase de type 2, bloquant la conversion de la testostérone en dihydrotestostérone et réduisant le volume prostatique.",
        "posologie": [
            {"situation": "HBP avec volume prostatique > 40 ml", "dose": "5 mg 1×/j au long cours (effet clinique maximal après 6 mois)."}
        ],
        "adaptation": {
            "foie": "Prudence en cas d'insuffisance hépatique car le métabolisme est hépatique.",
            "rein": "Aucune adaptation rénale n'est requise."
        },
        "CI": ["Femmes enceintes ou en âge de procréer (ne pas manipuler de comprimés écrasés : tératogène pour le fœtus mâle)"],
        "EI": ["Baisse de la libido, dysfonction érectile et gynécomastie", "Symptômes dépressifs à surveiller"],
        "interactions": ["Aucune interaction médicamenteuse majeure"],
        "piege": "Le finastéride divise par deux la valeur du PSA après 6 mois : il faut doubler le PSA mesuré pour interpréter le dépistage prostatique.",
        "confusion": "La dose de 5 mg traite l'HBP tandis que la dose de 1 mg concerne l'alopécie androgénétique."
    },
    {
        "id": "sildenafil",
        "dci": "sildénafil",
        "marque": "Viagra®",
        "aips_queries": ["viagra", "revatio", "sildenafil", "sildénafil"],
        "systeme": "renal_uro_genital",
        "mecanisme": "Le sildénafil inhibe la phosphodiestérase de type 5 (PDE5), prolongeant l'effet vasodilatateur du GMP cyclique dans les corps caverneux.",
        "posologie": [
            {"situation": "Dysfonction érectile (adulte)", "dose": "50 mg (25 à 100 mg) 1 heure avant l'activité sexuelle, maximum 1 prise par 24 heures."}
        ],
        "adaptation": {
            "foie": "Débuter à 25 mg en cas d'insuffisance hépatique ; contre-indiqué si sévère.",
            "rein": "Débuter à 25 mg si la ClCr est inférieure à 30 ml/min."
        },
        "CI": ["Association formellement contre-indiquée avec les dérivés nitrés ou la molsidomine (hypotension fatale)", "Infarctus du myocarde ou AVC récent et hypotension < 90/50 mmHg"],
        "EI": ["Céphalées, bouffées vasomotrices et congestion nasale", "Troubles visuels chromatiques bleutés et priapisme rare"],
        "interactions": ["Dérivés nitrés et riociguat : collapsus tensionnel grave", "Inhibiteurs puissants du CYP3A4 (ritonavir) : élévation massive des concentrations"],
        "piege": "Interroger systématiquement le patient sur la prise de sildénafil avant d'administrer de la nitroglycérine aux urgences pour une douleur thoracique.",
        "confusion": "Le sildénafil exige une stimulation sexuelle pour agir ; il ne déclenche pas d'érection spontanée."
    },

    # ---------- 7. HÉMATOLOGIQUE ET ONCOLOGIQUE ----------
    {
        "id": "fer_carboxymaltose",
        "dci": "carboxymaltose ferrique",
        "marque": "Ferinject®",
        "aips_queries": ["ferinject", "carboxymaltose", "ferrique"],
        "systeme": "hematologique_oncologique",
        "mecanisme": "Le carboxymaltose ferrique délivre du fer directement aux macrophages du système réticulo-endothélial pour restaurer l'érythropoïèse et les réserves de ferritine.",
        "posologie": [
            {"situation": "Carence martiale avec intolérance orale ou malabsorption", "dose": "500 à 1000 mg IV en perfusion sur 15 minutes (max 20 mg/kg et max 1000 mg par semaine)."}
        ],
        "adaptation": {
            "foie": "Évaluer le rapport bénéfice-risque en cas d'hépatopathie avec surcharge martiale.",
            "rein": "Aucune adaptation rénale ; largement utilisé dans l'IRC."
        },
        "CI": ["Surcharge en fer (hémochromatose) ou anémie non ferriprive", "Premier trimestre de grossesse"],
        "EI": ["Hypophosphatémie parfois sévère et prolongée (asthénie, ostéomalacie)", "Réaction d'hypersensibilité rare et tatouage cutané brun en cas d'extravasation"],
        "interactions": ["Fer oral : suspendre le fer oral pendant au moins 5 jours après l'injection IV"],
        "piege": "Vérifier la phosphatémie en cas de perfusions répétées ou d'asthénie persistante après Ferinject®.",
        "confusion": "Le fer oral reste la première ligne d'une carence martiale simple ; la voie IV se réserve aux échecs, malabsorptions, MICI actives ou ICFEr."
    },
    {
        "id": "vitamine_b12",
        "dci": "cyanocobalamine / hydroxocobalamine",
        "marque": "Vitarubin®",
        "aips_queries": ["vitarubin", "cyanocobalamin", "hydroxocobalamin", "vitamine b12"],
        "systeme": "hematologique_oncologique",
        "mecanisme": "La vitamine B12 sert de cofacteur essentiel à la synthèse de l'ADN hématopoïétique et au maintien de la gaine de myéline neurologique.",
        "posologie": [
            {"situation": "Carence en vitamine B12 avec atteinte neurologique ou Biermer", "dose": "1000 µg IM 1×/j pendant 5 à 7 jours, puis 1×/semaine pendant 4 semaines, puis 1000 µg IM tous les 1 à 3 mois."},
            {"situation": "Carence alimentaire sans malabsorption sévère", "dose": "1000 µg/j par voie orale."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation hépatique n'est requise.",
            "rein": "Aucune adaptation rénale n'est requise."
        },
        "CI": ["Hypersensibilité au cobalt ou à la cobalamine"],
        "EI": ["Hypokaliémie transitoire lors de la correction d'une anémie mégaloblastique sévère", "Réactions acnéiformes rares"],
        "interactions": ["Metformine et IPP au long cours : ils diminuent l'absorption digestive de la vitamine B12"],
        "piege": "Ne jamais administrer d'acide folique seul dans une anémie mégaloblastique sans exclure une carence en B12, car il masque l'anémie tout en aggravant la neuropathie.",
        "confusion": "L'hydroxocobalamine à très forte dose (Cyanokit®) sert d'antidote à l'intoxication au cyanure."
    },
    {
        "id": "ondansetron",
        "dci": "ondansétron",
        "marque": "Zofran®",
        "aips_queries": ["zofran", "ondansetron", "ondansétron"],
        "systeme": "hematologique_oncologique",
        "mecanisme": "L'ondansétron bloque sélectivement les récepteurs sérotoninergiques 5-HT3 centraux et intestinaux pour prévenir les nausées et vomissements.",
        "posologie": [
            {"situation": "Nausées chimio-induites ou postopératoires", "dose": "4 à 8 mg IV lent ou par voie orale avant la chimiothérapie, puis 8 mg 2×/j pendant 1 à 2 jours (max 16 mg en dose unique IV)."}
        ],
        "adaptation": {
            "foie": "Ne pas dépasser 8 mg/j en cas d'insuffisance hépatique modérée à sévère.",
            "rein": "Aucune adaptation rénale n'est nécessaire."
        },
        "CI": ["Syndrome du QT long congénital", "Association avec l'apomorphine (hypotension sévère)"],
        "EI": ["Allongement dose-dépendant de l'intervalle QT", "Constipation et céphalées"],
        "interactions": ["Autres médicaments allongeant le QT (amiodarone, halopéridol) : risque de torsades de pointes", "Tramadol : l'ondansétron peut réduire son effet antalgique"],
        "piege": "Ne jamais dépasser 16 mg en perfusion IV unique à cause du risque d'allongement du QT.",
        "confusion": "L'ondansétron agit sur les vomissements aigus chimio-induits ; les vomissements retardés nécessitent plutôt dexaméthasone et aprépitant."
    },
    {
        "id": "filgrastim",
        "dci": "filgrastim",
        "marque": "Neupogen® / Zarzio®",
        "aips_queries": ["neupogen", "zarzio", "nivestim", "filgrastim"],
        "systeme": "hematologique_oncologique",
        "mecanisme": "Le filgrastim est un facteur de croissance granulocytaire recombinant (G-CSF) qui stimule la prolifération et la libération médullaire des neutrophiles.",
        "posologie": [
            {"situation": "Prophylaxie de la neutropénie fébrile post-chimiothérapie", "dose": "5 µg/kg/j SC débuté 24 heures après la fin de la chimiothérapie jusqu'à récupération des neutrophiles."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation hépatique n'est requise.",
            "rein": "Aucune adaptation rénale n'est requise."
        },
        "CI": ["Hypersensibilité au filgrastim ou aux protéines d'E. coli"],
        "EI": ["Douleurs osseuses et musculaires fréquentes (soulagées par paracétamol)", "Splénomégalie et rupture splénique exceptionnelle"],
        "interactions": ["Chimiothérapie cytotoxique : ne jamais administrer dans les 24 heures précédant ou suivant directement la chimiothérapie"],
        "piege": "Une douleur de l'hypochondre gauche irradiant à l'épaule gauche sous G-CSF impose d'exclure une rupture splénique.",
        "confusion": "Le pegfilgrastim s'administre en injection unique par cycle, alors que le filgrastim s'injecte quotidiennement."
    },
    {
        "id": "piperacilline_tazobactam",
        "dci": "pipéracilline + tazobactam",
        "marque": "Tazobac®",
        "aips_queries": ["tazobac", "piperacillin", "pipéracilline"],
        "systeme": "hematologique_oncologique",
        "mecanisme": "La pipéracilline est une uréidopénicilline antipyocyanique associée au tazobactam, inhibiteur des bêta-lactamases à large spectre.",
        "posologie": [
            {"situation": "Neutropénie fébrile ou sepsis nosocomial (SSI Suisse)", "dose": "4,5 g IV toutes les 6 à 8 heures en perfusion sur 30 minutes (ou prolongée selon protocole)."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation hépatique n'est nécessaire.",
            "rein": "Si ClCr 20–40 ml/min, administrer 4,5 g toutes les 8 heures ; si ClCr < 20 ml/min, 4,5 g toutes les 12 heures."
        },
        "CI": ["Allergie immédiate grave aux pénicillines ou aux inhibiteurs de bêta-lactamases"],
        "EI": ["Diarrhée, hypokaliémie et éruption cutanée", "Néphrotoxicité accrue en association avec la vancomycine"],
        "interactions": ["Vancomycine : le cumul augmente nettement le risque d'insuffisance rénale aiguë (préférer le céfépime si vancomycine associée)", "Méthotrexate : diminution de l'excrétion rénale"],
        "piege": "En neutropénie fébrile, la première dose d'antibiotique antipyocyanique s'administre dans l'heure suivant l'arrivée après prélèvement des hémocultures.",
        "confusion": "Contrairement à la ceftriaxone, la pipéracilline-tazobactam couvre Pseudomonas aeruginosa et les anaérobies."
    },

    # ---------- 8. INFECTIEUX ET IMMUNITAIRE ----------
    {
        "id": "vancomycine",
        "dci": "vancomycine",
        "marque": "Vancocin®",
        "aips_queries": ["vancocin", "vancomycin", "vancomycine"],
        "systeme": "infectieux_immunitaire",
        "mecanisme": "La vancomycine est un glycopeptide qui bloque la polymérisation du peptidoglycane des bactéries à Gram positif, dont Staphylococcus aureus résistant à la méticilline (SARM).",
        "posologie": [
            {"situation": "Infection invasive à Gram positif résistant (SARM)", "dose": "Dose de charge 25 à 30 mg/kg IV, puis 15 à 20 mg/kg IV toutes les 8 à 12 heures avec suivi thérapeutique (taux résiduel 15–20 mg/l ou AUC/CMI)."},
            {"situation": "Colite à Clostridioides difficile (voie orale)", "dose": "125 mg par voie orale 4×/j pendant 10 jours."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation hépatique n'est requise.",
            "rein": "Adaptation stricte à la ClCr et aux dosages plasmatiques résiduels en raison de la néphrotoxicité."
        },
        "CI": ["Hypersensibilité grave à la vancomycine"],
        "EI": ["Néphrotoxicité et ototoxicité cochléaire", "Syndrome de l'homme rouge (érythème histaminique) si la perfusion est trop rapide (< 60 minutes)"],
        "interactions": ["Pipéracilline-tazobactam et aminoglycosides : majoration nette du risque d'insuffisance rénale aiguë"],
        "piege": "Par voie orale, la vancomycine n'est pas absorbée : elle ne traite que la colite à C. difficile et jamais une bactériémie.",
        "confusion": "Le syndrome de l'homme rouge n'est pas une allergie vraie ; il disparaît en ralentissant la perfusion sur 1 à 2 heures."
    },
    {
        "id": "flucloxacilline",
        "dci": "flucloxacilline",
        "marque": "Floxapen®",
        "aips_queries": ["floxapen", "flucloxacillin", "flucloxacilline"],
        "systeme": "infectieux_immunitaire",
        "mecanisme": "La flucloxacilline est une pénicilline M résistante aux pénicillinases qui cible électivement Staphylococcus aureus sensible à la méticilline (SASM).",
        "posologie": [
            {"situation": "Bactériémie ou endocardite à SASM (IV)", "dose": "2 g IV toutes les 4 à 6 heures selon les recommandations SSI."},
            {"situation": "Infection cutanée staphylococcique ambulatoire", "dose": "500 mg à 1 g par voie orale 3 à 4×/j à jeun."}
        ],
        "adaptation": {
            "foie": "Surveiller le bilan hépatique ; contre-indiquée si antécédent d'hépatite cholestatique sous flucloxacilline.",
            "rein": "Si ClCr < 10 ml/min, espacer les doses (max 1 g toutes les 8 heures)."
        },
        "CI": ["Allergie immédiate aux pénicillines", "Antécédent d'ictère ou d'atteinte hépatique induite par la flucloxacilline"],
        "EI": ["Hépatite cholestatique parfois retardée après l'arrêt", "Phlébite au site de perfusion et acidose métabolique à 5-oxoproline en association au paracétamol prolongé"],
        "interactions": ["Paracétamol à doses répétées prolongées : risque d'acidose métabolique à trou anionique élevé chez le sujet dénutri ou rénal"],
        "piege": "Pour une bactériémie à SASM, la flucloxacilline est supérieure à la vancomycine en termes de survie.",
        "confusion": "Elle est inefficace sur le SARM et sur les bacilles à Gram négatif."
    },
    {
        "id": "valaciclovir",
        "dci": "valaciclovir",
        "marque": "Valtrex®",
        "aips_queries": ["valtrex", "valaciclovir"],
        "systeme": "infectieux_immunitaire",
        "mecanisme": "Le valaciclovir est la prodrogue orale de l'aciclovir, qui inhibe sélectivement l'ADN polymérase des virus HSV et VZV après phosphorylation virale.",
        "posologie": [
            {"situation": "Zona aigu (dans les 72 heures)", "dose": "1000 mg 3×/j pendant 7 jours."},
            {"situation": "Herpès génital (primo-infection)", "dose": "500 mg 2×/j pendant 10 jours (5 jours en récurrence)."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation en cirrhose légère à modérée.",
            "rein": "Adapter impérativement à la ClCr (ex. zona : 1000 mg 2×/j si ClCr 30–49, 1000 mg 1×/j si ClCr 10–29) pour éviter la neurotoxicité."
        },
        "CI": ["Hypersensibilité au valaciclovir ou à l'aciclovir"],
        "EI": ["Céphalées, nausées et cristallurie rénale si hydratation insuffisante", "Encéphalopathie (confusion, hallucinations) en cas de surdosage chez l'insuffisant rénal"],
        "interactions": ["Médicaments néphrotoxiques (AINS, aminoglycosides) : surveillance de la créatinine"],
        "piege": "Assurer une hydratation abondante et adapter strictement la dose au DFG chez le sujet âgé pour éviter une encéphalopathie iatrogène.",
        "confusion": "En cas d'encéphalite herpétique ou de zona ophtalmique sévère immunodéprimé, l'aciclovir IV reste obligatoire."
    },
    {
        "id": "adrenaline_anaphylaxie",
        "dci": "adrénaline (épinéphrine)",
        "marque": "EpiPen® / Jext®",
        "aips_queries": ["epipen", "jext", "adrenalin", "adrénaline"],
        "systeme": "infectieux_immunitaire",
        "mecanisme": "L'adrénaline stimule les récepteurs alpha-1 (vasoconstriction, diminution de l'œdème), bêta-1 (inotropisme) et bêta-2 (bronchodilatation et stabilisation mastocytaire).",
        "posologie": [
            {"situation": "Anaphylaxie aiguë (adulte et enfant > 30 kg)", "dose": "0,3 à 0,5 mg en injection intramusculaire dans la face antéro-latérale de la cuisse, renouvelable après 5 à 15 minutes."},
            {"situation": "Enfant de 15 à 30 kg", "dose": "0,15 mg IM (stylo auto-injecteur 0,15 mg)."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation en urgence vitale.",
            "rein": "Aucune adaptation en urgence vitale."
        },
        "CI": ["Aucune contre-indication absolue face à une anaphylaxie vitale"],
        "EI": ["Palpitations, pâleur, tremblements et poussée hypertensive transitoire", "Arythmie ventriculaire ou ischémie myocardique en cas d'injection IV accidentelle non diluée"],
        "interactions": ["Bêtabloquants : ils émoussent la réponse à l'adrénaline et peuvent nécessiter du glucagon en secours"],
        "piege": "L'adrénaline intramusculaire est le seul traitement de première ligne de l'anaphylaxie ; les antihistaminiques et corticoïdes ne la retardent jamais.",
        "confusion": "La voie intramusculaire dans la cuisse est rapide et sûre ; la voie IV non diluée est dangereuse hors arrêt cardiaque."
    },
    {
        "id": "tenofovir_emtricitabine",
        "dci": "ténofovir disoproxil + emtricitabine",
        "marque": "Truvada®",
        "aips_queries": ["truvada", "tenofovir", "ténofovir", "emtricitabin"],
        "systeme": "infectieux_immunitaire",
        "mecanisme": "Cette association de deux inhibiteurs nucléosidiques/nucléotidiques de la transcriptase inverse (INTI) bloque la réplication du VIH et du VHB.",
        "posologie": [
            {"situation": "Traitement antirétroviral combiné du VIH ou PrEP (OFSP/CFSS)", "dose": "1 comprimé (245/200 mg) 1×/j au cours d'un repas."}
        ],
        "adaptation": {
            "foie": "Ne jamais arrêter brutalement chez un porteur du VHB (risque de réactivation hépatique aiguë sévère).",
            "rein": "Surveiller la créatinine et la protéinurie ; déconseillé en PrEP si ClCr < 60 ml/min."
        },
        "CI": ["En PrEP : statut VIH positif ou inconnu (risque de sélection de résistance)"],
        "EI": ["Tubulopathie rénale proximale (syndrome de Fanconi) et baisse de la densité minérale osseuse", "Nausées et céphalées initiales"],
        "interactions": ["AINS à forte dose et autres néphrotoxiques : ils majorent le risque de toxicité tubulaire rénale"],
        "piege": "Un test VIH négatif récent est impératif avant d'initier une prophylaxie pré-exposition (PrEP).",
        "confusion": "Pour traiter une infection VIH avérée, cette bithérapie s'associe toujours à un troisième agent antirétroviral (ex. inhibiteur d'intégrase)."
    },

    # ---------- 9. LOCOMOTEUR ET RHUMATOLOGIQUE ----------
    {
        "id": "methotrexate",
        "dci": "méthotrexate",
        "marque": "Metoject® / Methotrexat®",
        "aips_queries": ["metoject", "methotrexat", "méthotrexate"],
        "systeme": "locomoteur_rhumatologique",
        "mecanisme": "À faible dose hebdomadaire, le méthotrexate augmente la libération d'adénosine anti-inflammatoire et freine la prolifération lymphocytaire synoviale.",
        "posologie": [
            {"situation": "Polyarthrite rhumatoïde (1re ligne SSR Suisse)", "dose": "10 à 25 mg 1 SEULE FOIS PAR SEMAINE (voie orale ou SC), toujours associé à l'acide folique 5 mg 24 heures après."}
        ],
        "adaptation": {
            "foie": "Contre-indiqué en cas d'insuffisance hépatique sévère ou d'alcoolisme chronique ; surveiller les transaminases.",
            "rein": "Réduire la dose si ClCr 30–59 ml/min ; contre-indiqué si ClCr < 30 ml/min."
        },
        "CI": ["Grossesse et allaitement (tératogène majeur : contraception obligatoire)", "Insuffisance rénale sévère, cytopénie ou infection active grave"],
        "EI": ["Nausées, stomatite et élévation des transaminases", "Pancytopénie sévère (notamment en cas d'erreur de prise quotidienne) et pneumopathie interstitielle"],
        "interactions": ["Co-trimoxazole (Bactrim®) : contre-indication formelle par synergie antifolique causant une aplasie médullaire", "AINS à forte dose : ils réduisent l'excrétion rénale du méthotrexate"],
        "piege": "La prise est strictement HEBDOMADAIRE (un jour fixe par semaine) : une prise quotidienne par erreur peut être mortelle.",
        "confusion": "L'acide folique se donne le lendemain du méthotrexate pour réduire la toxicité muqueuse et hépatique sans annuler l'efficacité."
    },
    {
        "id": "allopurinol",
        "dci": "allopurinol",
        "marque": "Zyloric®",
        "aips_queries": ["zyloric", "allopurinol"],
        "systeme": "locomoteur_rhumatologique",
        "mecanisme": "L'allopurinol inhibe la xanthine oxydase, réduisant la synthèse d'acide urique et dissolvant progressivement les dépôts de cristaux d'urate.",
        "posologie": [
            {"situation": "Traitement hypo-uricémiant de fond de la goutte (SSR)", "dose": "Débuter à 100 mg/j (50 mg/j si IRC), puis titrer par paliers toutes les 2 à 4 semaines jusqu'à une uricémie < 360 µmol/l (300 µmol/l si tophus)."}
        ],
        "adaptation": {
            "foie": "Surveiller les tests hépatiques en début de traitement.",
            "rein": "Débuter bas (50 mg/j) et titrer prudemment selon le DFG pour limiter le risque d'hypersensibilité sévère."
        },
        "CI": ["Hypersensibilité grave à l'allopurinol (DRESS, Stevens-Johnson)"],
        "EI": ["Éruption cutanée imposant l'arrêt immédiat (risque de syndrome DRESS)", "Déclenchement paradoxal de crises de goutte à l'initiation sans prophylaxie par colchicine"],
        "interactions": ["Azathioprine et 6-mercaptopurine : contre-indication quasi absolue (aplasie médullaire par blocage de leur catabolisme)"],
        "piege": "Tout rash cutané sous allopurinol impose un arrêt immédiat et définitif en raison du risque de toxidermie grave.",
        "confusion": "L'allopurinol est un traitement de fond ; il ne calme pas la crise de goutte aiguë, qui se traite par AINS, colchicine ou prednisone."
    },
    {
        "id": "ibuprofene",
        "dci": "ibuprofène",
        "marque": "Brufen® / Algifor®",
        "aips_queries": ["brufen", "algifor", "ibuprofen", "ibuprofène"],
        "systeme": "locomoteur_rhumatologique",
        "mecanisme": "L'ibuprofène inhibe de manière réversible les cyclo-oxygénases COX-1 et COX-2, réduisant la synthèse des prostaglandines algogènes et pro-inflammatoires.",
        "posologie": [
            {"situation": "Douleur aiguë, arthrose poussée ou lombalgie", "dose": "400 mg 3×/j (max 1200 mg/j en automédication, 2400 mg/j sur ordonnance) pendant la durée la plus courte possible."}
        ],
        "adaptation": {
            "foie": "Contre-indiqué dans l'insuffisance hépatique sévère (cirrhose décompensée).",
            "rein": "Contre-indiqué si le DFG descend sous 30 ml/min ; prudence dès DFG < 60 ml/min."
        },
        "CI": ["Ulcère gastroduodénal évolutif ou antécédent d'hémorragie digestive sous AINS", "Troisième trimestre de grossesse (fermeture prématurée du canal artériel) et insuffisance cardiaque ou rénale sévère"],
        "EI": ["Ulcère gastrique et saignement digestif", "Insuffisance rénale aiguë fonctionnelle, rétention hydrosodée et décompensation cardiaque"],
        "interactions": ["IEC/sartans + diurétiques : la triple association ('triple whammy') provoque une insuffisance rénale aiguë", "Anticoagulants et lithium : risque hémorragique ou d'intoxication au lithium"],
        "piege": "Associer un IPP chez les patients à risque digestif (âge > 65 ans, antécédent d'ulcère, corticoïdes ou antiagrégants).",
        "confusion": "L'ibuprofène pris en même temps que l'aspirine cardioprotectrice peut diminuer l'effet antiagrégant de l'aspirine."
    },
    {
        "id": "paracetamol",
        "dci": "paracétamol",
        "marque": "Dafalgan® / Panadol®",
        "aips_queries": ["dafalgan", "panadol", "paracetamol", "paracétamol"],
        "systeme": "locomoteur_rhumatologique",
        "mecanisme": "Le paracétamol exerce une action antalgique et antipyrétique centrale en modulant les voies sérotoninergiques descendantes et la synthèse centrale des prostaglandines.",
        "posologie": [
            {"situation": "Douleur légère à modérée ou fièvre (adulte > 50 kg)", "dose": "500 mg à 1 g toutes les 6 à 8 heures, sans dépasser 4 g/24 h (3 g/24 h chez le sujet âgé ou fragile)."}
        ],
        "adaptation": {
            "foie": "Réduire à 2 g/j maximum en cas d'hépatopathie chronique compensée ou dénutrition ; contre-indiqué en insuffisance hépatique sévère.",
            "rein": "Espacer les prises toutes les 8 heures si le DFG est inférieur à 10 ml/min."
        },
        "CI": ["Insuffisance hépatique sévère ou hépatite aiguë active", "Hypersensibilité au paracétamol"],
        "EI": ["Très bien toléré aux doses thérapeutiques", "Nécrose hépatocellulaire grave en cas de surdosage (> 150 mg/kg en prise unique)"],
        "interactions": ["Antivitamines K : un usage prolongé à forte dose peut augmenter l'INR", "Alcoolisme chronique et jeûne : ils abaissent le seuil d'hépatotoxicité"],
        "piege": "Vérifier l'absence de paracétamol caché dans les associations antalgiques ou antigrippales pour éviter un surdosage involontaire.",
        "confusion": "Contrairement aux AINS, le paracétamol n'a pas d'effet anti-inflammatoire périphérique ni de toxicité gastrique ou rénale directe."
    },
    {
        "id": "pregabaline",
        "dci": "prégabaline",
        "marque": "Lyrica®",
        "aips_queries": ["lyrica", "pregabalin", "prégabaline"],
        "systeme": "locomoteur_rhumatologique",
        "mecanisme": "La prégabaline se fixe sur la sous-unité alpha-2-delta des canaux calciques présynaptiques, réduisant la libération de neurotransmetteurs excitateurs.",
        "posologie": [
            {"situation": "Douleur neuropathique périphérique ou centrale", "dose": "Débuter à 75 mg 2×/j (ou 25–50 mg le soir chez le sujet âgé), titrer jusqu'à 150 à 300 mg 2×/j."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation hépatique (élimination rénale inchangée).",
            "rein": "Adapter strictement à la ClCr : max 300 mg/j si ClCr 30–59, max 150 mg/j si ClCr 15–29, max 75 mg/j si ClCr < 15 ml/min."
        },
        "CI": ["Hypersensibilité à la prégabaline"],
        "EI": ["Vertiges, somnolence, prise de poids et œdèmes périphériques", "Risque de mésusage, dépendance et dépression respiratoire avec les opioïdes"],
        "interactions": ["Opioïdes et benzodiazépines : potentialisation de la sédation et de la dépression respiratoire"],
        "piege": "Ne jamais arrêter brutalement la prégabaline : décroître progressivement sur au moins une semaine.",
        "confusion": "La prégabaline soulage la douleur neuropathique (sciatique neuropathique, neuropathie diabétique) mais reste inefficace sur une lombalgie mécanique pure."
    },

    # ---------- 10. DERMATOLOGIQUE ----------
    {
        "id": "mometasone_topique",
        "dci": "mométasone furoate (topique)",
        "marque": "Elocom®",
        "aips_queries": ["elocom", "mometason", "mométasone"],
        "systeme": "dermatologique",
        "mecanisme": "La mométasone est un dermocorticoïde puissant (classe III suisse) qui supprime l'inflammation cutanée et le prurit dans l'eczéma et le psoriasis.",
        "posologie": [
            {"situation": "Poussée d'eczéma ou de dermatite atopique (corps)", "dose": "1 application fine 1×/j pendant 1 à 2 semaines, suivie d'une décroissance progressive."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation en usage cutané limité.",
            "rein": "Aucune adaptation en usage cutané limité."
        },
        "CI": ["Infections cutanées virales (herpès, varicelle), bactériennes ou mycosiques non traitées", "Rosacée, acné et dermatite périorale"],
        "EI": ["Atrophie cutanée, télangiectasies et vergetures en usage prolongé ou sur le visage", "Effet rebond en cas d'arrêt brutal sur une grande surface"],
        "interactions": ["Aucune interaction systémique significative en usage local approprié"],
        "piege": "Éviter les dermocorticoïdes puissants de classe III sur le visage, les paupières et les plis cutanés.",
        "confusion": "La crème s'utilise sur les lésions suintantes ou les plis, tandis que la pommade convient mieux aux plaques sèches et lichénifiées."
    },
    {
        "id": "calcipotriol_betamethasone",
        "dci": "calcipotriol + bétaméthasone",
        "marque": "Daivobet® / Enstilar®",
        "aips_queries": ["daivobet", "enstilar", "calcipotriol"],
        "systeme": "dermatologique",
        "mecanisme": "Le calcipotriol (analogue de la vitamine D3) normalise la prolifération kératinocytaire et la bétaméthasone réduit l'inflammation psoriasique.",
        "posologie": [
            {"situation": "Psoriasis en plaques léger à modéré (SSDV Suisse)", "dose": "1 application 1×/j pendant 4 semaines (max 15 g/j et max 30 % de la surface corporelle)."}
        ],
        "adaptation": {
            "foie": "Prudence si insuffisance hépatique sévère en cas d'application étendue.",
            "rein": "Prudence en cas d'insuffisance rénale sévère (risque d'hypercalcémie)."
        },
        "CI": ["Troubles connus du métabolisme calcique (hypercalcémie)", "Psoriasis érythrodermique ou pustuleux généralisé et application sur le visage"],
        "EI": ["Irritation locale transitoire et atrophie cutanée si abus prolongé", "Hypercalcémie rare si dépassement de la dose maximale hebdomadaire (100 g)"],
        "interactions": ["Autres dermocorticoïdes puissants appliqués simultanément : cumul des effets cutanés"],
        "piege": "Se laver soigneusement les mains après l'application pour éviter tout transfert accidentel sur le visage ou les yeux.",
        "confusion": "Le calcipotriol seul est irritant mais protège contre l'atrophie induite par le corticoïde lorsqu'il est combiné."
    },
    {
        "id": "isotretinoine",
        "dci": "isotrétinoïne",
        "marque": "Roaccutan® / Curakne®",
        "aips_queries": ["roaccutan", "curakne", "isotretinoin", "isotrétinoïne"],
        "systeme": "dermatologique",
        "mecanisme": "L'isotrétinoïne orale réduit fortement la taille et l'activité des glandes sébacées, normalise la kératinisation folliculaire et diminue l'inflammation.",
        "posologie": [
            {"situation": "Acné nodulo-kystique sévère ou résistante", "dose": "0,5 mg/kg/j (puis jusqu'à 1 mg/kg/j) au cours d'un repas jusqu'à une dose cumulée de 120 à 150 mg/kg."}
        ],
        "adaptation": {
            "foie": "Contre-indiquée en cas d'insuffisance hépatique ; surveiller transaminases et triglycérides.",
            "rein": "Débuter à faible dose (10 mg/j) en cas d'insuffisance rénale sévère."
        },
        "CI": ["GROSSESSE ET ALLAITEMENT (tératogène absolu : programme de prévention de la grossesse obligatoire)", "Association avec les tétracyclines (hypertension intracrânienne bénigne)"],
        "EI": ["Sécheresse cutanéo-muqueuse constante (chéilite, épistaxis, xérose oculaire)", "Hypertriglycéridémie, élévation des transaminases et troubles de l'humeur à surveiller"],
        "interactions": ["Doxycycline et autres tétracyclines : contre-indication formelle (risque d'hypertension intracrânienne)", "Vitamine A : cumul toxique"],
        "piege": "Chez la femme en âge de procréer, un test de grossesse mensuel négatif et une contraception efficace sont obligatoires avant, pendant et 1 mois après l'arrêt.",
        "confusion": "Le don de sang reste interdit pendant toute la durée du traitement et un mois après l'arrêt."
    },
    {
        "id": "terbinafine",
        "dci": "terbinafine",
        "marque": "Lamisil®",
        "aips_queries": ["lamisil", "terbinafin", "terbinafine"],
        "systeme": "dermatologique",
        "mecanisme": "La terbinafine inhibe la squalène époxydase fongique, provoquant une accumulation toxique de squalène et une action fongicide sur les dermatophytes.",
        "posologie": [
            {"situation": "Onychomycose prouvée à dermatophytes (voie orale)", "dose": "250 mg 1×/j pendant 6 semaines (mains) ou 12 semaines (pieds)."},
            {"situation": "Mycose cutanée superficielle (crème 1 %)", "dose": "1 application 1×/j pendant 1 à 2 semaines."}
        ],
        "adaptation": {
            "foie": "Contre-indiquée par voie orale en cas d'hépatopathie chronique ou active.",
            "rein": "Non recommandée par voie orale si la ClCr est inférieure à 50 ml/min."
        },
        "CI": ["Maladie hépatique chronique ou active (voie orale)", "Hypersensibilité à la terbinafine"],
        "EI": ["Troubles digestifs et perte transitoire du goût (agueusie)", "Hépatotoxicité idiosyncrasique rare imposant un contrôle des transaminases"],
        "interactions": ["Inhibiteur puissant du CYP2D6 : augmente les taux de certains antidépresseurs, bêtabloquants et tamoxifène"],
        "piege": "Toujours confirmer le diagnostic mycologique (prélèvement d'ongle) avant de prescrire 3 mois de terbinafine orale.",
        "confusion": "La terbinafine orale est très active sur les dermatophytes mais peu active sur Candida, où un azolé se préfère."
    },
    {
        "id": "cetirizine",
        "dci": "cétirizine",
        "marque": "Zyrtec®",
        "aips_queries": ["zyrtec", "cetirizin", "cétirizine"],
        "systeme": "dermatologique",
        "mecanisme": "La cétirizine bloque sélectivement les récepteurs histaminergiques H1 périphériques, soulageant le prurit, les papules urticariennes et la rhinorrhée.",
        "posologie": [
            {"situation": "Urticaire chronique ou rhinite allergique (adulte)", "dose": "10 mg 1×/j le soir (en urticaire chronique réfractaire, jusqu'à 4× la dose sur avis spécialisé)."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation hépatique isolée.",
            "rein": "Réduire à 5 mg/j si ClCr 30–49 ml/min, 5 mg un jour sur deux si ClCr 10–29 ml/min ; contre-indiquée si ClCr < 10 ml/min."
        },
        "CI": ["Insuffisance rénale terminale (ClCr < 10 ml/min)"],
        "EI": ["Somnolence modérée chez certains patients et sécheresse buccale"],
        "interactions": ["Alcool et dépresseurs du SNC : potentialisation possible de la somnolence"],
        "piege": "Les antihistaminiques H1 de 2e génération ne doivent jamais remplacer l'adrénaline lors d'une anaphylaxie.",
        "confusion": "Contrairement à l'hydroxyzine de 1re génération, la cétirizine traverse peu la barrière hémato-encéphalique et n'a pas d'effet anticholinergique marqué."
    },

    # ---------- 11. OPHTALMOLOGIQUE ET ORL ----------
    {
        "id": "latanoprost",
        "dci": "latanoprost",
        "marque": "Xalatan®",
        "aips_queries": ["xalatan", "monoprost", "latanoprost"],
        "systeme": "ophtalmologique_orl",
        "mecanisme": "Le latanoprost est un analogue de la prostaglandine F2-alpha qui augmente l'écoulement uvéoscléral de l'humeur aqueuse et abaisse la PIO.",
        "posologie": [
            {"situation": "Glaucome chronique à angle ouvert et hypertonie oculaire", "dose": "1 goutte dans l'œil atteint 1×/j le soir."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation hépatique n'est requise.",
            "rein": "Aucune adaptation rénale n'est requise."
        },
        "CI": ["Hypersensibilité au latanoprost ; prudence en cas d'antécédent de kératite herpétique ou d'œdème maculaire"],
        "EI": ["Hyperémie conjonctivale, allongement des cils et pigmentation brune irréversible de l'iris", "Atrophie graisseuse périorbitaire"],
        "interactions": ["Collyres contenant du thimérosal : précipitation locale ; espacer deux collyres de 5 minutes"],
        "piege": "L'instillation plus d'une fois par jour diminue paradoxalement l'effet hypotonisant oculaire.",
        "confusion": "Contrairement au timolol collyre, le latanoprost n'expose ni à la bradycardie ni au bronchospasme."
    },
    {
        "id": "timolol_collyre",
        "dci": "timolol (collyre)",
        "marque": "Timoptic®",
        "aips_queries": ["timoptic", "timolol"],
        "systeme": "ophtalmologique_orl",
        "mecanisme": "Le timolol est un bêtabloquant non sélectif en collyre qui réduit la sécrétion d'humeur aqueuse par le corps ciliaire.",
        "posologie": [
            {"situation": "Glaucome à angle ouvert", "dose": "1 goutte de collyre à 0,25 % ou 0,5 % 1 à 2×/j (comprimer l'angle interne de l'œil 1 minute après instillation)."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation locale spécifique.",
            "rein": "Aucune adaptation locale spécifique."
        },
        "CI": ["Asthme bronchique et BPCO sévère", "Bradycardie sinusale, BAV 2e/3e degré et insuffisance cardiaque décompensée"],
        "EI": ["Passage systémique provoquant bronchospasme, bradycardie ou chutes chez le sujet âgé", "Picotement oculaire transitoire"],
        "interactions": ["Bêtabloquants oraux, vérapamil et diltiazem : risque additif de bradycardie et de BAV"],
        "piege": "Un collyre bêtabloquant passe dans la circulation générale via la muqueuse nasale et possède les mêmes contre-indications qu'un bêtabloquant oral.",
        "confusion": "L'occlusion du point lacrymal pendant une minute après l'instillation réduit nettement l'absorption systémique."
    },
    {
        "id": "mometasone_nasal",
        "dci": "mométasone furoate (spray nasal)",
        "marque": "Nasonex®",
        "aips_queries": ["nasonex", "mometason", "mométasone"],
        "systeme": "ophtalmologique_orl",
        "mecanisme": "La mométasone nasale diminue localement l'œdème muqueux et l'infiltrat éosinophilique dans la rhinite allergique et la polypose nasosinusienne.",
        "posologie": [
            {"situation": "Rhinite allergique modérée à sévère (adulte)", "dose": "2 pulvérisations (100 µg) dans chaque narine 1×/j, puis 1 pulvérisation par narine en entretien."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation requise.",
            "rein": "Aucune adaptation requise."
        },
        "CI": ["Infection nasale localisée non traitée ou chirurgie/traumatisme nasal récent non cicatrisé"],
        "EI": ["Épistaxis mineure et irritation nasale évitées en orientant l'embout vers l'extérieur (loin de la cloison)"],
        "interactions": ["Inhibiteurs puissants du CYP3A4 (ritonavir) : prudence vis-à-vis d'un effet corticoïde systémique"],
        "piege": "L'efficacité maximale apparaît après 1 à 2 semaines d'usage quotidien régulier ; ne pas arrêter au bout de 48 heures.",
        "confusion": "Contrairement aux vasoconstricteurs nasaux (xylométazoline), le spray corticoïde ne provoque pas de rhinite médicamenteuse rebond."
    },
    {
        "id": "betahistine",
        "dci": "bétahistine",
        "marque": "Betaserc®",
        "aips_queries": ["betaserc", "betahistin", "bétahistine"],
        "systeme": "ophtalmologique_orl",
        "mecanisme": "La bétahistine est un agoniste H1 faible et antagoniste H3 qui améliore la microcirculation labyrinthique et la compensation vestibulaire.",
        "posologie": [
            {"situation": "Maladie de Ménière (prévention des crises vertigineuses)", "dose": "24 mg 2×/j (ou 16 mg 3×/j) au cours des repas."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation hépatique documentée.",
            "rein": "Aucune adaptation rénale documentée."
        },
        "CI": ["Phéochromocytome"],
        "EI": ["Nausées, dyspepsie et céphalées légères"],
        "interactions": ["Antihistaminiques H1 : antagonisme théorique de l'efficacité de la bétahistine"],
        "piege": "La bétahistine ne traite pas le vertige positionnel paroxystique bénin (VPPB), qui relève des manœuvres libératoires d'Epley ou de Semont.",
        "confusion": "Elle s'adresse aux crises récidivantes de maladie de Ménière et non aux vertiges d'origine centrale (AVC cérébelleux)."
    },

    # ---------- 12. GYNÉCO-OBSTÉTRICAL ----------
    {
        "id": "levonorgestrel_ethinylestradiol",
        "dci": "lévonorgestrel + éthinylestradiol",
        "marque": "Microgynon® 30",
        "aips_queries": ["microgynon", "mirabelle", "levonorgestrel", "lévonorgestrel"],
        "systeme": "gyneco_obstetrical",
        "mecanisme": "Cette contraception œstroprogestative de 2e génération inhibe le pic de LH (blocage de l'ovulation) et épaissit la glaire cervicale.",
        "posologie": [
            {"situation": "Contraception orale combinée (SSGO Suisse, 1re intention)", "dose": "1 comprimé 1×/j à heure fixe pendant 21 jours, suivi d'une pause de 7 jours."}
        ],
        "adaptation": {
            "foie": "Contre-indiquée en cas d'hépatopathie active ou de tumeur hépatique.",
            "rein": "Aucune adaptation rénale spécifique."
        },
        "CI": ["Antécédent personnel de TVP/EP ou thrombophilie connue", "Migraine avec aura, tabagisme >= 15 cig/j après 35 ans, HTA non contrôlée et cancer du sein"],
        "EI": ["Risque thromboembolique veineux (le plus bas parmi les pilules combinées en 2e génération)", "Spotting initial, mastodynies et céphalées"],
        "interactions": ["Inducteurs enzymatiques (carbamazépine, rifampicine, millepertuis) : ils annulent l'efficacité contraceptive"],
        "piege": "Toute migraine avec aura contre-indique de façon absolue les œstroprogestatifs (risque d'AVC) ; préférer un progestatif seul.",
        "confusion": "Les pilules de 2e génération au lévonorgestrel présentent un risque de TVP deux fois inférieur aux 3e/4e générations."
    },
    {
        "id": "labetalol",
        "dci": "labétalol",
        "marque": "Trandate®",
        "aips_queries": ["trandate", "labetalol", "labétalol"],
        "systeme": "gyneco_obstetrical",
        "mecanisme": "Le labétalol bloque les récepteurs alpha-1 et bêta-adrénergiques, abaissant la pression artérielle maternelle tout en préservant le débit utéro-placentaire.",
        "posologie": [
            {"situation": "HTA gravidique et prééclampsie (SSGO Suisse)", "dose": "100 à 200 mg 2 à 3×/j par voie orale (max 2400 mg/j) ; en urgence hypertensive : 20 mg IV lent puis paliers selon protocole."}
        ],
        "adaptation": {
            "foie": "Surveillance hépatique stricte (risque rare d'hépatotoxicité cytolytique).",
            "rein": "Aucune adaptation rénale majeure."
        },
        "CI": ["Asthme bronchique et BPCO sévère", "BAV 2e/3e degré, bradycardie sévère et insuffisance cardiaque décompensée"],
        "EI": ["Bradycardie maternelle ou néonatale et hypoglycémie néonatale à surveiller à la naissance", "Vertiges orthostatiques et fourmillements du cuir chevelu"],
        "interactions": ["Vérapamil et diltiazem : risque de bradycardie sévère et de bloc AV"],
        "piege": "Les IEC et sartans sont formellement contre-indiqués pendant toute la grossesse ; le labétalol et la nifédipine sont les choix suisses de référence.",
        "confusion": "L'administration de labétalol en prééclampsie ne remplace pas le sulfate de magnésium pour la prévention de l'éclampsie."
    },
    {
        "id": "sulfate_magnesium",
        "dci": "sulfate de magnésium",
        "marque": "Magnesium sulfuricum Streuli®",
        "aips_queries": ["magnesium", "magnésium", "sulfate"],
        "systeme": "gyneco_obstetrical",
        "mecanisme": "Le magnésium bloque les récepteurs NMDA cérébraux et réduit l'excitabilité neuromusculaire, prévenant et stoppant les crises d'éclampsie.",
        "posologie": [
            {"situation": "Prééclampsie sévère et éclampsie (protocole SSGO/CHUV/HUG)", "dose": "Dose de charge 4 g IV sur 15 à 20 minutes, puis perfusion d'entretien de 1 g/h pendant 24 heures après l'accouchement ou la dernière crise."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation hépatique.",
            "rein": "Réduire la perfusion d'entretien et monitorer la magnésémie en cas d'oligurie (< 30 ml/h) ou d'insuffisance rénale."
        },
        "CI": ["Myasthénie grave et bloc auriculo-ventriculaire sévère"],
        "EI": ["Bouffées de chaleur, abolition des réflexes ostéotendineux (premier signe de surdosage)", "Dépression respiratoire et arrêt cardiaque en cas d'hypermagnésémie sévère"],
        "interactions": ["Inhibiteurs calciques (nifédipine) : surveillance tensionnelle et neuromusculaire rapprochée"],
        "piege": "Surveiller toutes les heures la diurèse, la fréquence respiratoire (> 12/min) et les réflexes rotuliens ; garder du gluconate de calcium 10 % comme antidote prêt au chevet.",
        "confusion": "Le sulfate de magnésium prévient l'éclampsie mais ne constitue pas un antihypertenseur."
    },
    {
        "id": "oxytocine",
        "dci": "oxytocine",
        "marque": "Syntocinon®",
        "aips_queries": ["syntocinon", "oxytocin", "oxytocine"],
        "systeme": "gyneco_obstetrical",
        "mecanisme": "L'oxytocine active les récepteurs myométriaux pour stimuler les contractions utérines rythmiques et assurer la rétraction hémostatique après la délivrance.",
        "posologie": [
            {"situation": "Prévention de l'hémorragie du post-partum (SSGO)", "dose": "5 UI en perfusion IV lente sur 3 à 5 minutes immédiatement après la naissance."},
            {"situation": "Traitement de l'atonie utérine (HPP)", "dose": "Perfusion IV continue de 20 à 40 UI dans 500 ml selon protocole obstétrical suisse."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation hépatique.",
            "rein": "Surveiller la natrémie en cas de perfusions prolongées (effet antidiurétique faible)."
        },
        "CI": ["En déclenchement du travail : disproportion fœto-pelvienne, présentation anormale ou souffrance fœtale aiguë"],
        "EI": ["Hypotension et tachycardie réflexe lors d'un bolus IV trop rapide", "Hyperstimulation utérine (rupture utérine) et hyponatrémie de dilution si perfusion prolongée"],
        "interactions": ["Prostaglandines utérotoniques : respect d'un intervalle minimal pour éviter une hypercinésie"],
        "piege": "Ne jamais administrer l'oxytocine en bolus IV rapide en raison du risque de collapsus tensionnel et d'ischémie myocardique.",
        "confusion": "La carbétocine possède une demi-vie plus longue que l'oxytocine pour la prévention de l'HPP après césarienne."
    },
    {
        "id": "clotrimazole_vaginal",
        "dci": "clotrimazole (vaginal)",
        "marque": "Gyno-Canesten®",
        "aips_queries": ["gyno-canesten", "canesten", "clotrimazol", "clotrimazole"],
        "systeme": "gyneco_obstetrical",
        "mecanisme": "Le clotrimazole inhibe la synthèse de l'ergostérol membranaire de Candida albicans, détruisant l'intégrité cellulaire fongique.",
        "posologie": [
            {"situation": "Candidose vulvovaginale aiguë non compliquée", "dose": "1 comprimé vaginal de 500 mg en prise unique le soir (ou 200 mg pendant 3 soirs) + crème externe si vulvite."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation en usage topique vaginal.",
            "rein": "Aucune adaptation en usage topique vaginal."
        },
        "CI": ["Hypersensibilité aux imidazolés"],
        "EI": ["Sensation transitoire de brûlure ou d'irritation vaginale locale"],
        "interactions": ["Préservatifs et diaphragmes en latex : les excipients gras réduisent leur résistance mécanique"],
        "piege": "Le clotrimazole topique est le traitement sûr de référence pendant la grossesse, contrairement au fluconazole oral à éviter.",
        "confusion": "Une leucorrhée malodorante grisâtre évoque une vaginose bactérienne (métronidazole) et non une candidose."
    },

    # ---------- 13. PÉDIATRIQUE ----------
    {
        "id": "paracetamol_ped",
        "dci": "paracétamol (pédiatrique)",
        "marque": "Dafalgan® enfant / Ben-u-ron®",
        "aips_queries": ["dafalgan", "ben-u-ron", "paracetamol"],
        "systeme": "pediatrique",
        "mecanisme": "Le paracétamol agit sur le centre thermorégulateur hypothalamique et les voies nociceptives centrales avec une excellente marge de tolérance chez l'enfant.",
        "posologie": [
            {"situation": "Fièvre inconfortable ou douleur (SwissPedDose)", "dose": "15 mg/kg/dose par voie orale toutes les 6 heures, maximum 60 mg/kg/24 h (et max 4 g/j)."}
        ],
        "adaptation": {
            "foie": "Contre-indiqué en cas d'insuffisance hépatique sévère ; réduire la dose maximale chez le nouveau-né.",
            "rein": "Espacer les prises toutes les 8 heures en cas d'insuffisance rénale sévère."
        },
        "CI": ["Insuffisance hépatique sévère ou hépatite aiguë"],
        "EI": ["Hépatotoxicité grave uniquement en cas d'erreur de calcul de dose au poids"],
        "interactions": ["Autres préparations contenant du paracétamol : risque de double prise accidentelle"],
        "piege": "Toujours prescrire en mg/kg selon le poids réel de l'enfant et jamais selon l'âge seul ; la voie orale se préfère à la voie rectale à résorption erratique.",
        "confusion": "La fièvre isolée bien tolérée n'exige pas d'antipyrétique systématique ; on traite l'inconfort de l'enfant."
    },
    {
        "id": "ibuprofene_ped",
        "dci": "ibuprofène (pédiatrique)",
        "marque": "Algifor® Junior",
        "aips_queries": ["algifor", "ibuprofen", "ibuprofène"],
        "systeme": "pediatrique",
        "mecanisme": "L'ibuprofène inhibe les COX-1 et COX-2 pour fournir une antalgie et un effet antipyrétique chez l'enfant dès l'âge de 3 à 6 mois.",
        "posologie": [
            {"situation": "Douleur ou fièvre mal tolérée (enfant >= 6 mois, SwissPedDose)", "dose": "10 mg/kg/dose toutes les 6 à 8 heures, maximum 30 mg/kg/24 h."}
        ],
        "adaptation": {
            "foie": "Contre-indiqué en cas d'insuffisance hépatique sévère.",
            "rein": "Contre-indiqué en cas de déshydratation aiguë (gastro-entérite) ou d'insuffisance rénale."
        },
        "CI": ["Varicelle (risque de fasciite nécrosante à streptocoque A)", "Déshydratation aiguë, nourrisson < 3 mois et ulcère digestif"],
        "EI": ["Insuffisance rénale aiguë pré-rénale en contexte de gastro-entérite", "Gastrite et surinfection bactérienne cutanée sévère en cas de varicelle"],
        "interactions": ["Autres AINS et corticoïdes : cumul de toxicité gastrique"],
        "piege": "Interdire formellement l'ibuprofène lors d'une varicelle ou d'une gastro-entérite avec risque de déshydratation.",
        "confusion": "L'alternance systématique paracétamol-ibuprofène n'est pas recommandée en Suisse en raison du risque d'erreur posologique."
    },
    {
        "id": "amoxicilline_ped",
        "dci": "amoxicilline (pédiatrique)",
        "marque": "Clamoxyl® / Amoxicilline Sandoz®",
        "aips_queries": ["clamoxyl", "amoxicillin", "amoxicilline"],
        "systeme": "pediatrique",
        "mecanisme": "L'amoxicilline est une aminopénicilline bactéricide de première ligne contre Streptococcus pneumoniae et Streptococcus pyogenes en pédiatrie suisse.",
        "posologie": [
            {"situation": "Otite moyenne aiguë ou pneumonie communautaire (SwissPedDose / Pédiatrie Suisse)", "dose": "50 mg/kg/j en 2 à 3 prises pendant 5 à 7 jours (80–90 mg/kg/j si pneumocoque de sensibilité diminuée)."},
            {"situation": "Angine à streptocoque A (si antibiothérapie retenue)", "dose": "50 mg/kg/j en 2 prises pendant 6 jours."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation hépatique.",
            "rein": "Espacer les prises si ClCr < 30 ml/min."
        },
        "CI": ["Allergie immédiate avérée aux pénicillines"],
        "EI": ["Diarrhée et éruption cutanée maculo-papuleuse tardive non allergique (surtout lors d'une infection à EBV)"],
        "interactions": ["Méthotrexate : ralentissement de l'élimination rénale"],
        "piege": "En Suisse, une OMA unilatérale non compliquée chez l'enfant >= 2 ans bénéficie d'abord d'une surveillance antalgique de 48 heures sans antibiotique immédiat.",
        "confusion": "L'amoxicilline seule suffit dans la majorité des infections ORL et pulmonaires pédiatriques sans recourir à l'acide clavulanique."
    },
    {
        "id": "dexamethasone_ped",
        "dci": "dexaméthasone (pédiatrique)",
        "marque": "Fortecortin® / Dexaméthasone",
        "aips_queries": ["fortecortin", "dexamethason", "dexaméthasone"],
        "systeme": "pediatrique",
        "mecanisme": "La dexaméthasone est un glucocorticoïde puissant à longue durée d'action (36–72 h) qui résorbe rapidement l'œdème sous-glottique laryngé.",
        "posologie": [
            {"situation": "Faux-croup / laryngite aiguë sous-glottique (SwissPedDose)", "dose": "0,15 à 0,6 mg/kg en prise orale unique (max 10 à 16 mg)."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation pour une dose unique.",
            "rein": "Aucune adaptation pour une dose unique."
        },
        "CI": ["Aucune contre-indication absolue pour une dose unique en détresse respiratoire laryngée (prudence si varicelle évolutive)"],
        "EI": ["Agitation transitoire ou vomissements rares après prise unique"],
        "interactions": ["Vaccins vivants : sans impact clinique notable pour une prise unique courte"],
        "piege": "Une seule dose orale de dexaméthasone couvre toute la durée habituelle d'un faux-croup sans nécessiter de décroissance.",
        "confusion": "La bronchiolite virale du nourrisson ne répond pas aux corticoïdes : la dexaméthasone est réservée au faux-croup et à l'asthme."
    },
    {
        "id": "sels_rehydratation_orale",
        "dci": "sels de réhydratation orale (SRO)",
        "marque": "Elotrans® / Normolytoral®",
        "aips_queries": ["elotrans", "normolytoral", "oralpaedon"],
        "systeme": "pediatrique",
        "mecanisme": "Les SRO exploitent le cotransport sodium-glucose (SGLT1) entérocytaire intact pour restaurer l'absorption d'eau et d'électrolytes malgré la diarrhée.",
        "posologie": [
            {"situation": "Déshydratation légère à modérée sur gastro-entérite (Pédiatrie Suisse)", "dose": "50 à 100 ml/kg en petites gorgées fractionnées sur 4 heures, plus 10 ml/kg par selle liquide."}
        ],
        "adaptation": {
            "foie": "Aucune adaptation hépatique.",
            "rein": "Surveillance ionique si insuffisance rénale oligurique."
        },
        "CI": ["Choc hypovolémique, troubles de conscience ou vomissements incoercibles imposant une voie IV", "Occlusion intestinale"],
        "EI": ["Vomissements si les volumes proposés sont trop importants d'emblée"],
        "interactions": ["Aucune interaction médicamenteuse"],
        "piege": "Ne jamais diluer le sachet dans un volume d'eau différent de celui prescrit (risque d'hypernatrémie si trop concentré).",
        "confusion": "Les boissons sucrées (cola, jus de fruits) aggravent la diarrhée osmotique et ne remplacent jamais les SRO."
    },
    {
        "id": "midazolam_buccal",
        "dci": "midazolam (buccal)",
        "marque": "Buccolam®",
        "aips_queries": ["buccolam", "dormicum", "midazolam"],
        "systeme": "pediatrique",
        "mecanisme": "Le midazolam active les récepteurs GABA-A cérébraux après absorption rapide par la muqueuse jugale pour interrompre une crise convulsive prolongée.",
        "posologie": [
            {"situation": "Crise convulsive fébrile ou épileptique > 5 minutes (SwissPedDose)", "dose": "0,2 à 0,3 mg/kg par voie buccale (seringue préremplie selon âge : 2,5 mg de 3–12 mois, 5 mg de 1–4 ans, 7,5 mg de 5–9 ans, 10 mg >= 10 ans)."}
        ],
        "adaptation": {
            "foie": "Surveillance respiratoire accrue en cas d'hépatopathie sévère.",
            "rein": "Surveillance respiratoire accrue en cas d'insuffisance rénale sévère."
        },
        "CI": ["Myasthénie grave et insuffisance respiratoire sévère", "Hypersensibilité aux benzodiazépines"],
        "EI": ["Sédation post-critique et dépression respiratoire dose-dépendante"],
        "interactions": ["Opioïdes et inhibiteurs du CYP3A4 : majoration de la sédation et du risque d'apnée"],
        "piege": "Déposer la solution lentement entre la joue et la gencive inférieure et non au fond de la gorge pour éviter une fausse route.",
        "confusion": "En Suisse, le midazolam buccal (Buccolam®) remplace avantageusement le diazépam rectal par sa rapidité et son acceptabilité sociale."
    },
]

# =====================================================================
# PATHOLOGIES DES 13 SYSTÈMES (rattachées aux nœuds exacts de squelette.json)
# Chaque pathologie définit :
#   systeme, parent_id (nœud famille ou bloc exact dans squelette.json),
#   slug, nom, source_ch (100 % suisse), bulle{def, pourquoi, confusion, retenir},
#   axes_fonc: [(slug_axe, nom_axe, def_axe, [(slug_classe, nom_classe, def_classe, cible_bio, [mol_ids])])],
#   axes_bio: [(slug_axe, nom_axe, def_axe, [(slug_classe, nom_classe, def_classe, [mol_ids])])]
# =====================================================================
PATHOLOGIES_13 = [
    # 1. RESPIRATOIRE
    {
        "systeme": "respiratoire",
        "parent_id": "r_thorax__trachee_et_bronches__inflammatoire",
        "slug": "asthme",
        "nom": "Asthme bronchique",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse de Pneumologie (SSP) et recommandations HUG/CHUV de médecine de premier recours.",
        "bulle": {
            "def": "L'asthme associe une inflammation chronique des bronches et une hyperréactivité réversible provoquant dyspnée sifflante et toux.",
            "pourquoi": "Il se range en « Inflammatoire » parce que l'infiltrat éosinophilique et mastocytaire entretient l'obstruction bronchique.",
            "confusion": "La BPCO se distingue par un tabagisme marqué et une obstruction qui reste incomplètement réversible après bronchodilatateur.",
            "retenir": "En Suisse, tout adulte asthmatique reçoit un corticostéroïde inhalé (seul ou combiné au formotérol) et jamais un SABA isolé au long cours."
        },
        "axes_fonc": [
            ("controler_inflammation", "Contrôler l'inflammation bronchique", "Cet axe réduit l'inflammation éosinophilique et prévient les exacerbations sévères.", [
                ("csi_laba", "Associations CSI + LABA (stratégie MART)", "Cette classe combine un anti-inflammatoire inhalé et un bronchodilatateur rapide et prolongé.", "Récepteurs glucocorticoïdes et bêta-2 bronchiques", ["budesonide_formoterol"]),
                ("csi", "Corticostéroïdes inhalés (CSI)", "Cette classe constitue le socle anti-inflammatoire quotidien de l'asthme persistant.", "Récepteurs glucocorticoïdes bronchiques", ["fluticasone_inhal"]),
            ]),
            ("lever_bronchospasme", "Lever le bronchospasme aigu", "Cet axe ouvre rapidement les voies aériennes lors d'une crise sifflante.", [
                ("saba", "Bêta-2-agonistes à courte durée d'action (SABA)", "Cette classe relâche le muscle lisse bronchique en quelques minutes.", "Récepteurs bêta-2-adrénergiques", ["salbutamol"]),
                ("lama_ajout", "Anticholinergiques à longue durée d'action (LAMA)", "Cette classe complète la bronchodilatation dans l'asthme sévère non contrôlé.", "Récepteurs muscariniques M3", ["tiotropium"]),
            ]),
        ],
    },
    {
        "systeme": "respiratoire",
        "parent_id": "r_thorax__trachee_et_bronches__degeneratif",
        "slug": "bpco",
        "nom": "Bronchopneumopathie chronique obstructive (BPCO)",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse de Pneumologie (SSP) et recommandations HUG/USZ.",
        "bulle": {
            "def": "La BPCO combine une limitation persistante des débits aériens (VEMS/CVF < 0,7) et une destruction emphysémateuse liée surtout au tabac.",
            "pourquoi": "Elle se range en « Dégénératif » parce que le parenchyme et les bronchioles subissent un remodelage irréversible.",
            "confusion": "L'asthme débute souvent plus tôt et montre une réversibilité spirométrique complète.",
            "retenir": "L'arrêt du tabac et les bronchodilatateurs inhalés de longue durée (LAMA/LABA) forment la base du traitement."
        },
        "axes_fonc": [
            ("bronchodilater_fond", "Assurer la bronchodilatation de fond", "Cet axe diminue la distension thoracique, la dyspnée d'effort et la fréquence des exacerbations.", [
                ("lama", "Anticholinergiques à longue durée d'action (LAMA)", "Cette classe bloque durablement le tonus vagal bronchique.", "Récepteurs muscariniques M3", ["tiotropium"]),
                ("csi_laba_bpco", "Associations CSI + LABA (si éosinophilie / exacerbations)", "Cette classe réduit les exacerbations chez les patients éosinophiliques.", "Récepteurs glucocorticoïdes et bêta-2", ["budesonide_formoterol"]),
            ]),
            ("traiter_exacerbation", "Traiter une exacerbation aiguë", "Cet axe lève le bronchospasme aigu et couvre une surinfection bactérienne purulente.", [
                ("saba_bpco", "Bronchodilatateurs de secours (SABA)", "Cette classe soulage la dyspnée aiguë en inhalation ou nébulisation.", "Récepteurs bêta-2-adrénergiques", ["salbutamol"]),
                ("ab_bpco", "Antibiotiques bêta-lactamines protégés", "Cette classe couvre Haemophilus influenzae, pneumocoque et Moraxella.", "Paroi bactérienne (PLP)", ["amoxicilline_clavulanate"]),
            ]),
        ],
    },
    {
        "systeme": "respiratoire",
        "parent_id": "r_thorax__poumons_parenchyme__infectieux",
        "slug": "pneumonie_communautaire",
        "nom": "Pneumonie communautaire",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse d'Infectiologie (SSI) et recommandations CHUV/HUG.",
        "bulle": {
            "def": "La pneumonie communautaire est une infection aiguë du parenchyme pulmonaire acquise hors hôpital avec foyer radiologique.",
            "pourquoi": "Elle se range en « Infectieux » parce qu'elle résulte d'une prolifération bactérienne ou virale alvéolaire.",
            "confusion": "L'insuffisance cardiaque aiguë et l'embolie pulmonaire peuvent mimer une dyspnée fébrile.",
            "retenir": "L'antibiothérapie probabiliste suisse cible en priorité Streptococcus pneumoniae selon la gravité (score CRB-65)."
        },
        "axes_fonc": [
            ("eradiquer_bacterie", "Éradiquer l'agent pathogène", "Cet axe stérilise le foyer parenchymateux pulmonaire sur une durée courte de 5 à 7 jours.", [
                ("penicilline_inhib", "Pénicillines protégées (co-amoxicilline)", "Cette classe couvre le pneumocoque et les bactéries productrices de bêta-lactamases.", "Synthèse de la paroi bactérienne", ["amoxicilline_clavulanate"]),
                ("c3g_pneumo", "Céphalosporines de 3e génération (hospitalisation)", "Cette classe assure une couverture parentérale fiable des pneumonies sévères.", "Protéines liant la pénicilline (PLP)", ["ceftriaxone"]),
            ]),
        ],
    },
    {
        "systeme": "respiratoire",
        "parent_id": "r_thorax__poumons_parenchyme__degeneratif",
        "slug": "fibrose_pulmonaire",
        "nom": "Fibrose pulmonaire idiopathique",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse de Pneumologie (SSP) et centres experts CHUV/Insel/USZ.",
        "bulle": {
            "def": "La fibrose pulmonaire idiopathique entraîne une cicatrisation progressive et irréversible de l'interstitium pulmonaire avec aspect en rayon de miel.",
            "pourquoi": "Elle se range en « Dégénératif » parce qu'une réparation épithéliale anormale détruit l'architecture alvéolaire.",
            "confusion": "Les pneumopathies interstitielles auto-immunes ou d'hypersensibilité nécessitent un bilan étiologique avant de conclure à une forme idiopathique.",
            "retenir": "Les antifibrosants (nintédanib) ralentissent le déclin de la fonction respiratoire sans guérir les lésions constituées."
        },
        "axes_fonc": [
            ("freiner_fibrose", "Freiner la progression fibrotique", "Cet axe ralentit la perte annuelle de capacité vitale forcée.", [
                ("antifibrosant", "Inhibiteurs de tyrosine-kinases antifibrosants", "Cette classe bloque les voies pro-fibrotiques VEGFR, FGFR et PDGFR.", "Récepteurs tyrosine-kinases fibroblastiques", ["nintedanib"]),
            ]),
        ],
    },

    # 2. DIGESTIF ET HÉPATOBILIAIRE
    {
        "systeme": "digestif_hepatobiliaire",
        "parent_id": "r_abdomen__estomac_et_duodenum__inflammatoire",
        "slug": "rgo_ulcere",
        "nom": "Reflux gastro-œsophagien et ulcère gastroduodénal",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse de Gastroentérologie (SSG) et HUG Médecine de premier recours.",
        "bulle": {
            "def": "L'acidité gastrique lèse la muqueuse œsophagienne ou gastroduodénale, souvent favorisée par Helicobacter pylori ou les AINS.",
            "pourquoi": "Cette atteinte se range en « Inflammatoire » parce que l'érosion acide déclenche une réaction inflammatoire muqueuse.",
            "confusion": "Une douleur épigastrique chez un patient âgé ou avec signes d'alarme impose une endoscopie pour exclure un cancer gastrique ou un SCA.",
            "retenir": "Les IPP guérissent la muqueuse sur une cure limitée et se réévaluent systématiquement pour éviter les prescriptions inutiles au long cours."
        },
        "axes_fonc": [
            ("supprimer_acidite", "Supprimer la sécrétion acide gastrique", "Cet axe élève le pH intragastrique pour permettre la cicatrisation muqueuse.", [
                ("ipp", "Inhibiteurs de la pompe à protons (IPP)", "Cette classe bloque de façon irréversible la pompe H+/K+-ATPase pariétale.", "Pompe H+/K+-ATPase gastrique", ["omeprazole", "pantoprazole"]),
            ]),
        ],
    },
    {
        "systeme": "digestif_hepatobiliaire",
        "parent_id": "r_abdomen__colon__auto_immun",
        "slug": "mici",
        "nom": "Maladies inflammatoires chroniques de l'intestin (MICI)",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse de Gastroentérologie (SSG) et cohorte suisse SIBDCS (CHUV/USZ).",
        "bulle": {
            "def": "Les MICI (maladie de Crohn et rectocolite hémorragique) provoquent une inflammation chronique récidivante du tube digestif par dérèglement immunitaire.",
            "pourquoi": "Elles se rangent en « Auto-immun » parce que la réponse immunitaire muqueuse cible de façon excessive le microbiote et la paroi intestinale.",
            "confusion": "Une colite infectieuse (Campylobacter, C. difficile) se présente par une diarrhée sanglante aiguë et doit toujours être exclue par coproculture.",
            "retenir": "La mésalazine traite les formes légères de RCH, tandis que les anti-TNF (infliximab) contrôlent les formes modérées à sévères."
        },
        "axes_fonc": [
            ("calmer_muqueuse_locale", "Calmer l'inflammation muqueuse locale (RCH)", "Cet axe induit et maintient la rémission dans la rectocolite hémorragique légère à modérée.", [
                ("aminosalicyles", "Aminosalicylés (5-ASA)", "Cette classe exerce un effet anti-inflammatoire topique sur l'épithélium colique.", "Voies inflammatoires muqueuses coliques", ["mesalazine"]),
            ]),
            ("bloquer_tnf", "Bloquer les cytokines pro-inflammatoires", "Cet axe obtient une cicatrisation muqueuse dans les MICI modérées à sévères.", [
                ("anti_tnf", "Anticorps monoclonaux anti-TNF-alpha", "Cette classe neutralise le TNF-alpha après bilan pré-thérapeutique infectieux.", "Cytokine TNF-alpha", ["infliximab"]),
            ]),
        ],
    },
    {
        "systeme": "digestif_hepatobiliaire",
        "parent_id": "r_abdomen__foie__degeneratif",
        "slug": "cirrhose_encephalopathie",
        "nom": "Cirrhose hépatique et encéphalopathie hépatique",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Association Suisse pour l'Étude du Foie (SASL) et HUG/CHUV.",
        "bulle": {
            "def": "La cirrhose remplace le parenchyme hépatique par de la fibrose nodulaire, exposant à l'hypertension portale et à l'encéphalopathie hépatique.",
            "pourquoi": "Elle se range en « Dégénératif » parce que la fibrose chronique détruit progressivement la fonction hépatocytaire.",
            "confusion": "Une confusion chez le patient cirrhotique peut aussi venir d'une hypoglycémie, d'un hématome sous-dural ou d'une infection du liquide d'ascite.",
            "retenir": "Le lactulose titré sur le nombre de selles (2 à 3 selles molles/j) reste le traitement de première ligne de l'encéphalopathie hépatique."
        },
        "axes_fonc": [
            ("reduire_ammoniemie", "Réduire l'ammoniémie colique", "Cet axe piège l'ammoniac dans la lumière colique et corrige l'encéphalopathie.", [
                ("laxatifs_osmotiques", "Disaccharides osmotiques acidifiants", "Cette classe acidifie le côlon et accélère l'élimination fécale de l'ammonium.", "Flore colique et transit osmotique", ["lactulose"]),
            ]),
            ("proteger_cholangiocytes", "Protéger les voies biliaires (cholestase chronique)", "Cet axe ralentit la progression de la cholangite biliaire primitive.", [
                ("acides_biliaires", "Acides biliaires hydrophiles", "Cette classe déplace les acides biliaires endogènes toxiques.", "Transporteurs biliaires hépatocytaires", ["acide_ursodesoxycholique"]),
            ]),
        ],
    },

    # 3. NEUROLOGIQUE
    {
        "systeme": "neurologique",
        "parent_id": "r_tete_et_cou__encephale__fonctionnel",
        "slug": "epilepsie",
        "nom": "Épilepsie focale et généralisée",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Ligue Suisse contre l'Épilepsie et protocoles CHUV/HUG/Insel.",
        "bulle": {
            "def": "L'épilepsie se définit par une prédisposition durable à générer des crises par décharge neuronale hypersynchrone.",
            "pourquoi": "Elle se range en « Fonctionnel » parce que le trouble immédiat est une hyperexcitabilité électrique des réseaux corticaux.",
            "confusion": "Une syncope convulsivante ou une crise psychogène non épileptique peuvent imiter une crise généralisée.",
            "retenir": "Le lévétiracétam offre un large spectre avec très peu d'interactions médicamenteuses, tandis que le lorazépam IV traite l'état de mal en première ligne."
        },
        "axes_fonc": [
            ("prevenir_crises", "Prévenir la récidive des crises", "Cet axe stabilise les membranes neuronales et la libération synaptique au long cours.", [
                ("antiepileptiques_sv2a", "Modulateurs de la protéine SV2A", "Cette classe contrôle les crises focales et généralisées sans induction enzymatique.", "Protéine vésiculaire synaptique SV2A", ["levetiracetam"]),
            ]),
            ("interrompre_etat_mal", "Interrompre un état de mal épileptique", "Cet axe stoppe l'activité critique prolongée avant les lésions neuronales.", [
                ("benzo_iv", "Benzodiazépines anticonvulsivantes", "Cette classe potentialise immédiatement l'inhibition GABAergique.", "Récepteurs GABA-A", ["lorazepam"]),
            ]),
        ],
    },
    {
        "systeme": "neurologique",
        "parent_id": "r_tete_et_cou__encephale__degeneratif",
        "slug": "parkinson",
        "nom": "Maladie de Parkinson",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse de Neurologie (SSN) et HUG/CHUV.",
        "bulle": {
            "def": "La maladie de Parkinson résulte d'une perte progressive des neurones dopaminergiques de la substance noire, causant akinésie, rigidité et tremblement de repos.",
            "pourquoi": "Elle se range en « Dégénératif » parce qu'elle correspond à une synucléinopathie neurodégénérative chronique.",
            "confusion": "Un syndrome parkinsonien iatrogène sous neuroleptiques ou métoclopramide est symétrique et réversible à l'arrêt du médicament.",
            "retenir": "La lévodopa associée à un inhibiteur périphérique (bensérazide) reste le traitement symptomatique le plus efficace."
        },
        "axes_fonc": [
            ("restaurer_dopamine", "Restaurer la transmission dopaminergique striatale", "Cet axe corrige la bradykinésie et la rigidité motrice.", [
                ("precurseur_dopamine", "Lévodopa + inhibiteur de la décarboxylase", "Cette association franchit la barrière hémato-encéphalique et limite les nausées périphériques.", "Voie dopaminergique nigro-striatale", ["levodopa_benserazide"]),
            ]),
        ],
    },
    {
        "systeme": "neurologique",
        "parent_id": "r_tete_et_cou__vascularisation_cerebrale__fonctionnel",
        "slug": "migraine",
        "nom": "Migraine aiguë",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse pour l'Étude des Céphalées (SKG/SSEC).",
        "bulle": {
            "def": "La migraine provoque des crises de céphalées pulsatiles unilatérales accompagnées de photophobie, phonophobie ou nausées.",
            "pourquoi": "Elle se range en « Fonctionnel » parce qu'elle met en jeu une activation réversible du système trigémino-vasculaire.",
            "confusion": "Une céphalée en coup de tonnerre évoque d'abord une hémorragie sous-arachnoïdienne et non une migraine.",
            "retenir": "Les AINS et le sumatriptan traitent la crise aiguë en évitant la surconsommation mensuelle (> 10 j/mois)."
        },
        "axes_fonc": [
            ("juguler_crise_migraine", "Juguler la crise migraineuse", "Cet axe bloque la vasodilatation méningée et la libération de neuropeptides algogènes.", [
                ("triptans", "Agonistes sérotoninergiques 5-HT1B/1D (triptans)", "Cette classe stoppe rapidement les crises modérées à sévères hors contre-indication vasculaire.", "Récepteurs 5-HT1B/1D", ["sumatriptan"]),
                ("ains_migraine", "Anti-inflammatoires non stéroïdiens (AINS)", "Cette classe soulage les crises légères à modérées en première intention.", "Cyclo-oxygénases COX-1/COX-2", ["ibuprofene"]),
            ]),
        ],
    },
    {
        "systeme": "neurologique",
        "parent_id": "r_tete_et_cou__vascularisation_cerebrale__vasculaire",
        "slug": "avc_ischemique",
        "nom": "Accident vasculaire cérébral ischémique aigu",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Swiss Stroke Society (SSS) et Stroke Centers suisses (CHUV/HUG/Insel/USZ/USB).",
        "bulle": {
            "def": "L'AVC ischémique survient lorsqu'un thrombus obstrue une artère cérébrale, créant un déficit neurologique focal soudain.",
            "pourquoi": "Il se range en « Vasculaire » parce que l'interruption du flux sanguin menace la zone de pénombre ischémique.",
            "confusion": "L'hypoglycémie aiguë et l'hémorragie cérébrale imitent l'AVC ischémique ; glycémie capillaire et imagerie urgente sont obligatoires.",
            "retenir": "La thrombolyse intraveineuse par altéplase dans les 4,5 heures sauve la pénombre cérébrale."
        },
        "axes_fonc": [
            ("reperfuser_cerveau", "Reperfuser l'artère cérébrale occluse", "Cet axe dissout le caillot intracrânien dans la fenêtre thérapeutique.", [
                ("thrombolytiques_avc", "Activateurs du plasminogène (rt-PA)", "Cette classe lyse la fibrine du thrombus cérébral en Stroke Center.", "Plasminogène lié à la fibrine", ["alteplase"]),
            ]),
        ],
    },
    {
        "systeme": "neurologique",
        "parent_id": "r_tete_et_cou__encephale__auto_immun",
        "slug": "sclerose_en_plaques",
        "nom": "Sclérose en plaques",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse de Neurologie (SSN) et Société Suisse de la Sclérose en Plaques.",
        "bulle": {
            "def": "La sclérose en plaques est une maladie inflammatoire démyélinisante chronique du système nerveux central évoluant par poussées ou progression.",
            "pourquoi": "Elle se range en « Auto-immun » parce que les lymphocytes auto-réactifs attaquent la myéline centrale.",
            "confusion": "Les neuropathies vasculaires ou carentielles (B12) doivent être écartées lors du bilan initial.",
            "retenir": "Les thérapies de haute efficacité comme l'ocrélizumab anti-CD20 réduisent drastiquement les poussées et le handicap."
        },
        "axes_fonc": [
            ("moduler_immunite_b", "Dépléter les lymphocytes B pathogènes", "Cet axe freine les poussées inflammatoires et la progression radiologique.", [
                ("anti_cd20", "Anticorps monoclonaux anti-CD20", "Cette classe cible sélectivement les lymphocytes B CD20+ tous les 6 mois.", "Antigène CD20 lymphocytaire B", ["ocrelizumab"]),
            ]),
        ],
    },

    # 4. PSYCHÉ (parents = blocs CIM-10 exacts dans r_psychisme)
    {
        "systeme": "psyche",
        "parent_id": "r_psychisme__adulte__f30f39_troubles_de_l_humeur",
        "slug": "depression_majeure",
        "nom": "Épisode dépressif majeur",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse de Psychiatrie et Psychothérapie (SSPP) et HUG/CHUV.",
        "bulle": {
            "def": "L'épisode dépressif majeur associe humeur triste, anhédonie et troubles végétatifs ou cognitifs durant au moins deux semaines.",
            "pourquoi": "Il se range dans le bloc F30-F39 des troubles de l'humeur de l'adulte.",
            "confusion": "Toujours rechercher des antécédents d'hypomanie ou de manie avant de prescrire un antidépresseur seul (risque de virage bipolaire).",
            "retenir": "Les ISRS (sertraline) et IRSN (venlafaxine) s'associent à la psychothérapie avec un suivi rapproché du risque suicidaire initial."
        },
        "axes_fonc": [
            ("restaurer_humeur", "Restaurer l'équilibre thymique", "Cet axe corrige le déficit monoaminergique central et prévient les rechutes.", [
                ("isrs", "Inhibiteurs sélectifs de la recapture de la sérotonine (ISRS)", "Cette classe est la première ligne pharmacologique grâce à sa tolérance favorable.", "Transporteur SERT de la sérotonine", ["sertraline"]),
                ("irsn", "Inhibiteurs de la recapture sérotonine-noradrénaline (IRSN)", "Cette classe s'utilise en dépression modérée à sévère ou résistante aux ISRS.", "Transporteurs SERT et NET", ["venlafaxine"]),
            ]),
        ],
    },
    {
        "systeme": "psyche",
        "parent_id": "r_psychisme__adulte__f30f39_troubles_de_l_humeur",
        "slug": "trouble_bipolaire",
        "nom": "Trouble bipolaire",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse des Troubles Bipolaires (SSTB) et SSPP.",
        "bulle": {
            "def": "Le trouble bipolaire alterne des épisodes maniaques ou hypomaniaques et des épisodes dépressifs majeurs.",
            "pourquoi": "Il se range dans le bloc F30-F39 des troubles de l'humeur.",
            "confusion": "Une dépression bipolaire traitée par antidépresseur en monothérapie expose à un virage maniaque ou à des cycles rapides.",
            "retenir": "Le lithium demeure le thymorégulateur de référence avec un effet démontré sur la prévention du suicide."
        },
        "axes_fonc": [
            ("stabiliser_humeur", "Stabiliser l'humeur au long cours", "Cet axe prévient les rechutes maniaques et dépressives.", [
                ("thymoregulateurs", "Sels de lithium", "Cette classe exige un suivi régulier de la lithiémie, du rein et de la thyroïde.", "Seconds messagers intracellulaires (GSK-3bêta)", ["lithium"]),
            ]),
        ],
    },
    {
        "systeme": "psyche",
        "parent_id": "r_psychisme__adulte__f20f29_schizophrenie_et_troubles_deliran",
        "slug": "schizophrenie",
        "nom": "Schizophrénie et psychose aiguë",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse de Psychiatrie et Psychothérapie (SSPP).",
        "bulle": {
            "def": "La schizophrénie associe des symptômes positifs (délire, hallucinations), négatifs et une désorganisation cognitive.",
            "pourquoi": "Elle se range dans le bloc F20-F29 des troubles psychotiques de l'adulte.",
            "confusion": "Une psychose aiguë toxique (stimulants, cannabis) ou organique doit toujours être éliminée lors d'un premier épisode.",
            "retenir": "Les antipsychotiques atypiques (rispéridone) contrôlent les symptômes positifs moyennant un suivi métabolique et de la prolactine."
        },
        "axes_fonc": [
            ("reduire_symptomes_psychotiques", "Réduire les symptômes psychotiques", "Cet axe atténue l'hyperactivité dopaminergique mésolimbique.", [
                ("antipsychotiques_atypiques", "Antipsychotiques de deuxième génération", "Cette classe bloque les récepteurs 5-HT2A et D2.", "Récepteurs D2 et 5-HT2A", ["risperidone"]),
            ]),
        ],
    },
    {
        "systeme": "psyche",
        "parent_id": "r_psychisme__adulte__f40f48_troubles_nevrotiques_et_lies_au_s",
        "slug": "troubles_anxieux",
        "nom": "Troubles anxieux généralisés et panique",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse de l'Anxiété et de la Dépression (SSAD/SGAD).",
        "bulle": {
            "def": "Les troubles anxieux associent une anticipation anxieuse chronique ou des attaques de panique paroxystiques altérant le quotidien.",
            "pourquoi": "Ils se rangent dans le bloc F40-F48 des troubles anxieux de l'adulte.",
            "confusion": "Une attaque de panique imite un SCA ou une embolie pulmonaire ; l'évaluation somatique initiale reste indispensable.",
            "retenir": "Les ISRS/IRSN constituent le traitement de fond, tandis que le lorazépam reste strictement limité aux crises aiguës courtes."
        },
        "axes_fonc": [
            ("traiter_anxiete_fond", "Traiter l'anxiété de fond", "Cet axe réduit durablement la fréquence des crises sans risque de dépendance.", [
                ("isrs_irsn_anx", "ISRS et IRSN anxiolytiques", "Cette classe agit en 2 à 4 semaines sans tolérance pharmacologique.", "Transporteurs SERT et NET", ["sertraline", "venlafaxine"]),
            ]),
            ("calmer_crise_aigue", "Calmer une crise d'anxiété aiguë sévère", "Cet axe apporte un soulagement rapide mais très limité dans le temps.", [
                ("benzodiazepines", "Benzodiazépines (courte durée)", "Cette classe s'utilise au maximum 2 à 4 semaines pour éviter la dépendance.", "Récepteurs GABA-A", ["lorazepam"]),
            ]),
        ],
    },
    {
        "systeme": "psyche",
        "parent_id": "r_psychisme__adulte__f10f19_troubles_lies_aux_substances",
        "slug": "dependance_alcool",
        "nom": "Trouble lié à l'usage d'alcool",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse de Médecine de l'Addiction (SSAM) et HUG/CHUV.",
        "bulle": {
            "def": "La dépendance à l'alcool associe perte de contrôle, tolérance et syndrome de sevrage à l'arrêt.",
            "pourquoi": "Elle se range dans le bloc F10-F19 des troubles liés aux substances.",
            "confusion": "L'encéphalopathie de Gayet-Wernicke (carence en vitamine B1) peut coexister et impose de la thiamine avant tout apport glucosé.",
            "retenir": "Le lorazépam sécurise le sevrage aigu et l'acamprosate aide au maintien de l'abstinence après le sevrage."
        },
        "axes_fonc": [
            ("securiser_sevrage", "Sécuriser le sevrage alcoolique aigu", "Cet axe prévient les convulsions de sevrage et le delirium tremens.", [
                ("benzo_sevrage", "Benzodiazépines de sevrage", "Cette classe compense l'hyperexcitabilité glutamatergique du sevrage.", "Récepteurs GABA-A", ["lorazepam"]),
            ]),
            ("maintenir_abstinence", "Maintenir l'abstinence au long cours", "Cet axe diminue l'appétence alcoolique après le sevrage physique.", [
                ("anti_craving", "Modulateurs glutamatergiques anti-craving", "Cette classe est utilisable même en cas d'atteinte hépatique.", "Récepteurs NMDA et GABA", ["acamprosate"]),
            ]),
        ],
    },
    {
        "systeme": "psyche",
        "parent_id": "r_psychisme__enfant_et_adolescent__f90f98_troubles_du_comportement_et_des_e",
        "slug": "tdah",
        "nom": "Trouble du déficit de l'attention avec hyperactivité (TDAH)",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse de Psychiatrie et Psychothérapie de l'Enfant et de l'Adolescent (SSPPEA).",
        "bulle": {
            "def": "Le TDAH associe inattention persistante, impulsivité et hyperactivité motrice débutant dans l'enfance avec retentissement scolaire ou social.",
            "pourquoi": "Il se range dans le bloc F90-F98 de l'enfant et de l'adolescent.",
            "confusion": "Un trouble du sommeil, une anxiété ou des difficultés d'apprentissage peuvent mimer une inattention isolée.",
            "retenir": "Le méthylphénidate complète l'approche psychoéducative avec un suivi régulier de la croissance et de la tension artérielle."
        },
        "axes_fonc": [
            ("ameliorer_attention", "Améliorer l'attention et le contrôle inhibiteur", "Cet axe renforce la neurotransmission dopaminergique et noradrénergique préfrontale.", [
                ("psychostimulants", "Psychostimulants (méthylphénidate)", "Cette classe est la première ligne pharmacologique du TDAH modéré à sévère.", "Transporteurs DAT et NET préfrontaux", ["methylphenidate"]),
            ]),
        ],
    },

    # 5. ENDOCRINIEN ET MÉTABOLIQUE
    {
        "systeme": "endocrinien_metabolique",
        "parent_id": "r_endocrinien_et_metabolisme__pancreas_endocrine__endocrinien",
        "slug": "diabete_type_2",
        "nom": "Diabète sucré de type 2",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse d'Endocrinologie et de Diabétologie (SSED/SGED).",
        "bulle": {
            "def": "Le diabète de type 2 associe insulinorésistance périphérique et déclin progressif de l'insulinosécrétion pancréatique.",
            "pourquoi": "Il se range en « Endocrinien » parce qu'il perturbe l'homéostasie hormonale glucidique.",
            "confusion": "Un diabète auto-immun lent de l'adulte (LADA) peut mimer un type 2 mais évolue rapidement vers l'insulinorequérance.",
            "retenir": "Selon la SSED suisse, la metformine s'associe précocement à un inhibiteur SGLT2 ou un agoniste GLP-1 selon le profil cardio-rénal."
        },
        "axes_fonc": [
            ("reduire_insulinoresistance", "Réduire l'insulinorésistance", "Cet axe abaisse la glycémie sans provoquer d'hypoglycémie ni de prise de poids.", [
                ("biguanides", "Biguanides (metformine)", "Cette classe forme la base universelle du traitement si le DFG >= 30 ml/min.", "Néoglucogenèse hépatique (AMPK)", ["metformine"]),
            ]),
            ("stimuler_voie_incretine", "Stimuler la voie des incrétines et protéger le cœur", "Cet axe améliore l'HbA1c, favorise la perte pondérale et réduit les événements cardiovasculaires.", [
                ("agonistes_glp1", "Agonistes des récepteurs du GLP-1", "Cette classe stimule l'insuline de manière glucose-dépendante.", "Récepteurs GLP-1", ["semaglutide"]),
            ]),
            ("suppleer_insuline", "Suppléer l'insuline basale", "Cet axe contrôle la glycémie à jeun lorsque l'insulinopénie progresse.", [
                ("insulines_basales", "Analogues lents de l'insuline", "Cette classe fournit une insulinémie basale stable sur 24 heures.", "Récepteurs de l'insuline", ["insuline_glargine"]),
            ]),
        ],
    },
    {
        "systeme": "endocrinien_metabolique",
        "parent_id": "r_endocrinien_et_metabolisme__thyroide__endocrinien",
        "slug": "dysthyroidies",
        "nom": "Hypothyroïdie et hyperthyroïdie",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse d'Endocrinologie et de Diabétologie (SSED/SGED).",
        "bulle": {
            "def": "Les dysthyroïdies traduisent un déficit (hypothyroïdie) ou un excès (hyperthyroïdie) de sécrétion des hormones thyroïdiennes T4 et T3.",
            "pourquoi": "Elles se rangent en « Endocrinien » parce qu'elles dérèglent l'axe hypothalamo-hypophyso-thyroïdien.",
            "confusion": "Une thyroïdite subaiguë relargue des hormones préformées et ne répond pas aux antithyroïdiens de synthèse.",
            "retenir": "La lévothyroxine substitue l'hypothyroïdie avec contrôle de la TSH à 6 semaines ; le carbimazole freine l'hyperthyroïdie avec alerte agranulocytose."
        },
        "axes_fonc": [
            ("substituer_t4", "Substituer le déficit hormonal (hypothyroïdie)", "Cet axe normalise la TSH et les symptômes d'hypométabolisme.", [
                ("hormones_thyroidiennes", "Hormones thyroïdiennes de synthèse", "Cette classe s'administre le matin à jeun à distance du fer et du calcium.", "Récepteurs nucléaires thyroïdiens", ["levothyroxine"]),
            ]),
            ("freiner_synthese_thyroidienne", "Freiner la synthèse thyroïdienne (hyperthyroïdie)", "Cet axe bloque la thyroperoxydase dans la maladie de Basedow.", [
                ("antithyroidiens", "Antithyroïdiens de synthèse", "Cette classe impose une vigilance absolue en cas de fièvre ou d'angine.", "Thyroperoxydase thyroïdienne", ["carbimazole"]),
            ]),
        ],
    },
    {
        "systeme": "endocrinien_metabolique",
        "parent_id": "r_endocrinien_et_metabolisme__metabolisme_phosphocalcique_et_osseux__degeneratif",
        "slug": "osteoporose",
        "nom": "Ostéoporose",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Association Suisse contre l'Ostéoporose (ASCO/SVGO).",
        "bulle": {
            "def": "L'ostéoporose fragilise l'architecture osseuse et augmente le risque de fractures vertébrales, du poignet et de la hanche.",
            "pourquoi": "Elle se range en « Dégénératif » parce que la perte de masse osseuse prédomine avec le vieillissement et la carence œstrogénique.",
            "confusion": "L'ostéomalacie (carence sévère en vitamine D) et le myélome multiple doivent être exclus avant de traiter une fracture de fragilité.",
            "retenir": "L'alendronate hebdomadaire après correction vitamino-calcique réduit significativement les fractures majeures."
        },
        "axes_fonc": [
            ("freiner_resorption_osseuse", "Freiner la résorption ostéoclastique", "Cet axe préserve la densité minérale osseuse et prévient les fractures.", [
                ("bisphosphonates", "Bisphosphonates oraux", "Cette classe s'administre à jeun avec un grand verre d'eau en position redressée.", "Ostéoclastes (hydroxyapatite)", ["alendronate"]),
            ]),
        ],
    },
    {
        "systeme": "endocrinien_metabolique",
        "parent_id": "r_endocrinien_et_metabolisme__surrenales__endocrinien",
        "slug": "insuffisance_surrenalienne",
        "nom": "Insuffisance surrénalienne",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse d'Endocrinologie et de Diabétologie (SSED/SGED).",
        "bulle": {
            "def": "L'insuffisance surrénalienne correspond à un déficit en cortisol (et en aldostérone dans les formes primaires) exposant au choc hypovolémique.",
            "pourquoi": "Elle se range en « Endocrinien » parce qu'elle résulte d'une défaillance corticosurrénalienne ou corticotrope.",
            "confusion": "Une hyponatrémie avec hyperkaliémie et hypotension oriente fortement vers une insuffisance surrénalienne primaire.",
            "retenir": "L'hydrocortisone substitue le cortisol et sa dose doit être immédiatement majorée en cas de stress ou d'infection."
        },
        "axes_fonc": [
            ("substituer_cortisol", "Substituer le déficit en cortisol", "Cet axe reproduit le rythme circadien physiologique et sauve la vie en crise aiguë.", [
                ("glucocorticoides_subst", "Glucocorticoïdes physiologiques", "Cette classe s'administre en 2 à 3 prises orales ou en IV urgent lors d'une crise.", "Récepteurs glucocorticoïdes et minéralocorticoïdes", ["hydrocortisone"]),
            ]),
        ],
    },

    # 6. RÉNAL ET URO-GÉNITAL
    {
        "systeme": "renal_uro_genital",
        "parent_id": "r_pelvis__vessie__infectieux",
        "slug": "infections_urinaires",
        "nom": "Infections urinaires basses et pyélonéphrite",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse d'Infectiologie (SSI) et recommandations HUG/CHUV.",
        "bulle": {
            "def": "Les infections urinaires regroupent la cystite aiguë (vessie) et la pyélonéphrite (parenchyme rénal avec fièvre et douleur lombaire).",
            "pourquoi": "Elles se rangent en « Infectieux » parce qu'Escherichia coli colonise les voies urinaires par voie ascendante.",
            "confusion": "Une bactériurie asymptomatique ne se traite jamais en dehors de la grossesse ou d'une chirurgie urologique programmée.",
            "retenir": "La nitrofurantoïne et la fosfomycine traitent la cystite simple, tandis que la ceftriaxone IV traite la pyélonéphrite sévère."
        },
        "axes_fonc": [
            ("traiter_cystite", "Traiter une cystite aiguë simple", "Cet axe obtient de fortes concentrations urinaires tout en épargnant la flore intestinale.", [
                ("antibio_urinaires", "Antibiotiques à tropisme urinaire exclusif", "Cette classe ne diffuse pas dans le rein et se réserve aux infections basses.", "Paroi et ADN bactériens urinaires", ["nitrofurantoine", "fosfomycine"]),
            ]),
            ("traiter_pyelonephrite", "Traiter une pyélonéphrite aiguë", "Cet axe assure une forte diffusion tissulaire rénale et sanguine.", [
                ("c3g_uro", "Céphalosporines de 3e génération", "Cette classe couvre les entérobactéries en première ligne hospitalière.", "Protéines liant la pénicilline (PLP)", ["ceftriaxone"]),
            ]),
        ],
    },
    {
        "systeme": "renal_uro_genital",
        "parent_id": "r_pelvis__prostate_et_vesicules_seminales__degeneratif",
        "slug": "hbp",
        "nom": "Hyperplasie bénigne de la prostate (HBP)",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse d'Urologie (SSU) et HUG.",
        "bulle": {
            "def": "L'HBP correspond à une hypertrophie bénigne de la zone transitionnelle prostatique entraînant dysurie, pollakiurie et nycturie.",
            "pourquoi": "Elle se range en « Dégénératif » parce que l'hyperplasie fibromusculaire progresse avec l'âge.",
            "confusion": "Un cancer de la prostate ou une sténose urétrale peuvent causer les mêmes troubles mictionnels.",
            "retenir": "La tamsulosine relâche immédiatement le col vésical et le finastéride réduit le volume prostatique au long cours."
        },
        "axes_fonc": [
            ("relacher_col_vesical", "Relâcher le tonus prostatique", "Cet axe améliore rapidement le jet urinaire en quelques jours.", [
                ("alpha_bloquants_uro", "Alpha-1A-bloquants urosélectifs", "Cette classe expose au syndrome de l'iris flasque lors d'une chirurgie de cataracte.", "Récepteurs alpha-1A prostatiques", ["tamsulosine"]),
            ]),
            ("reduire_volume_prostate", "Réduire le volume prostatique", "Cet axe diminue le risque de rétention aiguë d'urine sur les grosses prostates.", [
                ("inhib_5ar", "Inhibiteurs de la 5-alpha-réductase", "Cette classe divise par deux le taux de PSA après 6 mois.", "Enzyme 5-alpha-réductase de type 2", ["finasteride"]),
            ]),
        ],
    },
    {
        "systeme": "renal_uro_genital",
        "parent_id": "r_pelvis__penis__fonctionnel",
        "slug": "dysfonction_erectile",
        "nom": "Dysfonction érectile",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse d'Urologie (SSU).",
        "bulle": {
            "def": "La dysfonction érectile désigne l'incapacité persistante d'obtenir ou de maintenir une érection suffisante pour un rapport satisfaisant.",
            "pourquoi": "Elle se range en « Fonctionnel » tout en constituant un marqueur sentinelle précieux d'atteinte endothéliale cardiovasculaire.",
            "confusion": "Un hypogonadisme ou un effet indésirable médicamenteux (ISRS, bêtabloquants) doivent être recherchés.",
            "retenir": "Le sildénafil est très efficace mais formellement contre-indiqué avec tout dérivé nitré."
        },
        "axes_fonc": [
            ("favoriser_vasodilatation_caverneuse", "Favoriser la vasodilatation caverneuse", "Cet axe prolonge l'action du GMP cyclique lors de la stimulation sexuelle.", [
                ("ipde5", "Inhibiteurs de la phosphodiestérase 5 (IPDE5)", "Cette classe est absolument incompatible avec les dérivés nitrés.", "Enzyme PDE5 des corps caverneux", ["sildenafil"]),
            ]),
        ],
    },

    # 7. HÉMATOLOGIQUE ET ONCOLOGIQUE
    {
        "systeme": "hematologique_oncologique",
        "parent_id": "r_sang_et_hemostase__globules_rouges__degeneratif",
        "slug": "anemies_carentielles",
        "nom": "Anémies carentielles (fer et vitamine B12)",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse d'Hématologie (SSH) et HUG Médecine de premier recours.",
        "bulle": {
            "def": "Les anémies carentielles résultent d'un déficit en fer (microcytaire) ou en vitamine B12/folates (macrocytaire mégaloblastique).",
            "pourquoi": "Elles se rangent sur la lignée érythrocytaire par défaut de substrat nécessaire à l'érythropoïèse.",
            "confusion": "Une anémie microcytaire peut aussi révéler une thalassémie ; la ferritine et le bilan martial tranchent.",
            "retenir": "Le fer IV corrige rapidement la carence martiale en cas de malabsorption ou d'échec oral ; la vitamine B12 corrige l'anémie et protège le système nerveux."
        },
        "axes_fonc": [
            ("reconstituer_reserves_fer", "Reconstituer les réserves martiales", "Cet axe restaure rapidement la ferritine et l'hémoglobine.", [
                ("fer_iv", "Fer intraveineux (carboxymaltose ferrique)", "Cette classe s'emploie en cas d'intolérance orale, malabsorption ou ICFEr.", "Érythropoïèse et stock réticulo-endothélial", ["fer_carboxymaltose"]),
            ]),
            ("corriger_carence_b12", "Corriger la carence en cobalamine", "Cet axe normalise la synthèse de l'ADN médullaire et stoppe la neuropathie.", [
                ("cobalamines", "Vitamine B12 (cyanocobalamine / hydroxocobalamine)", "Cette classe s'administre par voie IM en cas de malabsorption ou d'atteinte neurologique.", "Métabolisme folates-ADN et myéline", ["vitamine_b12"]),
            ]),
        ],
    },
    {
        "systeme": "hematologique_oncologique",
        "parent_id": "r_sang_et_hemostase__moelle_osseuse__tumoral",
        "slug": "neutropenie_febrile_support",
        "nom": "Neutropénie fébrile et soins de support en oncologie",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse d'Oncologie Médicale (SSOM) et SSI.",
        "bulle": {
            "def": "La neutropénie fébrile (neutrophiles < 0,5 G/l avec fièvre >= 38,3 °C) est une urgence vitale post-chimiothérapie exposant au choc septique.",
            "pourquoi": "Elle se range en « Tumoral » parce qu'elle complique directement les chimiothérapies anticancéreuses.",
            "confusion": "L'absence de foyer clinique ne rassure jamais chez le patient neutropénique qui ne peut former de pus.",
            "retenir": "L'antibiothérapie IV antipyocyanique dans l'heure (pipéracilline-tazobactam), la prophylaxie par G-CSF et l'antiémèse par ondansétron sécurisent les cycles."
        },
        "axes_fonc": [
            ("couvrir_urgence_infectieuse", "Couvrir immédiatement le sepsis neutropénique", "Cet axe traite d'emblée Pseudomonas aeruginosa et les bacilles à Gram négatif.", [
                ("betalactamines_antipyocyaniques", "Pénicillines antipyocyaniques protégées", "Cette classe s'administre dans l'heure suivant les hémocultures.", "Paroi bactérienne large spectre", ["piperacilline_tazobactam"]),
            ]),
            ("soutenir_moelle_et_tolerance", "Soutenir la moelle et prévenir les vomissements", "Cet axe raccourcit la neutropénie et améliore la tolérance de la chimiothérapie.", [
                ("gcsf", "Facteurs de croissance granulocytaires (G-CSF)", "Cette classe stimule la maturation médullaire des neutrophiles.", "Récepteurs G-CSF médullaires", ["filgrastim"]),
                ("setrons", "Antagonistes sérotoninergiques 5-HT3 (sétrons)", "Cette classe prévient les nausées et vomissements aigus chimio-induits.", "Récepteurs 5-HT3", ["ondansetron"]),
            ]),
        ],
    },

    # 8. INFECTIEUX ET IMMUNITAIRE
    {
        "systeme": "infectieux_immunitaire",
        "parent_id": "r_immunite_et_infection__infection_systemique_et_sepsis__infectieux",
        "slug": "sepsis_infections_graves",
        "nom": "Sepsis, bactériémies à staphylocoques et infections virales",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse d'Infectiologie (SSI) et OFSP.",
        "bulle": {
            "def": "Le sepsis associe une infection grave et une dysfonction d'organe menaçant le pronostic vital ; les infections virales chroniques (VIH/VHB) ou aiguës (HSV/VZV) requièrent un ciblage antiviral précis.",
            "pourquoi": "Ces atteintes se rangent en « Infectieux » parce que la maîtrise rapide de l'agent pathogène conditionne la survie.",
            "confusion": "Toujours désescalader l'antibiothérapie large dès réception de l'antibiogramme (flucloxacilline sur SASM plutôt que vancomycine).",
            "retenir": "La vancomycine cible le SARM, la flucloxacilline cible le SASM, le valaciclovir traite HSV/VZV et ténofovir-emtricitabine bloque VIH/VHB."
        },
        "axes_fonc": [
            ("cibler_gram_positif", "Cibler les bactéries à Gram positif graves", "Cet axe distingue la couverture du SASM et celle du SARM.", [
                ("penicillines_m", "Pénicillines M antistaphylococciques", "Cette classe est le traitement optimal des bactériémies à SASM.", "PLP de Staphylococcus aureus sensible", ["flucloxacilline"]),
                ("glycopeptides", "Glycopeptides (vancomycine)", "Cette classe couvre le SARM et les entérocoques résistants sous suivi plasmatique.", "Peptidoglycane Gram positif", ["vancomycine"]),
            ]),
            ("inhiber_replication_virale", "Inhiber la réplication virale", "Cet axe bloque la polymérase herpétique ou la transcriptase inverse du VIH.", [
                ("antiherpetiques", "Analogues nucléosidiques antiherpétiques", "Cette classe raccourcit le zona et l'herpès moyennant adaptation rénale.", "ADN polymérase HSV/VZV", ["valaciclovir"]),
                ("antiretroviraux_inti", "Inhibiteurs nucléosidiques de la transcriptase inverse (INTI)", "Cette classe forme le socle de la PrEP et des trithérapies anti-VIH.", "Transcriptase inverse VIH/VHB", ["tenofovir_emtricitabine"]),
            ]),
        ],
    },
    {
        "systeme": "infectieux_immunitaire",
        "parent_id": "r_immunite_et_infection__immunite_adaptative__inflammatoire",
        "slug": "anaphylaxie",
        "nom": "Anaphylaxie et allergie systémique aiguë",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse d'Allergologie et d'Immunologie (SSAI).",
        "bulle": {
            "def": "L'anaphylaxie est une réaction d'hypersensibilité immédiate grave mettant en jeu le pronostic vital par collapsus circulatoire ou œdème laryngé.",
            "pourquoi": "Elle se range en « Inflammatoire » parce qu'elle résulte d'une dégranulation mastocytaire massive IgE-médiée.",
            "confusion": "Une syncope vasovagale s'accompagne de bradycardie sans urticaire ni bronchospasme.",
            "retenir": "L'injection intramusculaire immédiate d'adrénaline dans la cuisse constitue le seul geste salvateur de première ligne."
        },
        "axes_fonc": [
            ("inverser_choc_anaphylactique", "Inverser le choc et le bronchospasme", "Cet axe restaure immédiatement la pression artérielle et lève l'œdème des voies aériennes.", [
                ("sympathomimetiques_urgence", "Catécholamines d'urgence (adrénaline IM)", "Cette classe agit en quelques secondes sur les récepteurs alpha et bêta.", "Récepteurs alpha-1, bêta-1 et bêta-2", ["adrenaline_anaphylaxie"]),
            ]),
        ],
    },

    # 9. LOCOMOTEUR ET RHUMATOLOGIQUE
    {
        "systeme": "locomoteur_rhumatologique",
        "parent_id": "r_membres_et_appareil_locomoteur__articulations_et_synoviale__auto_immun",
        "slug": "polyarthrite_rhumatoide",
        "nom": "Polyarthrite rhumatoïde",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse de Rhumatologie (SSR).",
        "bulle": {
            "def": "La polyarthrite rhumatoïde est un rhumatisme inflammatoire chronique bilatéral et symétrique détruisant le cartilage et l'os sous-chondral.",
            "pourquoi": "Elle se range en « Auto-immun » parce que la synovite proliférative est entretenue par des auto-anticorps (FR, anti-CCP).",
            "confusion": "L'arthrose donne des douleurs mécaniques sans dérouillage matinal prolongé ni syndrome inflammatoire biologique.",
            "retenir": "Le méthotrexate hebdomadaire avec acide folique est le traitement de fond de première ligne ; les anti-TNF s'ajoutent en cas d'échec."
        },
        "axes_fonc": [
            ("freiner_destruction_articulaire", "Freiner la destruction articulaire (DMARD)", "Cet axe vise la rémission clinique précoce pour éviter les déformations.", [
                ("dmard_conv", "DMARD synthétiques conventionnels", "Cette classe s'administre une seule fois par semaine avec acide folique.", "Voie de l'adénosine et prolifération lymphocytaire", ["methotrexate"]),
                ("dmard_bio", "Biothérapies anti-TNF-alpha", "Cette classe s'ajoute lorsque le méthotrexate seul reste insuffisant.", "Cytokine TNF-alpha", ["infliximab"]),
            ]),
        ],
    },
    {
        "systeme": "locomoteur_rhumatologique",
        "parent_id": "r_membres_et_appareil_locomoteur__articulations_et_synoviale__inflammatoire",
        "slug": "goutte",
        "nom": "Goutte et hyperuricémie",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse de Rhumatologie (SSR).",
        "bulle": {
            "def": "La goutte provoque des arthrites microcristallines aiguës très douloureuses liées au dépôt articulaire de cristaux d'urate monosodique.",
            "pourquoi": "Elle se range en « Inflammatoire » parce que les cristaux activent l'inflammasome NLRP3 et l'IL-1bêta.",
            "confusion": "Une arthrite septique aiguë présente le même tableau de monoarthrite fébrile et exige une ponction articulaire au moindre doute.",
            "retenir": "Les AINS traitent la crise aiguë et l'allopurinol titré progressivement abaisse durablement l'uricémie sous 360 µmol/l."
        },
        "axes_fonc": [
            ("calmer_crise_goutte", "Calmer l'inflammation de la crise aiguë", "Cet axe soulage rapidement la douleur articulaire aiguë.", [
                ("ains_goutte", "Anti-inflammatoires non stéroïdiens", "Cette classe s'utilise en cure courte si la fonction rénale le permet.", "Cyclo-oxygénases COX-1/COX-2", ["ibuprofene"]),
            ]),
            ("abaisser_uricemie", "Abaisser l'uricémie au long cours", "Cet axe dissout les cristaux d'urate et prévient les nouvelles crises.", [
                ("inhib_xanthine_oxydase", "Inhibiteurs de la xanthine oxydase", "Cette classe se titre par paliers en surveillant la peau et le DFG.", "Enzyme xanthine oxydase", ["allopurinol"]),
            ]),
        ],
    },
    {
        "systeme": "locomoteur_rhumatologique",
        "parent_id": "r_rachis_moelle_et_racines__rachis_osseux_et_disques__degeneratif",
        "slug": "douleurs_locomotrices",
        "nom": "Arthrose, lombalgie et douleurs neuropathiques",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse de Rhumatologie (SSR) et HUG Antalgie.",
        "bulle": {
            "def": "Les douleurs locomotrices distinguent les douleurs nociceptives (arthrose, lombalgie mécanique) et les douleurs neuropathiques (radiculopathie comprimée).",
            "pourquoi": "Elles se rangent en « Dégénératif » parce que l'usure discale et cartilagineuse en est le substrat principal.",
            "confusion": "Une lombalgie avec drapeaux rouges (déficit moteur, syndrome de la queue de cheval, fièvre) exige une imagerie urgente.",
            "retenir": "Adapter l'antalgique au mécanisme : paracétamol/AINS pour la douleur nociceptive, prégabaline pour la composante neuropathique."
        },
        "axes_fonc": [
            ("soulager_douleur_nociceptive", "Soulager la douleur nociceptive", "Cet axe réduit la douleur mécanique en privilégiant la dose minimale efficace.", [
                ("antalgiques_palier1", "Antalgiques non opioïdes et AINS", "Cette classe associe le paracétamol en 1re intention et l'ibuprofène en cure courte.", "Voies nociceptives centrales et COX", ["paracetamol", "ibuprofene"]),
            ]),
            ("soulager_douleur_neuropathique", "Soulager la douleur neuropathique", "Cet axe calme les brûlures et décharges électriques radiculaires.", [
                ("gabapentinoides", "Gabapentinoïdes (prégabaline)", "Cette classe module les canaux calciques présynaptiques avec adaptation rénale.", "Sous-unité alpha-2-delta calcique", ["pregabaline"]),
            ]),
        ],
    },

    # 10. DERMATOLOGIQUE
    {
        "systeme": "dermatologique",
        "parent_id": "r_peau_et_phaneres__epiderme__inflammatoire",
        "slug": "eczema_psoriasis_urticaire",
        "nom": "Dermatite atopique, psoriasis et urticaire",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse de Dermatologie et Vénéréologie (SSDV).",
        "bulle": {
            "def": "Ces dermatoses inflammatoires fréquentes se manifestent par des plaques prurigineuses suintantes (eczéma), squameuses bien limitées (psoriasis) ou fugaces (urticaire).",
            "pourquoi": "Elles se rangent en « Inflammatoire » parce qu'une cascade immunitaire cutanée entretient les lésions.",
            "confusion": "Une mycose cutanée traitée par dermocorticoïde seul s'étend de manière atypique (tinea incognito).",
            "retenir": "La mométasone calme l'eczéma, l'association calcipotriol-bétaméthasone traite le psoriasis en plaques et la cétirizine contrôle l'urticaire."
        },
        "axes_fonc": [
            ("calmer_inflammation_cutanee", "Calmer l'inflammation cutanée topique", "Cet axe contrôle les poussées d'eczéma et de psoriasis en plaques.", [
                ("dermocorticoides", "Dermocorticoïdes de classe III", "Cette classe traite les poussées d'eczéma sur le tronc et les membres.", "Récepteurs glucocorticoïdes cutanés", ["mometasone_topique"]),
                ("vitd_corticoide", "Associations vitamine D3 + dermocorticoïde", "Cette classe normalise la kératinisation et l'inflammation psoriasique.", "Récepteurs VDR et glucocorticoïdes", ["calcipotriol_betamethasone"]),
            ]),
            ("bloquer_prurit_histaminique", "Bloquer le prurit histaminique", "Cet axe contrôle les papules et le prurit de l'urticaire.", [
                ("antihistaminiques_h1", "Antihistaminiques H1 de 2e génération", "Cette classe s'administre en prise quotidienne unique peu sédative.", "Récepteurs H1 périphériques", ["cetirizine"]),
            ]),
        ],
    },
    {
        "systeme": "dermatologique",
        "parent_id": "r_peau_et_phaneres__glandes_sudorales_et_sebacees__inflammatoire",
        "slug": "acne_severe",
        "nom": "Acné sévère nodulo-kystique",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse de Dermatologie et Vénéréologie (SSDV).",
        "bulle": {
            "def": "L'acné sévère associe hyperséborrhée, obstruction folliculaire et nodules inflammatoires profonds à risque cicatriciel.",
            "pourquoi": "Elle se range en « Inflammatoire » sur l'unité pilo-sébacée.",
            "confusion": "La rosacée ne comporte pas de comédons et touche le sujet plus âgé.",
            "retenir": "L'isotrétinoïne orale guérit l'acné sévère sous programme strict de prévention de la grossesse."
        },
        "axes_fonc": [
            ("atrophiier_glandes_sebacees", "Réduire durablement l'activité sébacée", "Cet axe prévient les cicatrices définitives des formes nodulo-kystiques.", [
                ("retinoides_oraux", "Rétinoïdes systémiques (isotrétinoïne)", "Cette classe est un tératogène majeur interdit avec les tétracyclines.", "Récepteurs nucléaires RAR sébacés", ["isotretinoine"]),
            ]),
        ],
    },
    {
        "systeme": "dermatologique",
        "parent_id": "r_peau_et_phaneres__ongles__infectieux",
        "slug": "mycoses_cutanees_ongles",
        "nom": "Mycoses cutanées et onychomycoses",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse de Dermatologie et Vénéréologie (SSDV).",
        "bulle": {
            "def": "Les dermatophytoses infectent la couche cornée de la peau ou la tablette unguéale.",
            "pourquoi": "Elles se rangent en « Infectieux » parce qu'un champignon filamenteux envahit la kératine.",
            "confusion": "Un psoriasis unguéal ou un traumatisme mécanique imite une onychomycose ; un prélèvement mycologique précède tout traitement oral.",
            "retenir": "La terbinafine (locale sur la peau, orale sur l'ongle prouvé) est le traitement fongicide de choix contre les dermatophytes."
        },
        "axes_fonc": [
            ("eradiquer_dermatophyte", "Éradiquer le dermatophyte", "Cet axe détruit le champignon en bloquant la synthèse de son ergostérol.", [
                ("allylamines", "Antifongiques allylamines (terbinafine)", "Cette classe impose un contrôle hépatique avant une cure orale prolongée.", "Squalène époxydase fongique", ["terbinafine"]),
            ]),
        ],
    },

    # 11. OPHTALMOLOGIQUE ET ORL
    {
        "systeme": "ophtalmologique_orl",
        "parent_id": "r_tete_et_cou__oeil_et_orbite__degeneratif",
        "slug": "glaucome",
        "nom": "Glaucome chronique à angle ouvert",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse d'Ophtalmologie (SSO).",
        "bulle": {
            "def": "Le glaucome chronique est une neuropathie optique progressive souvent liée à une pression intraoculaire excessive, amputant le champ visuel de façon silencieuse.",
            "pourquoi": "Il se range en « Dégénératif » parce que les fibres ganglionnaires rétiniennes disparaissent irréversiblement.",
            "confusion": "Le glaucome aigu par fermeture de l'angle est une urgence douloureuse avec œil rouge et mydriase aréactive.",
            "retenir": "Le latanoprost le soir et le timolol collyre (hors asthme/bradycardie) abaissent durablement la pression intraoculaire."
        },
        "axes_fonc": [
            ("abaisser_pio", "Abaisser la pression intraoculaire", "Cet axe freine la perte du champ visuel en facilitant le drainage ou en réduisant la sécrétion d'humeur aqueuse.", [
                ("analogues_prostaglandines", "Analogues des prostaglandines en collyre", "Cette classe est la première ligne grâce à son efficacité et sa prise unique vespérale.", "Voie uvéosclérale (récepteurs FP)", ["latanoprost"]),
                ("betabloquants_collyre", "Bêtabloquants ophtalmiques", "Cette classe possède les mêmes contre-indications pulmonaires et cardiaques qu'un bêtabloquant oral.", "Corps ciliaire (récepteurs bêta)", ["timolol_collyre"]),
            ]),
        ],
    },
    {
        "systeme": "ophtalmologique_orl",
        "parent_id": "r_tete_et_cou__nez_sinus_et_cavum__inflammatoire",
        "slug": "rhinite_allergique",
        "nom": "Rhinite allergique et rhinosinusite chronique",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse d'ORL (SSORL) et SSAI.",
        "bulle": {
            "def": "La rhinite allergique associe obstruction nasale, rhinorrhée claire, éternuements et prurit déclenchés par des aéroallergènes.",
            "pourquoi": "Elle se range en « Inflammatoire » parce qu'une inflammation IgE-dépendante œdématie la muqueuse nasale.",
            "confusion": "Une rhinite médicamenteuse résulte d'un abus de sprays vasoconstricteurs décongestionnants au-delà de 5 à 7 jours.",
            "retenir": "La mométasone en spray nasal et la cétirizine orale contrôlent efficacement les symptômes sans effet rebond."
        },
        "axes_fonc": [
            ("reduire_oedeme_nasal", "Réduire l'inflammation et l'œdème nasal", "Cet axe lève l'obstruction nasale durablement sans risque d'effet rebond.", [
                ("corticoides_nasaux", "Corticoïdes topiques nasaux", "Cette classe constitue le traitement le plus efficace sur l'obstruction nasale.", "Récepteurs glucocorticoïdes muqueux", ["mometasone_nasal"]),
                ("antihistaminiques_orl", "Antihistaminiques H1 oraux", "Cette classe soulage rapidement les éternuements et le prurit oculonasal.", "Récepteurs H1", ["cetirizine"]),
            ]),
        ],
    },
    {
        "systeme": "ophtalmologique_orl",
        "parent_id": "r_tete_et_cou__oreille_et_equilibre__fonctionnel",
        "slug": "vertiges_meniere",
        "nom": "Maladie de Ménière et vertiges périphériques",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse d'ORL (SSORL).",
        "bulle": {
            "def": "La maladie de Ménière associe des crises de vertige rotatoire, des acouphènes et une hypoacousie fluctuante par hydrops endolymphatique.",
            "pourquoi": "Elle se range en « Fonctionnel » sur l'oreille interne.",
            "confusion": "Toujours appliquer le protocole HINTS devant un syndrome vestibulaire aigu pour ne jamais manquer un AVC du tronc ou du cervelet.",
            "retenir": "La bétahistine prévient les crises de Ménière, tandis que le VPPB se traite par manœuvres libératoires."
        },
        "axes_fonc": [
            ("reduire_crises_vestibulaires", "Réduire la fréquence des crises vestibulaires", "Cet axe améliore la microcirculation labyrinthique.", [
                ("analogues_histamine", "Analogues histaminergiques vestibulaires", "Cette classe s'administre au long cours dans la maladie de Ménière.", "Récepteurs H1/H3 labyrinthiques", ["betahistine"]),
            ]),
        ],
    },

    # 12. GYNÉCO-OBSTÉTRICAL
    {
        "systeme": "gyneco_obstetrical",
        "parent_id": "r_pelvis__ovaires_et_trompes__fonctionnel",
        "slug": "contraception",
        "nom": "Contraception hormonale",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse de Gynécologie et d'Obstétrique (SSGO).",
        "bulle": {
            "def": "La contraception hormonale combinée bloque l'ovulation de façon réversible chez la femme sans facteur de risque vasculaire.",
            "pourquoi": "Elle se range en « Fonctionnel » sur l'axe ovarien.",
            "confusion": "La présence d'une migraine avec aura ou d'un antécédent thromboembolique impose une contraception sans œstrogène.",
            "retenir": "Une pilule combinée de 2e génération au lévonorgestrel minimise le risque de thrombose veineuse."
        },
        "axes_fonc": [
            ("bloquer_ovulation", "Bloquer l'ovulation en sécurité", "Cet axe inhibe le pic de LH avec le profil thromboembolique le plus sûr.", [
                ("oestroprogestatifs_2g", "Œstroprogestatifs de 2e génération", "Cette classe associe éthinylestradiol et lévonorgestrel en 1re intention.", "Axe hypothalamo-hypophyso-ovarien", ["levonorgestrel_ethinylestradiol"]),
            ]),
        ],
    },
    {
        "systeme": "gyneco_obstetrical",
        "parent_id": "r_pelvis__grossesse_foetus_et_placenta__vasculaire",
        "slug": "preeclampsie_hpp",
        "nom": "Prééclampsie et hémorragie du post-partum",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse de Gynécologie et d'Obstétrique (SSGO) et CHUV/HUG.",
        "bulle": {
            "def": "La prééclampsie associe HTA gravidique et atteinte d'organe maternel ou placentaire ; l'HPP complique la délivrance surtout par atonie utérine.",
            "pourquoi": "Ces urgences obstétricales se rangent en « Vasculaire » par dysfonction endothéliale placentaire ou saignement aigu.",
            "confusion": "Le sulfate de magnésium prévient l'éclampsie mais ne dispense pas d'un antihypertenseur adapté comme le labétalol.",
            "retenir": "Labétalol (HTA), sulfate de magnésium (prévention éclampsie) et oxytocine (prévention/traitement HPP) forment le trio obstétrical suisse."
        },
        "axes_fonc": [
            ("controler_hta_gravidique", "Contrôler l'HTA gravidique et prévenir l'éclampsie", "Cet axe protège la mère contre l'AVC et les convulsions tout en préservant le fœtus.", [
                ("antihypertenseurs_grossesse", "Alpha-bêtabloquants compatibles grossesse", "Cette classe remplace les IEC/sartans tératogènes pendant la grossesse.", "Récepteurs alpha-1 et bêta", ["labetalol"]),
                ("anticonvulsivants_obst", "Sels de magnésium intraveineux", "Cette classe prévient et traite l'éclampsie sous surveillance des réflexes et de la diurèse.", "Récepteurs NMDA et jonction neuromusculaire", ["sulfate_magnesium"]),
            ]),
            ("assurer_retraction_uterine", "Assurer la rétraction utérine (HPP)", "Cet axe prévient et traite l'atonie utérine après l'accouchement.", [
                ("uterotoniques", "Utérotoniques (oxytocine)", "Cette classe s'administre en perfusion lente pour éviter l'hypotension.", "Récepteurs myométriaux de l'oxytocine", ["oxytocine"]),
            ]),
        ],
    },
    {
        "systeme": "gyneco_obstetrical",
        "parent_id": "r_pelvis__vagin_et_vulve__infectieux",
        "slug": "candidose_vulvovaginale",
        "nom": "Candidose vulvovaginale",
        "source_ch": "Posologies : AIPS Swissmedic (export officiel Refdata/SIMIS). Stratégie : Société Suisse de Gynécologie et d'Obstétrique (SSGO).",
        "bulle": {
            "def": "La candidose vulvovaginale provoque prurit vulvaire intense, brûlures et leucorrhées blanchâtres caillebotées dues à Candida albicans.",
            "pourquoi": "Elle se range en « Infectieux » par prolifération fongique muqueuse.",
            "confusion": "Une vaginose bactérienne ou une trichomonase ne répondent pas aux antifongiques azolés.",
            "retenir": "Le clotrimazole vaginal en dose unique ou sur 3 jours est efficace et sûr même pendant la grossesse."
        },
        "axes_fonc": [
            ("eradiquer_candida", "Éradiquer Candida localement", "Cet axe soulage rapidement le prurit et stérilise la muqueuse vaginale.", [
                ("azoles_vaginaux", "Antifongiques imidazolés vaginaux", "Cette classe s'emploie en 1re intention y compris chez la femme enceinte.", "Ergostérol membranaire fongique", ["clotrimazole_vaginal"]),
            ]),
        ],
    },

    # 13. PÉDIATRIQUE
    {
        "systeme": "pediatrique",
        "parent_id": "r_tete_et_cou__pharynx_et_larynx__infectieux",
        "slug": "faux_croup_oma_ped",
        "nom": "Faux-croup, OMA et fièvre pédiatrique",
        "source_ch": "Posologies : AIPS Swissmedic et SwissPedDose (OFSP). Stratégie : Pédiatrie Suisse et urgences pédiatriques HUG/CHUV/Kispi.",
        "bulle": {
            "def": "Les infections ORL aiguës de l'enfant incluent le faux-croup (toux aboyante et stridor inspiratoire) et l'otite moyenne aiguë fébrile.",
            "pourquoi": "Elles se rangent en « Infectieux » parce qu'elles sont déclenchées par des virus respiratoires ou des bactéries ORL.",
            "confusion": "Un stridor avec hypersalivation et état toxique évoque une épiglottite ou un corps étranger et impose une sécurisation immédiate des voies aériennes.",
            "retenir": "Toutes les posologies pédiatriques se calculent en mg/kg selon SwissPedDose : dexaméthasone unique pour le faux-croup, amoxicilline si OMA indiquée, paracétamol pour le confort."
        },
        "axes_fonc": [
            ("lever_oedeme_larynge", "Résorber l'œdème sous-glottique (faux-croup)", "Cet axe réduit le stridor et évite le recours aux urgences.", [
                ("corticoides_ped", "Glucocorticoïdes oraux en dose unique", "Cette classe agit en quelques heures sur toute la durée de l'épisode.", "Récepteurs glucocorticoïdes laryngés", ["dexamethasone_ped"]),
            ]),
            ("traiter_infection_et_confort", "Traiter l'infection bactérienne et assurer le confort", "Cet axe applique strictement les doses au poids SwissPedDose.", [
                ("penicillines_ped", "Aminopénicillines pédiatriques", "Cette classe reste la première ligne des OMA nécessitant un antibiotique.", "Paroi bactérienne (pneumocoque)", ["amoxicilline_ped"]),
                ("antipyretiques_ped", "Antalgiques et antipyrétiques pédiatriques", "Cette classe privilégie le paracétamol et interdit l'ibuprofène en cas de varicelle ou déshydratation.", "Voies nociceptives et COX", ["paracetamol_ped", "ibuprofene_ped"]),
            ]),
        ],
    },
    {
        "systeme": "pediatrique",
        "parent_id": "r_abdomen__intestin_grele__infectieux",
        "slug": "gastroenterite_ped",
        "nom": "Gastro-entérite aiguë et déshydratation pédiatrique",
        "source_ch": "Posologies : AIPS Swissmedic et SwissPedDose (OFSP). Stratégie : Pédiatrie Suisse et HUG/CHUV.",
        "bulle": {
            "def": "La gastro-entérite virale du nourrisson et de l'enfant expose rapidement à une déshydratation aiguë évaluée par la perte de poids.",
            "pourquoi": "Elle se range en « Infectieux » sur l'intestin grêle.",
            "confusion": "Des vomissements bilieux verts évoquent une occlusion chirurgicale (invagination, volvulus) et non une gastro-entérite.",
            "retenir": "Les sels de réhydratation orale (SRO) en petites gorgées répétées suffisent dans plus de 90 % des déshydratations légères à modérées."
        },
        "axes_fonc": [
            ("rehydrater_enfant", "Réhydrater par voie orale", "Cet axe corrige les pertes hydriques et sodées grâce au cotransport SGLT1.", [
                ("sro", "Sels de réhydratation orale (SRO)", "Cette classe est la pierre angulaire de la prise en charge pédiatrique.", "Cotransporteur SGLT1 entérocytaire", ["sels_rehydratation_orale"]),
            ]),
        ],
    },
    {
        "systeme": "pediatrique",
        "parent_id": "r_tete_et_cou__encephale__fonctionnel",
        "slug": "convulsions_febriles_ped",
        "nom": "Convulsions fébriles de l'enfant",
        "source_ch": "Posologies : AIPS Swissmedic et SwissPedDose (OFSP). Stratégie : Pédiatrie Suisse et Neuropédiatrie CHUV/HUG.",
        "bulle": {
            "def": "Les convulsions fébriles surviennent chez l'enfant de 6 mois à 5 ans lors d'une montée thermique sans infection du système nerveux central.",
            "pourquoi": "Elles se rangent en « Fonctionnel » parce que l'abaissement transitoire du seuil épileptogène dépend de la maturation cérébrale.",
            "confusion": "Une crise focale, prolongée (> 15 min) ou avec raideur méningée impose d'exclure une méningite bactérienne.",
            "retenir": "Si la crise dépasse 5 minutes, le midazolam buccal (Buccolam®) l'interrompt rapidement et en sécurité."
        },
        "axes_fonc": [
            ("interrompre_crise_ped", "Interrompre une crise prolongée (> 5 min)", "Cet axe stoppe la convulsion par voie muqueuse jugale sans accès veineux.", [
                ("benzo_buccales_ped", "Benzodiazépines buccales pédiatriques", "Cette classe remplace le diazépam rectal en Suisse grâce à sa rapidité.", "Récepteurs GABA-A", ["midazolam_buccal"]),
            ]),
        ],
    },
]
