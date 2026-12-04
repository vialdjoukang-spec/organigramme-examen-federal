#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
engine_cs_4workers_api.py — Usine CS 4 Agents Parallèles (100% API GEMINI_API_KEY)
- Rédacteur : gemini-4-hydrogen (thinking=high)
- 2x Audits Agressifs Indépendants : gemini-4-neon (thinking=high)
- Contrôle 0-token déterministe + sauvegarde atomique thread-safe dans data/stations_master.json
Cible : CS-19..CS-30 (12 stations Head-to-Toe à très haut rendement statistique suisse).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import sys
import threading
import time
import traceback
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ENGINE_DIR = Path(__file__).resolve().parent
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))
from audit_cs_conformity import check_station_conformity  # noqa: E402

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
STATIONS_PATH = DATA_DIR / "stations_master.json"
AUDITS_PATH = DATA_DIR / "audits_multi_agressif.jsonl"
LOG_FILE = DATA_DIR / "logs_cs_4workers_api.log"

API_BASE = "https://generativelanguage.googleapis.com/v1beta"
WRITER = "gemini-4-hydrogen"
AUDITOR = "gemini-4-neon"
LOCK = threading.RLock()

BATCH_TARGETS = [
    ("CS-19", 19, "Neurologie / Ophtalmologie", "SSP S7.5 / F1.10", "Artérite à cellules géantes (Horton) avec amaurose fugace — corticothérapie IV immédiate AVANT biopsie, prévention cécité bilatérale"),
    ("CS-20", 20, "Cardiologie / Urgences", "SSP G5 / S2.4", "Tachycardie ventriculaire / Brugada ou SCA NSTEMI masqué chez patient diabétique (dyspnée isolée, équivalent angineux, score HEART)"),
    ("CS-21", 21, "Pneumologie / Médecine interne", "SSP S2.1 / S2.2", "Pneumothorax spontané primaire vs sous tension — auscultation/tympanisme, ponction de décompression immédiate si instable, conduite POCUS"),
    ("CS-22", 22, "Chirurgie viscérale / Urgences", "SSP S3.1", "Ischémie mésentérique aiguë sur fibrillation auriculaire non anticoagulée — discordance douleur atroce / abdomen souple, angio-CT immédiat"),
    ("CS-23", 23, "Endocrinologie / Urgences", "SSP F2.4 / S9.1", "Acidocétose diabétique inaugurale (ou euglycémique sous SGLT2i) — remplissage NaCl 0,9 %, kaliémie avant insuline IV, protocole KSS/HUG"),
    ("CS-24", 24, "Néphrologie / Médecine interne", "SSP F2.12 / F2.8", "Insuffisance rénale aiguë pré-rénale vs post-rénale / glomérulonéphrite rapidement progressive — globe, bandelette, arrêt néphrotoxiques"),
    ("CS-25", 25, "Gynécologie-Obstétrique", "SSP S4.1 / O1.4", "Grossesse extra-utérine rompue chez femme jeune (syncope + douleur fosse iliaque) — test grossesse urinaire immédiat, écho POCUS, laparoscopie"),
    ("CS-26", 26, "Pédiatrie / ORL Urgences", "SSP O2.3 / S2.2", "Laryngite aiguë sous-glottique (Faux croup) vs épiglottite à Haemophilus — score Westley, dexaméthasone PO 0,6 mg/kg, adrénaline nébulisée"),
    ("CS-27", 27, "Orthopédie / Rhumatologie", "SSP S8.3", "Monoarthrite aiguë fébrile du genou (arthrite septique à S. aureus vs goutte/chondrocalcinose) — ponction articulaire AVANT ATB IV, drainage"),
    ("CS-28", 28, "ORL / Neurologie", "SSP S1.6 / S7.3", "Vertige aigu continu (névrite vestibulaire vs AVC cérébelleux) — exécution et verbalisation exacte du test HINTS+ au lit du patient"),
    ("CS-29", 29, "Infectiologie / Dermatologie", "SSP G4 / S1.9", "Fasciite nécrosante précoce sur plaie minime (douleur disproportionnée, LRINEC, instabilité) — débridement chirurgical < 6 h + pipéracilline-tazobactam + clindamycine"),
    ("CS-30", 30, "Gériatrie / Droit Médical CH", "SSP O3.2 / O7.10", "Chutes répétées du sujet âgé avec polymédication & aptitude à la conduite (LCR 15d) + évaluation capacité de discernement / directives anticipées"),
    ("CS-31", 31, "Hématologie / Oncologie Urgences", "SSP G4 / F2.16", "Neutropénie fébrile post-chimiothérapie (T° 38,6 °C, PNN < 0,5 G/L) — hémocultures puis antibiothérapie IV large spectre < 60 min (céfépime/pipéracilline-tazo), jamais de toucher rectal"),
    ("CS-32", 32, "Ophtalmologie d'urgence", "SSP S1.3", "Glaucome aigu par fermeture de l'angle vs décollement de rétine — œil rouge douloureux, semi-mydriase aréactive, nausées, tonus oculaire en bille de bois, acétazolamide IV + avis ophtalmo"),
    ("CS-33", 33, "Dermatologie / Allergologie", "SSP O7.22 / S1.9", "Syndrome DRESS / Stevens-Johnson sous antiépileptique ou allopurinol vs anaphylaxie — signe de Nikolsky, atteinte muqueuse, arrêt immédiat imputable + corticothérapie / transfert brûlés"),
    ("CS-34", 34, "Cardiologie d'urgence", "SSP S2.1 / S2.4", "Décompensation cardiaque aiguë (OAP cardiogénique) sur fibrillation auriculaire rapide — VNI/CPAP, dérivés nitrés IV, furosémide IV, contrôle fréquence sans bêtabloquant IV brutal"),
    ("CS-35", 35, "Pneumologie / Soins continus", "SSP S2.2 / S2.1", "Exacerbation sévère de BPCO avec acidose respiratoire hypercapnique (pH 7,26, PaCO2 8,8 kPa) — O2 titré cible SpO2 88–92 %, VNI précoce, bronchodilatateurs, prednisone"),
    ("CS-36", 36, "Gastroentérologie / Hépatologie", "SSP S3.7", "Hémorragie digestive haute sur rupture de varices œsophagiennes chez cirrhotique — 2 VVP, terlipressine/octréotide + ceftriaxone IV prophylactique, gastroscopie < 12 h, cible Hb 70–80 g/L"),
    ("CS-37", 37, "Neurologie / Infectiologie", "SSP G4 / S7.1", "Méningite bactérienne aiguë de l'adulte (raideur de nuque, purpura/confusion) — hémocultures + dexaméthasone IV + ceftriaxone IV AVANT PL ou CT si signe d'engagement"),
    ("CS-38", 38, "Pédiatrie d'urgence", "SSP O2.4 / S2.2", "Bronchiolite aiguë du nourrisson (< 3 mois) vs déshydratation aiguë sévère — signes de lutte, apnées, hydratation/aspiration nasopharyngée, Smarter Medicine (pas de corticoïdes/ATB inutiles)"),
    ("CS-39", 39, "Gynécologie-Obstétrique", "SSP O1.5 / S4.1", "Hémorragie du post-partum précoce (atonie utérine) ou torsion d'annexe aiguë — massage utérin, ocytocine IV, acide tranexamique < 3 h, révision utérine / écho Doppler urgence"),
    ("CS-40", 40, "Orthopédie / Traumatologie", "SSP S8.4", "Syndrome des loges aigu après fracture tibiale plâtrée — douleur disproportionnée aux opiacés malgré antalgie, tension loge, paresthésies, ouverture plâtre + fasciotomie < 6 h"),
    ("CS-41", 41, "Psychiatrie d'urgence / Droit CH", "SSP S9.5 / O7.24", "Épisode maniaque aigu avec agitation, achats inconsidérés et mise en danger — alliance désamorçage, exclusion toxique/thyroïdienne, PAFA médical art. 426 CC et droits de recours"),
    ("CS-42", 42, "Médecine Tropicale / Cabinet", "SSP O7.1 / G4", "Fièvre au retour de zone d'endémie palustre (< 3 mois) — frottis sanguin + goutte épaisse EN URGENCE (< 2 h) + artésunate IV si paludisme grave à P. falciparum"),
    ("CS-43", 43, "Chirurgie viscérale / Urgences", "SSP S3.1 / S3.7", "Péritonite généralisée sur perforation d'ulcère gastro-duodénal (douleur en coup de poignard, contracture ventre de bois, pneumopéritoine) — VVP, IPP IV, SNG, chirurgie urgente"),
    ("CS-44", 44, "Gastroentérologie / Chirurgie", "SSP S3.1 / S3.9", "Pancréatite aiguë biliaire (lipase > 3× N, score BISAP/gravité, douleur transfixiante) — remplissage Ringer Lactate ciblé, antalgie, Smarter Medicine (0 ATB prophylactique)"),
    ("CS-45", 45, "Hépato-biliaire / Infectiologie", "SSP S3.9 / G4", "Angiocholite aiguë lithiasique (triade de Charcot + choc/confusion Reynolds) — hémocultures, pipéracilline-tazobactam IV, désobstruction biliaire CPRE < 24 h"),
    ("CS-46", 46, "Chirurgie / Urgences", "SSP S3.1 / S3.5", "Occlusion intestinale aiguë du grêle sur bride ou volvulus sigmoïdien (arrêt matières/gaz, niveaux hydro-aériques, ischémie) — SNG aspiration, CT injecté, avis chirurgical"),
    ("CS-47", 47, "Neurologie / Réanimation", "SSP S7.6", "État de mal épileptique convulsif généralisé (> 5 min) — libération VA/O2, lorazépam IV 4 mg (ou midazolam IM) puis lévétiracétam 60 mg/kg, glycémie capillaire"),
    ("CS-48", 48, "Neurologie / Médecine interne", "SSP S7.2 / F1.1", "Syndrome de Guillain-Barré post-infectieux (paraparésie ascendante, aréflexie, atteinte bulbaire/CVF) — monitorage capacité vitale forcée, IgIV/plasmaphérèse, PL dissociation albumino-cytologique"),
    ("CS-49", 49, "Neurologie / Urgences", "SSP S7.2 / S2.2", "Crise myasthénique aiguë vs crise cholinergique (dyspnée, dysphagie, ptosis fluctuant) — test comptage à voix haute/CVF, intubation précoce, IgIV, arrêt néphrotoxiques/curares"),
    ("CS-50", 50, "Médecine interne / Néphrologie", "SSP F2.5", "Hyperkaliémie sévère menaçante (K+ 7,1 mmol/l, ondes T pointues, QRS élargis) — gluconate de calcium IV immédiat, insuline-glucose, bêta-2 nébulisés, dialyse/résine"),
    ("CS-51", 51, "Médecine interne / Endocrinologie", "SSP F2.6 / S7.4", "Hyponatrémie sévère symptomatique aiguë (Na+ 114 mmol/l, confusion/convulsions, SIADH) — bolus NaCl 3 % 100-150 mL IV, plafond strict <= 8-10 mmol/l/24 h (prévention myélinolyse)"),
    ("CS-52", 52, "Endocrinologie / Soins intensifs", "SSP F2.14 / G5", "Crise aiguë thyréotoxique (Thyroid Storm, score Burch-Wartofsky >= 45) — propranolol, carbimazole/PTU forte dose, lugol 1 h après ATD, hydrocortisone IV"),
    ("CS-53", 53, "Endocrinologie / Urgences", "SSP G5 / S3.1", "Insuffisance surrénalienne aiguë (Addison décompensé sur infection, choc, hyponatrémie, hyperkaliémie, mélanodermie) — hydrocortisone 100 mg IV immédiate + NaCl 0,9 % SANS attendre le cortisol"),
    ("CS-54", 54, "Allergologie / Urgences", "SSP G5 / S1.9", "Choc anaphylactique grade III (stridor, bronchospasme, hypotension après piqûre/médicament) — adrénaline IM 0,3-0,5 mg face antéro-externe cuisse immédiate, remplissage, surveillance >= 6-24 h"),
    ("CS-55", 55, "Angiologie / Chirurgie vasculaire", "SSP S8.5", "Ischémie aiguë du membre inférieur sur embolie artérielle (6 P : Pain, Pallor, Pulselessness, Paresthesia, Paralysis, Poikilothermia) — héparine IV immédiate, revascularisation < 6 h"),
    ("CS-56", 56, "Angiologie / Médecine de famille", "SSP S8.5", "Thrombose veineuse profonde proximale (jambe enflée, score de Wells, D-dimères vs écho-Doppler compression) — anticoagulation directe (DOAC) selon Compendium CH, recherche néoplasie/EP"),
    ("CS-57", 57, "Infectiologie / Cardiologie", "SSP G4 / F1.3", "Endocardite infectieuse subaiguë (fièvre prolongée + souffle nouveau + hémorragies unguéales) — 3 paires d'hémocultures AVANT ATB, ETO, critères Duke-ISCVID 2023"),
    ("CS-58", 58, "Pneumologie / Santé publique CH", "SSP S2.3 / O7.24", "Tuberculose pulmonaire bacillifère (toux chronique, sueurs nocturnes, caverne apex) — isolement aérosol immédiat (masque FFP2), 3 crachats BAAR/PCR, quadrithérapie RHZE, déclaration OFSP"),
    ("CS-59", 59, "Toxicologie / Psychiatrie", "SSP O7.26 / S9.3", "Intoxication aiguë polymédicamenteuse (paracétamol > 150 mg/kg + benzodiazépines) — heure exacte d'ingestion, nomogramme Rumack-Matthew à H4, N-acétylcystéine IV, Tox Info 145"),
    ("CS-60", 60, "Oncologie / Communication SPIKES", "SSP O5.2 / O7.10", "Annonce d'un carcinome bronchique métastatique (protocole SPIKES-CH, gestion émotionnelle, directives anticipées, soutien psychosocial & équipe palliative)"),
    ("CS-61", 61, "Rhumatologie / Auto-immunité", "SSP S8.3 / G3", "Polyarthrite rhumatoïde débutante vs arthropathie microcristalline — dérouillage matinal > 30 min, squeeze test MCP/MTP, anti-CCP/FR, méthotrexate + acide folique"),
    ("CS-62", 62, "Rhumatologie / Urgences rachidiennes", "SSP S8.2 / G3", "Spondylodiscite infectieuse vs myélome multiple sur lombalgie inflammatoire nocturne fébrile — IRM rachis entière urgente, hémocultures, 0 AINS/corticoïdes avant biopsie"),
    ("CS-63", 63, "Néphrologie / Médecine interne", "SSP F2.24 / S5.4", "Syndrome néphrotique pur vs impur (œdèmes diffus, protéinurie > 3,5 g/24 h, hypoalbuminémie < 30 g/l) — risque thromboembolique/infectieux, biopsie rénale, IEC + diurétiques"),
    ("CS-64", 64, "Urologie / Andrologie Urgences", "SSP S5.6", "Torsion du cordon spermatique chez adolescent (douleur scrotale brutale, testicule ascensionné, réflexe crémastérien aboli, signe de Prehn négatif) — détorsion chirurgicale < 6 h SANS attendre l'écho"),
    ("CS-65", 65, "Urologie / Gériatrie", "SSP S5.3", "Rétention aiguë d'urine sur hyperplasie bénigne de prostate ou globe médicamenteux — sondage évacuateur doux, prévention syndrome de levée d'obstacle, alpha-bloquant tamsulosine"),
    ("CS-66", 66, "Gastroentérologie / MICI", "SSP S3.2 / S3.3", "Poussée sévère de recto-colite hémorragique / maladie de Crohn (Truelove-Witts, > 6 selles sanglantes/j, CRP/tachycardie) — CT exclure mégacôlon toxique, corticothérapie IV + prophylaxie TVP"),
    ("CS-67", 67, "Gastroentérologie / Hépatologie", "SSP F2.19 / S3.8", "Encéphalopathie hépatique aiguë sur cirrhose décompensée (astérixis/flapping tremor, inversion rythme veille-sommeil) — recherche déclencheur PBS/hémorragie/constipation, lactulose + rifaximine"),
    ("CS-68", 68, "Hématologie / Urgences", "SSP F2.25 / G5", "Purpura thrombopénique thrombotique (PTT) vs PTI sévère (pentade fièvre, anémie hémolytique schizocytes, thrombopénie, atteinte neuro/rénale) — échanges plasmatiques en extrême urgence, JAMAS de plaquettes"),
    ("CS-69", 69, "Hématologie / Angiologie", "SSP F2.22 / S8.5", "Syndrome d'hyperviscosité / polyglobulie de Vaquez (JAK2 V617F, érythromélalgie, prurit aquagénique) vs myélome — saignées, aspirine 100 mg, avis hémato"),
    ("CS-70", 70, "Cardiologie / Électrophysiologie", "SSP S2.4 / G5", "Bloc auriculo-ventriculaire complet (BAV III°) avec bradycardie symptomatique à 32/min / syncope Adams-Stokes — atropine IV, pacing externe transcutané, pacemaker définitif"),
    ("CS-71", 71, "Cardiologie / Urgences", "SSP S2.1 / S2.4", "Tamponnade cardiaque post-péricardite ou néoplasique (triade de Beck : hypotension, turgescence jugulaire, bruits assourdis + pouls paradoxal) — échocardiographie POCUS + péricardiocentèse urgente"),
    ("CS-72", 72, "Pneumologie / Allergologie", "SSP S2.2 / G5", "Asthme aigu grave (silence auscultatoire, incapacité à parler, PaCO2 normale ou élevée) — O2, salbutamol + ipratropium continus, corticoïdes systémiques, sulfate de magnésium IV"),
    ("CS-73", 73, "Pneumologie / Oncologie", "SSP S2.3 / F2.18", "Épanchement pleural malin ou syndrome cave supérieur inaugural chez fumeur (œdème en pèlerine, circulation collatérale) — CT thoracique injecté, corticoïdes/stent cave, biopsie diagnostique"),
    ("CS-74", 74, "Endocrinologie / Urgences", "SSP G5 / F2.4", "Hypoglycémie sévère iatrogène sous sulfonylurée ou insuline chez sujet âgé/insuffisant rénal — glucose IV G40%/glucagon IM, surveillance prolongée >= 24–48 h (récidive glibenclamide)"),
    ("CS-75", 75, "Endocrinologie / Métabolisme", "SSP F2.7", "Hypercalcémie maligne symptomatique sévère (> 3,5 mmol/l : confusion, polyurie, QTc court) — hyperhydratation NaCl 0,9 % massive, calcitonine SC, bisphosphonate IV (zolédronate) après fonction rénale"),
    ("CS-76", 76, "Neurologie / Cabinet", "SSP S7.4 / S7.3", "Hémorragie sous-arachnoïdienne sur rupture d'anévrisme (céphalée en coup de tonnerre maximale en < 1 min) — CT cérébral natif < 6 h (ou PL xanthochromie/spectrophotométrie > 6 h), nimodipine, neurochirurgie"),
    ("CS-77", 77, "Neurologie / Gériatrie", "SSP S7.4 / O3.2", "Hématome sous-dural chronique après chute mineure sous anticoagulation — céphalées fluctuantes, confusion, parésie progressive, CT natif, réversion AC + trépanation"),
    ("CS-78", 78, "ORL / Urgences", "SSP S1.5", "Épistaxis postérieure incoercible chez patient hypertendu sous anticoagulant — compression, méchage antérieur puis sonde à double ballonnet, contrôle PA/INR, avis ORL"),
    ("CS-79", 79, "ORL / Stomatologie", "SSP S1.4", "Phlegmon péri-amygdalien unilatéral (trismus, voix de patate chaude, déviation luette) vs angine simple — ponction/drainage ORL, co-amoxicilline IV, corticothérapie courte"),
    ("CS-80", 80, "Ophtalmologie / Neurologie", "SSP S1.3", "Occlusion de l'artère centrale de la rétine (OACR : cécité monoculaire brutale indolore, déficit pupillaire afférent relatif, tache rouge cerise) — urgence AVC-œil (< 4h30), bilan carotide/Horton"),
    ("CS-81", 81, "Ophtalmologie / Cabinet", "SSP S1.3", "Kératite herpétique dendritique vs kératite sous lentilles de contact à Pseudomonas — test à la fluorescéine, JAMAIS de collyre corticoïde à l'aveugle, valaciclovir/tobramycine + avis ophtalmo"),
    ("CS-82", 82, "Dermatologie / Oncologie", "SSP S1.9", "Mélanome suspect (règle ABCDE + « vilain petit canard ») vs carcinome basocellulaire — dermatoscopie, exérèse-biopsie complète avec marge 2 mm, annonce et prévention UV"),
    ("CS-83", 83, "Dermatologie / Pédiatrie", "SSP S1.9 / O2.3", "Éruption fébrile avec suspicion de maladie de Kawasaki (fièvre >= 5 j, conjonctivite bilatérale non purulente, lèvres framboisées, exanthème) — échocardiographie coronaires, IgIV 2 g/kg + aspirine"),
    ("CS-84", 84, "Pédiatrie / Chirurgie", "SSP O2.4 / S3.5", "Sténose hypertrophique du pylore vs invagination intestinale aiguë du nourrisson (vomissements en jet non bilieux / cris paroxystiques + gelée de groseille) — US abdominal, rééquilibration alcalose hypochlorémique"),
    ("CS-85", 85, "Pédiatrie / Prévention CH", "SSP O2.12 / O6.3", "Suspicion de maltraitance infantile / syndrome du bébé secoué (hématomes d'âges différents, discordance mécanisme, fond d'œil) — protection immédiate hospitalisation, signalement APEA / Groupe protection enfance CH"),
    ("CS-86", 86, "Gynécologie / IST", "SSP O4.5 / O7.12", "Salpingite aiguë (PID) vs appendicite chez jeune femme (douleur hypogastrique, mobilisation utérine douloureuse, pertes) — bêta-hCG, PCR Chlamydia/Gonocoque, ceftriaxone IM + doxycycline + métronidazole, partenaire"),
    ("CS-87", 87, "Gynécologie / Contraception", "SSP O4.5 / S8.5", "Demande de contraception d'urgence / contraception combinée avec contre-indication absolue (migraine avec aura ou thrombophilie) — critères OMS/SSGO, lévonorgestrel/ulipristal/DIU cuivre"),
    ("CS-88", 88, "Psychiatrie / Addictologie", "SSP S9.8 / O6.9", "Syndrome sérotoninergique vs syndrome malin des neuroleptiques (clonus oculaire/rotulien, hyperréflexie, rigidité en tuyau de plomb, CK élevées) — arrêt agent causal, cyproheptadine vs dantrolène/bromocriptine"),
    ("CS-89", 89, "Psychiatrie / Urgences Droit CH", "SSP S9.3 / O7.11", "Refus de soins vitaux par patient dépressif sévère ou délirant vs patient capable de discernement (art. 377–379 CC / art. 16 CC) — évaluation formelle des 4 critères de discernement d'Applebaum + PAFA/représentant thérapeutique"),
    ("CS-90", 90, "Médecine du Travail / Assurances CH", "SSP O7.2 / O7.17", "Burnout sévère avec lombalgie chronique et conflit employeur (art. 321 CP secret médical, certificat incapacité de travail sans diagnostic, coordination LAA vs LAMal vs AI détection précoce)"),
]


def log(msg: str) -> None:
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    with LOCK:
        print(line, flush=True)
        with LOG_FILE.open("a", encoding="utf-8") as f:
            f.write(line + "\n")


def call_api(api_key: str, model: str, sys_p: str, usr_p: str, thinking: str = "high") -> dict:
    url = f"{API_BASE}/models/{urllib.parse.quote(model)}:generateContent?key={urllib.parse.quote(api_key)}"
    payload = {
        "systemInstruction": {"parts": [{"text": sys_p}]},
        "contents": [{"role": "user", "parts": [{"text": usr_p}]}],
        "generationConfig": {
            "temperature": 0.25,
            "maxOutputTokens": 65536,
            "responseMimeType": "application/json",
            "thinkingConfig": {"thinkingLevel": thinking},
        },
    }
    raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    last_err = None
    for attempt in range(1, 4):
        req = urllib.request.Request(url, data=raw, headers={"Content-Type": "application/json; charset=utf-8"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            txt = "".join(p.get("text", "") for p in ((body.get("candidates") or [{}])[0].get("content") or {}).get("parts", []) if not p.get("thought"))
            txt = re.sub(r"^```(?:json)?\s*|\s*```$", "", txt.strip())
            parsed = json.loads(txt)
            if isinstance(parsed, list) and parsed and isinstance(parsed[0], dict):
                return parsed[0]
            if not isinstance(parsed, dict):
                raise ValueError(f"Type JSON inattendu: {type(parsed).__name__}")
            return parsed
        except Exception as e:
            last_err = e
            wait = min(20, 4 * attempt)
            log(f"  [retry {attempt}/3 {model}] {type(e).__name__}: {e} -> sleep {wait}s")
            time.sleep(wait)
    raise RuntimeError(f"{model} echec: {last_err}")


def check_0token(st: dict, sid: str) -> list[str]:
    errs = []
    for k in ("id", "numero", "titre", "specialite", "ssp_code", "ssp_titre", "type_station",
              "duree_lecture_sec", "duree_station_sec", "consigne_candidat",
              "script_patient_standardise", "constantes_et_status_examinateur",
              "grille_evaluation_officielle", "synthese_et_perles_suisses"):
        if k not in st:
            errs.append(f"Cle manquante: {k}")
    if st.get("id") != sid:
        errs.append(f"id != {sid}")
    srcs = (st.get("synthese_et_perles_suisses") or {}).get("sources_suisses") or []
    if len(srcs) < 3:
        errs.append(f"Sourcage < 3 ({len(srcs)})")
    rf = (st.get("grille_evaluation_officielle") or {}).get("red_flags_eliminatoires") or []
    if len(rf) < 3:
        errs.append(f"Red flags < 3 ({len(rf)})")
    errs.extend(check_station_conformity(st, sid))
    return errs


def process_station(worker_idx: int, api_key: str, template: str, item: tuple[str, int, str, str, str], staging_dir: Path | None = None) -> str:
    sid, num, spec, ssp, brief = item
    try:
        log(f"[CS-Agent-{worker_idx}] 1. WRITER {WRITER} -> {sid} ({spec})")
        st = call_api(
            api_key, WRITER,
            "Tu es Professeur IML Suisse rédigeant des stations ECOS difficiles adaptées au Dr Vial (médecin étranger, 3 ans de psychiatrie CH).",
            f"""Produis une station ECOS JSON stricte complète :
- id="{sid}", numero={num}, specialite="{spec}", ssp_code="{ssp}"
- Sujet : {brief}
- Exigences : consigne_candidat 100 % ÉTANCHE (skill BLOQUANT official-and-cs-conformity-checker) -> consigne_candidat.contexte DOIT être un lieu de soins NEUTRE ('Service des urgences d''un hôpital cantonal', 'Cabinet médical de premier recours', 'Permanence médicale', 'Policlinique hospitalière générale') et ne doit JAMAIS mentionner la discipline/spécialité (ni cardiologie, chirurgie, gynécologie, psychiatrie, pédiatrie, neurologie, ORL, etc.) ni aucun mot du diagnostic ; piège de dérive chronomètre somatique intégré, >= 3 Red Flags éliminatoires, >= 3 sources suisses datées dans sources_suisses.
SCHÉMA EXACT :
{template}""",
            thinking="medium",
        )

        log(f"[CS-Agent-{worker_idx}] 2. AUDIT AGRESSIF #1 {AUDITOR} -> {sid}")
        a1 = call_api(
            api_key, AUDITOR,
            "Tu es Auditeur Médical Adversarial Suisse #1 (gemini-4-neon). Traque toute erreur médicale, unité SI, posologie Compendium CH, piège statistique ou manque de réalisme PS.",
            f"""Audite agressivement {sid}. Retourne UNIQUEMENT un JSON compact (NE recopie PAS la station) :
{{"verdict":"VERT"|"CORRIGE_VERT"|"ROUGE","failles":["faille precise + correction exacte a appliquer"]}}
STATION:\n{json.dumps(st, ensure_ascii=False)}""",
            thinking="low",
        )

        log(f"[CS-Agent-{worker_idx}] 3. AUDIT AGRESSIF #2 {AUDITOR} -> {sid}")
        a2 = call_api(
            api_key, AUDITOR,
            "Tu es Auditeur Psychométrique IML #2 (gemini-4-neon). Applique le skill BLOQUANT official-and-cs-conformity-checker : vérifie 0 fuite de diagnostic ET 0 fuite de discipline/spécialité dans consigne_candidat (contexte neutre obligatoire sans cardiologie/chirurgie/gynéco/psy/pédiatrie/neuro/ORL/etc.), chrono 2+13 min réaliste, >= 3 sources suisses datées exactes, >= 3 Red Flags.",
            f"""Deuxième audit agressif indépendant sur {sid}. Retourne UNIQUEMENT un JSON compact (NE recopie PAS la station) :
{{"verdict":"VERT"|"CORRIGE_VERT"|"ROUGE","failles":["faille IML/sourcage + correction exacte a appliquer"]}}
STATION:\n{json.dumps(st, ensure_ascii=False)}""",
            thinking="low",
        )

        f1 = a1.get("failles") if isinstance(a1.get("failles"), list) else []
        f2 = a2.get("failles") if isinstance(a2.get("failles"), list) else []
        all_failles = f1 + f2
        st_final = st
        if all_failles:
            log(f"[CS-Agent-{worker_idx}] 4. CORRECTION SYNTHESE {WRITER} ({len(all_failles)} failles) -> {sid}")
            st_final = call_api(
                api_key, WRITER,
                "Tu es Professeur IML Suisse. Applique 100 % des corrections exigées par les 2 auditeurs Neon sur cette station JSON sans perdre aucune clé.",
                f"""Corrige INTEGRALEMENT {sid} selon ces {len(all_failles)} exigences des 2 audits indépendants :\n{json.dumps(all_failles, ensure_ascii=False, indent=2)}\n\nSTATION COURANTE:\n{json.dumps(st, ensure_ascii=False)}""",
                thinking="medium",
            )

        st_final["id"] = sid
        st_final["numero"] = num
        conf_errs = check_station_conformity(st_final, sid)
        if conf_errs:
            log(f"[CS-Agent-{worker_idx}] 4b. ANTI-LEAK REPAIR {WRITER} ({len(conf_errs)} fuites) -> {sid}")
            repaired = call_api(
                api_key, WRITER,
                "Tu es Auditeur Zéro-Spoiler IML Suisse (skill BLOQUANT official-and-cs-conformity-checker). Retourne UNIQUEMENT l'objet JSON consigne_candidat {\"contexte\":...,\"donnees_initiales\":...,\"taches_exactes\":[...]} sans aucune discipline/spécialité ni mot-clé diagnostique tout en gardant le motif clinique initial.",
                f"""Réécris UNIQUEMENT consigne_candidat de {sid} (titre caché='{st_final.get('titre','')}', spécialité cachée='{st_final.get('specialite','')}') pour éliminer ces violations bloquantes :\n{json.dumps(conf_errs, ensure_ascii=False, indent=2)}\n\nCONSIGNE ACTUELLE:\n{json.dumps(st_final.get('consigne_candidat', {}), ensure_ascii=False)}""",
                thinking="low",
            )
            cc_new = repaired.get("consigne_candidat") if isinstance(repaired.get("consigne_candidat"), dict) else repaired
            if isinstance(cc_new, dict) and cc_new.get("contexte"):
                st_final["consigne_candidat"] = cc_new
            st_final["id"] = sid
            st_final["numero"] = num
        errs0 = check_0token(st_final, sid)
        v_final = "VERT" if (not all_failles and not errs0) else ("CORRIGE_VERT" if not errs0 else "ROUGE")

        rec = {
            "id": sid, "verdict_a1": a1.get("verdict"), "failles_a1": f1,
            "verdict_a2": v_final, "failles_a2": f2, "errs_0token": errs0,
        }
        with LOCK:
            audit_target = (staging_dir / "audits_staging.jsonl") if staging_dir else AUDITS_PATH
            with audit_target.open("a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            if not errs0 and v_final in ("VERT", "CORRIGE_VERT"):
                if staging_dir:
                    staging_dir.mkdir(parents=True, exist_ok=True)
                    out_p = staging_dir / f"{sid}.json"
                    tmp = out_p.with_suffix(".tmp")
                    tmp.write_text(json.dumps(st_final, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
                    tmp.replace(out_p)
                    cnt = len([p for p in staging_dir.glob("CS-*.json")])
                    log(f"[CS-Agent-{worker_idx}] [OK {v_final}] {sid} stage (A1:{len(f1)} + A2:{len(f2)} failles) -> staging={cnt}")
                    return "VERT"
                cur = json.loads(STATIONS_PATH.read_text(encoding="utf-8"))
                if sid not in {x["id"] for x in cur.get("stations", [])}:
                    cur["stations"].append(st_final)
                    cur["stations"].sort(key=lambda x: int(x.get("numero", 999)))
                    cur["meta"]["nb_stations"] = len(cur["stations"])
                    cur["meta"]["version"] = "3.1.0-extrem"
                    tmp = STATIONS_PATH.with_suffix(".tmp")
                    tmp.write_text(json.dumps(cur, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
                    tmp.replace(STATIONS_PATH)
                    log(f"[CS-Agent-{worker_idx}] [OK {v_final}] {sid} publie (A1:{len(f1)} + A2:{len(f2)} failles) -> total={len(cur['stations'])}")
                    return "VERT"
        log(f"[CS-Agent-{worker_idx}] [REJET] {sid}: verdict={v_final}, errs={errs0}")
        return "REJET"
    except Exception as exc:
        log(f"[CS-Agent-{worker_idx}] [ERREUR {sid}] {exc}\n{traceback.format_exc(limit=3)}")
        return "ERR"


def build_auto_targets(existing_stations: list[dict], batch_size: int, start_num: int = 0) -> list[tuple[str, int, str, str, str]]:
    atlas_path = DATA_DIR / "atlas_asm_index.json"
    atlas = json.loads(atlas_path.read_text(encoding="utf-8"))
    used_titles = {s.get("titre", "").strip().lower() for s in existing_stations}
    cur_max = max([int(s.get("numero", 0)) for s in existing_stations] + [0])
    skip_offset = max(0, start_num - 1 - cur_max) if start_num > 0 else 0
    max_num = max(cur_max, start_num - 1) if start_num > 0 else cur_max

    # Interleave across all 12 systems, prioritizing uncovered diagnostics & TOP STAT CH
    by_sys: dict[str, list[dict]] = {}
    for it in atlas.get("items", []):
        by_sys.setdefault(it.get("systeme", "autre"), []).append(it)
    for k, lst in by_sys.items():
        lst.sort(key=lambda x: (1 if x["titre"].strip().lower() in used_titles else 0, 0 if x.get("top_stat_ch") else 1))

    sys_keys = sorted(by_sys.keys())
    sys_labels = atlas.get("system_labels", {})
    chosen = []
    idx_ptr = {k: 0 for k in sys_keys}
    need_total = skip_offset + batch_size
    while len(chosen) < need_total:
        progressed = False
        for k in sys_keys:
            if idx_ptr[k] < len(by_sys[k]):
                chosen.append(by_sys[k][idx_ptr[k]])
                idx_ptr[k] += 1
                progressed = True
                if len(chosen) >= need_total:
                    break
        if not progressed:
            break

    sliced = chosen[skip_offset:skip_offset + batch_size]
    out = []
    for offset, it in enumerate(sliced, 1):
        num = max_num + offset
        sid = f"CS-{num:02d}"
        spec = sys_labels.get(it["systeme"], it["systeme"]).split("·")[-1].strip()
        variant_note = " (nouvelle présentation / variante d'âge ou contexte clinique)" if it["titre"].strip().lower() in used_titles else ""
        brief = f"{it['titre']} ({it['ssp']} — {it['ssp_nom']}, CIM={it.get('cim','')}, urgence={it.get('urgence','variable')}){variant_note} — station ECOS IML aveugle"
        out.append((sid, num, spec, it["ssp"].split("·")[0].strip(), brief))
    return out


def main() -> int:
    global LOG_FILE
    ap = argparse.ArgumentParser()
    ap.add_argument("--auto-batch", type=int, default=0, help="Nombre de nouvelles stations a generer depuis atlas_asm_index.json")
    ap.add_argument("--workers", type=int, default=10, help="Nombre d'agents paralleles CS (defaut: 10)")
    ap.add_argument("--start-num", type=int, default=0, help="Numero de depart force (evite collision avec un batch deja en cours)")
    ap.add_argument("--staging-dir", type=str, default="", help="Dossier staging optionnel (ecrit CS-xxx.json sans toucher stations_master.json)")
    args = ap.parse_args()

    staging_dir = (ROOT_DIR / args.staging_dir) if args.staging_dir.strip() and not Path(args.staging_dir).is_absolute() else (Path(args.staging_dir) if args.staging_dir.strip() else None)
    if staging_dir:
        staging_dir.mkdir(parents=True, exist_ok=True)
        LOG_FILE = staging_dir / "logs_staging.log"

    LOG_FILE.write_text("", encoding="utf-8")
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("ERREUR: GEMINI_API_KEY manquante", file=sys.stderr)
        return 1

    data = json.loads(STATIONS_PATH.read_text(encoding="utf-8"))
    existing = {s["id"] for s in data.get("stations", [])}
    template = json.dumps(data["stations"][0], ensure_ascii=False, indent=2)
    if args.auto_batch > 0:
        pending = build_auto_targets(data.get("stations", []), args.auto_batch, start_num=args.start_num)
    else:
        pending = [t for t in BATCH_TARGETS if t[0] not in existing]
    if staging_dir:
        pending = [t for t in pending if not (staging_dir / f"{t[0]}.json").exists()]
    log(f"=== LANCEMENT CS {args.workers} AGENTS (100% API GEMINI_API_KEY | {len(pending)} stations en file) ===")

    if not pending:
        log("[DONE] Aucune nouvelle station en file.")
        return 0

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(process_station, (i % args.workers) + 1, api_key, template, item, staging_dir) for i, item in enumerate(pending)]
        for f in concurrent.futures.as_completed(futs):
            f.result()

    if staging_dir:
        cnt = len(list(staging_dir.glob("CS-*.json")))
        log(f"=== SUCCES TOTAL CS {args.workers} AGENTS STAGING : {cnt} stations pretes dans {staging_dir} ===")
    else:
        final_data = json.loads(STATIONS_PATH.read_text(encoding="utf-8"))
        log(f"=== SUCCES TOTAL CS {args.workers} AGENTS : {len(final_data['stations'])} stations dans stations_master.json ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
