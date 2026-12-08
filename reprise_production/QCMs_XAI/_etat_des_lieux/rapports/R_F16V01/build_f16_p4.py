# -*- coding: utf-8 -*-
# F tour16 vague01 — corrections après contre-audit CA_F16V01 (08.12.2026) :
# remplacements FT16-003, 004, 011, 013 ; corrections 001, 002, 006, 009, 016, 017, 019, 020 ; marques retirées.
import build_f16_p1 as P1
from build_f16_p1 import add, AIPS, ESC, ATH, KD
from build_f16_p2 import NICE
ESC24 = "Van Gelder IC et al., 2024 ESC Guidelines for the management of atrial fibrillation, Eur Heart J 2024;45:3314-414 (recommandations reproduites par OpiCalc)"
DANI = "Dani C et al., Italian guidelines for the management and treatment of neonatal cholestasis, Ital J Pediatr 2015;41:69"
PONT = "Jang JH, Song YG, Kim YZ, Predictors of 30-day Mortality and 90-day Functional Recovery after Primary Pontine Hemorrhage, J Korean Med Sci (PMC3012832)"
OPM = "O'Malley GF, O'Malley R, « Organophosphate Poisoning and Carbamate Poisoning », manuel professionnel en ligne, révision avril 2025"

def D(i):
    for d in P1.ITEMS:
        if d['id'] == i: return d
    raise KeyError(i)

def sub(obj, old, new):
    if isinstance(obj, str): return obj.replace(old, new)
    if isinstance(obj, list): return [sub(x, old, new) for x in obj]
    if isinstance(obj, tuple): return tuple(sub(x, old, new) for x in obj)
    if isinstance(obj, dict): return {k: sub(v, old, new) for k, v in obj.items()}
    return obj

def subitem(i, old, new):
    d = D(i); n = sub(d, old, new)
    if n == d: raise ValueError(f"{i}: motif absent : {old[:50]}")
    d.clear(); d.update(n)

# ---------- FT16-003 (réécrit : flutter typique, ablation + anticoagulation au long cours, CHA2DS2-VA 2) ----------
add(id="FT16-003", ssp="F107", rub="F107", fmt="A", setting="urgences", classe="traitement",
 vignette="Une femme de 71 ans, diabétique de type 2 sous metformine 1000 mg deux fois par jour, consulte aux urgences pour des palpitations régulières et une fatigue d'effort depuis trois jours. C'est le premier épisode ; aucune fibrillation atriale n'a été documentée jusqu'ici. Status : PA 128/76 mmHg, FC 148/min régulière, pas de signe d'insuffisance cardiaque. L'ECG montre des ondes F en dents de scie, négatives en II, III et aVF, positives en V1, avec une conduction 2:1. L'échocardiographie transthoracique est normale. Après une échocardiographie transœsophagienne sans thrombus, une cardioversion électrique rétablit un rythme sinusal. Poids 64 kg, créatinine 92 µmol/l.",
 question="Quelle stratégie est la plus appropriée après la cardioversion ?",
 options=["Ablation de l'isthme cavo-tricuspide d'emblée, puis apixaban 5 mg matin et soir maintenu après l'ablation",
          "Amiodarone 200 mg par jour et arrêt de l'anticoagulation un mois après la cardioversion",
          "Flécaïnide 100 mg deux fois par jour, sans freinateur nodal ni anticoagulation, en prévention",
          "Acide acétylsalicylique 100 mg par jour seul, le flutter étant jugé peu emboligène",
          "Surveillance simple, l'ablation n'étant proposée qu'après deux récidives symptomatiques"],
 key="A",
 pj="Flutter atrial typique (dépendant de l'isthme cavo-tricuspide), premier épisode symptomatique. L'ESC 2019 propose l'ablation dès le premier épisode (IIa) et une anticoagulation du flutter semblable à celle de la fibrillation atriale. Avec un CHA₂DS₂-VA à 2 (âge 65–74 ans, diabète), l'ESC 2024 recommande une anticoagulation orale au long cours. L'apixaban se dose à 5 mg deux fois par jour : aucun des critères de réduction de l'AIPS (âge ≥ 80 ans, poids ≤ 60 kg, créatinine ≥ 133 µmol/l) n'est présent.",
 pp={"B":"L'amiodarone au long cours expose à une toxicité thyroïdienne, pulmonaire et hépatique alors qu'une ablation curative existe ; arrêter l'anticoagulation ignore un CHA₂DS₂-VA à 2.",
     "C":"Un antiarythmique de classe IC sans freinateur nodal peut ralentir le flutter et favoriser une conduction 1:1 très rapide ; l'absence d'anticoagulation est inadaptée.",
     "D":"L'acide acétylsalicylique ne protège pas des embolies ; le flutter garde un risque thromboembolique significatif.",
     "E":"Attendre des récidives n'est plus nécessaire : l'ablation peut être proposée dès le premier épisode symptomatique."},
 mec="Le flutter typique est une macroréentrée autour de l'anneau tricuspide, qui passe par l'isthme cavo-tricuspide ; une ligne d'ablation sur cet isthme interrompt le circuit. La stase atriale du flutter et la fibrillation atriale qui lui est souvent associée expliquent le risque embolique.",
 piege="Arrêter l'anticoagulation après la cardioversion en jugeant le flutter peu emboligène.",
 cs="Apixaban 5 mg deux fois par jour poursuivi au long cours (CHA₂DS₂-VA 2), réévalué chaque année ; avis rythmologique pour l'ablation de l'isthme cavo-tricuspide ; recherche ultérieure d'une fibrillation atriale, fréquente après une ablation de flutter.",
 src=[(ESC,"Catheter ablation should be considered after the first episode of symptomatic typical atrial flutter.","esc2019_svt.txt"),
      (ESC,"Anticoagulation for focal AT or atrial flutter should be similar to that for patients with AF.","esc2019_svt.txt"),
      (ESC24,"Prescribe long-term oral anticoagulation to prevent thromboembolism.","esc2024_af_opicalc.txt"),
      (AIPS+"apixaban, posologie (fibrillation atriale non valvulaire)","Die empfohlene Dosis ist 5 mg zweimal täglich.","aips_apixaban.txt"),
      (AIPS+"apixaban, réduction de dose","Die empfohlene Dosis beträgt 2,5 mg zweimal täglich bei Patienten mit mindestens 2 der folgenden Kriterien: Alter ≥80 Jahre, Körpergewicht ≤60 kg, Serumkreatinin ≥1,5 mg/","aips_apixaban.txt")],
 plus_fausse="C — Un IC sans freinateur nodal peut déclencher une conduction 1:1.",
 lecture="71 ans, diabétique, premier flutter typique 2:1 cardioversé : ablation de l'isthme et apixaban 5 mg 2×/j au long cours.",
 diff={"cible":"flutter typique : ablation d'emblée et anticoagulation au long cours selon le CHA₂DS₂-VA","cible_nom":"flutter auriculaire","discrimines":["arrêt de l'anticoagulation après cardioversion","antiplaquettaire seul","antiarythmique IC sans freinateur"],"aspect":"durée de l'anticoagulation après un premier flutter cardioversé","noeud":"traitement"},
 red={"red_flag":"Tachycardie régulière à 150/min : penser au flutter 2:1.","sauts":2,"erreur_grave":"Interrompre l'anticoagulation d'un flutter à CHA₂DS₂-VA 2."},
 rappels=[("Anticoagulation du flutter","Mêmes règles que pour la fibrillation atriale.","CHA₂DS₂-VA ≥ 2 : anticoagulation au long cours.","ESC 2019 et 2024"),
          ("Apixaban","5 mg deux fois par jour.","2,5 mg si 2 critères : ≥ 80 ans, ≤ 60 kg, créatinine ≥ 133 µmol/l.","AIPS apixaban")])

# ---------- FT16-004 (réécrit : inversion antérieure des ondes T chez une athlète adulte) ----------
add(id="FT16-004", ssp="F107", rub="F107", fmt="A", setting="cabinet", classe="examen",
 vignette="Une femme de 24 ans, joueuse de handball en ligue nationale, d'origine européenne, vient au cabinet de médecine du sport pour son examen préparticipatif annuel. Elle est asymptomatique : ni syncope, ni palpitations, ni douleur thoracique, ni baisse de performance. Aucun antécédent familial de mort subite ni de cardiomyopathie connu. Examen clinique normal, PA 112/70 mmHg. ECG de repos : rythme sinusal à 52/min, PR 160 ms, QRS 96 ms, ondes T négatives de V1 à V4 sans sus-décalage du point J ni onde epsilon, QTc 420 ms. L'ECG d'il y a deux ans montrait une onde T négative en V1 seulement.",
 question="Quelle est la conduite la plus appropriée ?",
 options=["Aucun examen : variante de repolarisation normale chez une athlète entraînée",
          "ECG de contrôle dans un an, ces ondes T relevant d'un aspect juvénile",
          "Échocardiographie seule, l'IRM n'étant indiquée qu'en cas d'anomalie",
          "Coronarographie pour exclure une ischémie antérieure avant la reprise",
          "Échocardiographie, IRM cardiaque, épreuve d'effort et Holter de 24 heures"],
 key="E",
 pj="Inversion des ondes T de V1 à V4, nouvelle, chez une athlète d'origine européenne de plus de 16 ans, sans sus-décalage du point J : anomalie selon les critères internationaux de 2017. Le motif juvénile ne vaut que jusqu'à 16 ans et la variante de repolarisation de l'athlète noir ne s'applique pas. Il faut rechercher une cardiomyopathie arythmogène du ventricule droit ou une cardiomyopathie dilatée : échocardiographie, IRM cardiaque, épreuve d'effort et Holter d'au moins 24 heures.",
 pp={"A":"La variante bénigne (ondes T négatives de V1 à V4 précédées d'un sus-décalage du point J) concerne l'athlète noir ; elle ne s'applique pas ici.",
     "B":"Le motif juvénile n'est admis que jusqu'à 16 ans ; à 24 ans, l'anomalie doit être explorée maintenant.",
     "C":"Pour une inversion antérieure, les critères prévoient d'emblée l'IRM avec l'échocardiographie, car l'échocardiographie seule méconnaît des formes débutantes.",
     "D":"Chez une athlète de 24 ans asymptomatique, l'hypothèse à exclure est une cardiomyopathie, non une coronaropathie."},
 mec="La cardiomyopathie arythmogène remplace progressivement le myocarde du ventricule droit par du tissu fibro-adipeux : la repolarisation s'inverse dans les dérivations précordiales droites et peut précéder les anomalies structurelles visibles.",
 piege="Attribuer à l'entraînement une inversion antérieure des ondes T chez une athlète adulte non noire.",
 cs="Bilan dans un centre de cardiologie du sport ; décision d'aptitude à la compétition après les résultats ; dépistage des apparentés au premier degré si une cardiomyopathie est confirmée.",
 src=[(ATH,"Echocardiography CMR Exercise ECG test Minimum 24 h ECG monitor SAECG","athletes_ecg_2017.txt"),
      (ATH,"Excludes black athlete repolarization variant and juvenile pattern in adolescents < 16 years.","athletes_ecg_2017.txt"),
      (ATH,"TWI confined to the anterior precordial leads may be considered a normal age-related pattern in adolescent athletes up to the age of 16 years old.","athletes_ecg_2017.txt")],
 plus_fausse="D — L'hypothèse principale est une cardiomyopathie, non une ischémie.",
 lecture="Athlète de 24 ans d'origine européenne, ondes T négatives V1–V4 sans sus-décalage de J : écho, IRM, effort, Holter.",
 diff={"cible":"inversion antérieure des ondes T chez une athlète adulte : recherche d'une cardiomyopathie arythmogène","cible_nom":"sportif","discrimines":["motif juvénile","variante de repolarisation de l'athlète noir","cardiomyopathie arythmogène du ventricule droit"],"aspect":"bilan d'une inversion des ondes T de V1 à V4 après 16 ans","noeud":"examen"},
 red={"red_flag":"Inversion des ondes T au-delà de V2 chez un athlète adulte non noir.","sauts":2,"erreur_grave":"Autoriser la compétition sans bilan d'une inversion antérieure des ondes T."},
 rappels=[("Motif juvénile","Ondes T négatives antérieures avant 16 ans.","Normal à cet âge.","Critères internationaux 2017"),
          ("Inversion antérieure après 16 ans","Hors athlète noir avec sus-décalage du point J.","Écho, IRM, effort, Holter de 24 heures.","Critères internationaux 2017")])

# ---------- FT16-011 (réécrit : carence en vitamine K révélant une cholestase néonatale) ----------
add(id="FT16-011", ssp="F203", rub="F203", fmt="A", setting="urgences", classe="diagnostic",
 vignette="Un nourrisson de 5 semaines, de sexe masculin, né à terme et allaité exclusivement, est amené aux urgences pédiatriques parce que le point de prélèvement d'un test au talon saigne depuis la veille et qu'une ecchymose est apparue sur la cuisse. Il a reçu 2 mg de vitamine K per os à la naissance et au 4e jour. Il est jaune depuis l'âge de deux semaines ; ses selles sont devenues blanc mastic et ses urines foncées. Status : poids 4,2 kg, éveillé, fontanelle souple, ictère cutané, foie palpable à 3 cm du rebord costal. Bilan : Hb 102 g/l, plaquettes 350 G/l, INR 4,8, aPTT 68 s (normale < 40 s), fibrinogène 2,4 g/l ; bilirubine totale 168 µmol/l, conjuguée 102 µmol/l, GGT 410 U/l.",
 question="Quelle est la prise en charge la plus appropriée ?",
 options=["Vitamine K1 2 mg per os maintenant, comme troisième dose de prophylaxie, puis contrôle à deux mois",
          "Ictère au lait maternel : poursuite de l'allaitement et bilirubine de contrôle dans deux semaines",
          "Dosage des facteurs VIII et IX pour exclure une hémophilie avant toute administration de vitamine K",
          "Photothérapie intensive et dosage de la bilirubine toutes les six heures jusqu'à la décroissance",
          "Vitamine K1 1 mg IV, puis échographie hépatobiliaire et avis d'hépatologie pédiatrique urgents"],
 key="E",
 pj="Saignement par carence en vitamine K malgré deux doses orales, avec ictère prolongé, selles décolorées, urines foncées et hyperbilirubinémie conjuguée : cholestase néonatale, dont l'atrésie des voies biliaires est le diagnostic à ne pas manquer, car elle doit être reconnue et traitée avant 60 jours de vie. L'AIPS pédiatrique juge la prophylaxie orale insuffisante en cas de cholestase et prévoit pour le traitement 1 mg IV, renouvelé selon la clinique et la coagulation ; l'échographie abdominale est le premier examen d'imagerie.",
 pp={"A":"En cas de cholestase, la vitamine K orale est mal absorbée et l'AIPS ne la recommande pas ; un saignement en cours exige la voie IV.",
     "B":"L'ictère au lait maternel est à bilirubine non conjuguée, avec des selles colorées ; ici, la bilirubine est conjuguée et les selles sont décolorées.",
     "C":"INR et aPTT allongés avec plaquettes et fibrinogène normaux orientent vers une carence en vitamine K, non vers une hémophilie (aPTT isolé) ; la correction ne doit pas attendre.",
     "D":"La photothérapie agit sur la bilirubine non conjuguée ; elle est inutile ici et retarde le diagnostic de la cholestase."},
 mec="La cholestase prive l'intestin des acides biliaires nécessaires à l'absorption des vitamines liposolubles : la vitamine K orale est mal absorbée, les facteurs II, VII, IX et X chutent et l'INR comme l'aPTT s'allongent.",
 piege="Compléter la prophylaxie orale sans reconnaître l'ictère cholestatique, ou attribuer l'ictère au lait maternel.",
 cs="Vitamine K1 1 mg IV, renouvelée selon la clinique et la coagulation (contrôle de l'INR) ; hospitalisation en pédiatrie ; échographie hépatobiliaire et bilan de cholestase ; transfert rapide vers un centre d'hépatologie et de chirurgie pédiatriques, l'atrésie des voies biliaires devant être opérée avant 60 jours.",
 src=[(AIPS+"phytoménadione 2 mg/0,2 ml pédiatrique, mises en garde","Es gibt Hinweise darauf, dass eine orale Prophylaxe bei Patienten mit zugrunde liegender cholestatischer Lebererkrankung und Malabsorption unzureichend ist.","aips_phytomenadione_ped.txt"),
      (AIPS+"phytoménadione 2 mg/0,2 ml pédiatrique, traitement","1 mg i.v.; bei Bedarf weitere Gaben in Abhängigkeit des klinischen Bildes und des Gerinnungsstatus.","aips_phytomenadione_ped.txt"),
      (DANI,"Some infants show coagulopathy secondary to vitamin K malabsorption and deficiency, and present with bleeding","sigenp_cholestase_2015.txt"),
      (DANI,"It is the most important differential diagnosis in neonatal cholestasis because it should be recognized and treated before the infant reaches the 60 days of age.","sigenp_cholestase_2015.txt"),
      (DANI,"Abdominal ultrasound is an important tool in the diagnostic work-up of neonatal cholestasis and is the most useful initial imaging study","sigenp_cholestase_2015.txt")],
 plus_fausse="C — Le profil INR + aPTT allongés avec fibrinogène normal n'est pas celui d'une hémophilie.",
 lecture="5 semaines, selles décolorées, bilirubine conjuguée, INR 4,8 malgré la vitamine K orale : vitamine K IV et bilan de cholestase urgent.",
 diff={"cible":"saignement par carence en vitamine K révélant une cholestase néonatale malgré la prophylaxie orale","cible_nom":"déficit sévère vit K","discrimines":["ictère au lait maternel","hémophilie A","ictère non conjugué à photothérapie"],"aspect":"reconnaître la cholestase derrière une carence en vitamine K du nourrisson","noeud":"diagnostic"},
 red={"red_flag":"Selles décolorées et ictère après 2 semaines de vie.","sauts":2,"erreur_grave":"Laisser passer le délai de 60 jours d'une atrésie des voies biliaires."},
 rappels=[("Cholestase néonatale","Ictère prolongé, selles décolorées, urines foncées.","Bilirubine conjuguée élevée.","Dani 2015"),
          ("Vitamine K et cholestase","Prophylaxie orale insuffisante.","Traitement : 1 mg IV, renouvelé selon la coagulation.","AIPS phytoménadione pédiatrique")])

# ---------- FT16-013 (nouvelle cible : myosis bilatéral serré de l'hémorragie protubérantielle) ----------
add(id="FT16-013", ssp="F112", rub="F112", fmt="A", setting="urgences", classe="diagnostic",
 vignette="Un homme de 61 ans, hypertendu mal suivi, est amené aux urgences par le 144 après avoir été trouvé inconscient par son épouse, une heure après s'être plaint de vertiges et d'une céphalée brutale. Les ambulanciers lui ont administré deux fois 0,4 mg de naloxone IV, sans effet. Status : GCS 5, PA 224/122 mmHg, FC 64/min, respiration irrégulière à 10/min, T 38,6 °C. Les deux pupilles sont punctiformes, faiblement réactives à la lumière ; les yeux restent fixes, sans mouvement horizontal ; tétraparésie avec réponse en extension. Glycémie capillaire 7,2 mmol/l. Aucune trace d'injection ; aucun médicament ni toxique n'est retrouvé au domicile.",
 question="Quelle hypothèse et quelle démarche sont les plus appropriées ?",
 options=["Intoxication aux opioïdes : naloxone en perfusion continue et surveillance aux soins intensifs",
          "Hémorragie protubérantielle : scanner cérébral sans injection en urgence",
          "Intoxication aux organophosphorés : dosage de la cholinestérase et atropine IV",
          "Encéphalopathie hypertensive : IRM cérébrale après la baisse de la pression artérielle",
          "État de mal non convulsif : électroencéphalogramme en urgence avant toute imagerie"],
 key="B",
 pj="Coma brutal avec myosis serré bilatéral, troubles ventilatoires, ophtalmoplégie horizontale, tétraparésie et hyperthermie chez un hypertendu : tableau classique de l'hémorragie protubérantielle, dont l'hypertension est la cause la plus fréquente. Selon l'AIPS, l'inefficacité de 2 à 3 doses de naloxone fait conclure à une autre cause qu'un opioïde. Le scanner cérébral sans injection confirme le diagnostic.",
 pp={"A":"L'AIPS indique qu'après 2 à 3 doses inefficaces, une autre cause qu'un opioïde doit être retenue ; ici, les signes focaux du tronc dominent.",
     "C":"Ni bronchorrhée, ni fasciculations, ni exposition : rien n'oriente vers un toxidrome cholinergique.",
     "D":"Un coma brutal avec signes du tronc impose d'abord un scanner ; l'imagerie ne doit pas attendre la baisse tensionnelle.",
     "E":"Devant un coma avec signes focaux du tronc, l'imagerie prime ; l'EEG se discute ensuite si elle n'explique pas le tableau."},
 mec="L'hémorragie, issue des perforantes paramédianes chez l'hypertendu, interrompt les voies sympathiques descendantes du tegmentum pontique : les pupilles, sous seule influence parasympathique, deviennent punctiformes ; l'atteinte de la formation réticulée et des faisceaux corticospinaux explique le coma et la tétraparésie.",
 piege="Attribuer un myosis serré à un opioïde malgré l'échec de la naloxone et la présence de signes focaux du tronc.",
 cs="Protection des voies aériennes (intubation), scanner cérébral natif immédiat, admission aux soins intensifs ou en unité neurovasculaire, contrôle tensionnel selon le protocole des hémorragies intracérébrales, avis neurochirurgical en cas d'hydrocéphalie ; information précoce de la famille sur un pronostic réservé.",
 src=[(PONT,"The classical clinical features of PPH at presentation are; coma, quadriplegia, ophthalmoparesis, and pinpoint pupils","pmc_pontine_2010.txt"),
      (PONT,"hypertension is the most common cause of PPH","pmc_pontine_2010.txt"),
      (AIPS+"naloxone 0,4 mg/ml, posologie","Die übliche Initialdosis beträgt 0.4–2 mg Naloxonhydrochlorid i.v., i.m. oder s.c..","aips_naloxone.txt"),
      (AIPS+"naloxone 0,4 mg/ml, posologie","Bleibt eine 2- 3-malige Verabreichung wirkungslos, kann man daraus schliessen, dass der Zustand des Patienten teilweise oder vollständig auf andere Krankheitsbilder oder nicht-opioidartige Substanzen zurückzuführen ist.","aips_naloxone.txt")],
 plus_fausse="C — Aucun signe muscarinique ni nicotinique n'évoque un organophosphoré.",
 lecture="Coma brutal, pupilles punctiformes, tétraparésie, PA 224/122, naloxone inefficace : hémorragie protubérantielle, scanner.",
 diff={"cible":"myosis serré bilatéral d'une hémorragie protubérantielle, distingué d'une intoxication","cible_nom":"myosis bilatéral serré","discrimines":["intoxication aux opioïdes","intoxication aux organophosphorés","encéphalopathie hypertensive"],"aspect":"orientation d'un coma avec pupilles punctiformes résistant à la naloxone","noeud":"diagnostic"},
 red={"red_flag":"Coma brutal avec pupilles punctiformes et tétraparésie.","sauts":2,"erreur_grave":"Retarder l'imagerie en poursuivant la naloxone."},
 rappels=[("Hémorragie protubérantielle","Coma, tétraparésie, ophtalmoplégie.","Pupilles punctiformes.","Jang et al."),
          ("Test à la naloxone","0,4 à 2 mg IV, répétés toutes les 2–3 min.","Inefficace après 2–3 doses : autre cause.","AIPS naloxone")])

# ---------- FT16-001 : dose de bicarbonate, poids et déficit de base (C1) ----------
subitem("FT16-001", "Gazométrie : pH 7,26, HCO₃⁻ 13 mmol/l,", "Poids 62 kg. Gazométrie : pH 7,26, HCO₃⁻ 13 mmol/l, déficit de base 13 mmol/l,")
d = D("FT16-001")
d["kopts"][1] = ("Du bicarbonate de sodium 8,4 % IV, environ 80 ml d'abord (moitié de la dose calculée), peut corriger l'acidémie avec l'hydratation.", True)
d["pp"]["b"] = "Exact : dose calculée = déficit de base × poids × 0,2 = 13 × 62 × 0,2 ≈ 160 mmol (1 ml de solution à 8,4 % = 1 mmol) ; on en donne d'abord la moitié, environ 80 ml en perfusion lente, puis on adapte à la gazométrie."
d["cs"] = ("NaCl 0,9 % ; bicarbonate de sodium 8,4 % IV, environ 80 ml en perfusion lente (moitié de la dose calculée de 160 mmol), puis selon la gazométrie ; jeûne glucidique entéral pendant l'épisode ; "
           "ensuite, restriction des sucres simples et des aliments fermentés ; antibiothérapie orale ciblant la flore fermentaire discutée avec le gastro-entérologue ; avis diététique spécialisé.")
d["src"] += [(AIPS+"bicarbonate de sodium 8,4 %, posologie","Anzahl mmol Natriumhydrogencarbonat = Basendefizit × kg Körpergewicht × 0,2","aips_bicarbonate.txt"),
             (AIPS+"bicarbonate de sodium 8,4 %, posologie","Es ist ratsam, die Verabreichung mit nur der Hälfte der berechneten Dosis zu beginnen und weitere Dosen den tatsächlichen Ergebnissen der Blutgasanalyse entsprechend anzupassen.","aips_bicarbonate.txt"),
             (AIPS+"bicarbonate de sodium 8,4 %, posologie","1 mmol Bicarbonat entspricht 1 ml der 8,4%igen Lösung.","aips_bicarbonate.txt")]
d["rappels"] = sub(d["rappels"], "Hydratation, bicarbonate IV si nécessaire.", "Hydratation ; bicarbonate 8,4 % : déficit de base × poids × 0,2.")

# ---------- FT16-002 : relais nommé et dosé (M5), poids ----------
subitem("FT16-002", "dénutrie (IMC 17 kg/m²)", "dénutrie (44 kg, IMC 17 kg/m²)")
subitem("FT16-002", "créatinine 128 µmol/l", "créatinine 78 µmol/l (clairance estimée 36 ml/min)")
d = D("FT16-002")
d["options"][3] = "Arrêt du paracétamol et relais par céfazoline 2 g IV toutes les 8 heures, sans attendre la biochimie"
d["cs"] = ("Arrêt du paracétamol ; relais de la flucloxacilline par céfazoline 2 g IV toutes les 8 heures (6 g/j ; clairance estimée 36 ml/min : dose normale, intervalle d'au moins 8 heures), choisie avec l'infectiologue ; "
           "correction de l'hypokaliémie ; dosage de l'acide pyroglutamique urinaire ; renutrition. La N-acétylcystéine n'a qu'un appui anecdotique.")
d["src"] += [(AIPS+"céfazoline 2 g, posologie","Bei schweren, lebensbedrohlichen Infektionen wie Endokarditis, Septikämie 4–6 g/Tag","aips_cefazoline.txt"),
             (AIPS+"céfazoline 2 g, insuffisance rénale","normale Dosis, Dosierungsintervall mind. 8 Std.","aips_cefazoline.txt")]

# ---------- FT16-006 : légende de la carte thermique KDIGO (m1) ----------
d = D("FT16-006")
d["src"].append((KD,"Orange: high risk; Red, very high risk.","kdigo2012.txt"))
d["pj"] = d["pj"].rstrip(".") + " (case orange de la carte thermique KDIGO : risque élevé)."

# ---------- FT16-009 : dose de KCl (M5) ----------
d = D("FT16-009")
d["cs"] = ("Arrêt de l'acétazolamide ; chlorure de potassium per os 30 à 50 mmol/j en 2 à 4 prises (dose corrective de l'AIPS, 70–100 mmol/j, réduite vu le DFG à 31 ml/min), kaliémie contrôlée à 24–48 heures ; "
           "contrôle de la gazométrie et des électrolytes ; avis ophtalmologique pour adapter le traitement hypotenseur (collyres, chirurgie anticipée).")
d["src"] += [(AIPS+"chlorure de potassium 10 mmol, posologie","Für die korrektive Therapie des nachgewiesenen Kaliummangels wird die Dosierung dem geschätzten Defizit entsprechend auf 70–100 mmol (im Mittel 80 mmol) Kalium pro Tag erhöht.","aips_kcl.txt"),
             (AIPS+"chlorure de potassium 10 mmol, posologie","Wenn die tägliche Kaliummenge 30 mmol überschreitet, soll sie auf 2–4 Dosen über den ganzen Tag verteilt werden","aips_kcl.txt")]

# ---------- FT16-016 : sevrage tabagique sans médicament non dosé (m5) ----------
d = D("FT16-016")
d["cs"] = d["cs"].replace("Aide au sevrage tabagique (conseil, substituts nicotiniques)", "Aide au sevrage tabagique par un conseil structuré et un suivi rapproché")
assert "substituts" not in d["cs"]

# ---------- FT16-017 : poids et électrolytes chiffrés (m4) ----------
subitem("FT16-017", "Status : IMC 15,8 kg/m²", "Status : poids 38 kg, IMC 15,8 kg/m²")
d = D("FT16-017")
d["cs"] = ("Renutrition débutée à environ 10 kcal/kg/j (environ 380 kcal/j pour 38 kg), augmentée sur quatre à sept jours ; thiamine 200 à 300 mg par jour per os ; "
           "potassium 2 à 4 mmol/kg/j (76 à 152 mmol/j), phosphate 0,3 à 0,6 mmol/kg/j (11 à 23 mmol/j) et magnésium 0,2 mmol/kg/j IV (environ 8 mmol/j) ou 0,4 mmol/kg/j per os ; "
           "dosages quotidiens les premiers jours ; surveillance cardiaque et des œdèmes.")
d["src"].append((NICE,"potassium (likely requirement 2 to 4 mmol/kg/day), phosphate (likely requirement 0.3 to 0.6 mmol/kg/day) and magnesium (likely requirement 0.2 mmol/kg/day intravenous, 0.4 mmol/kg/day oral)","nice_cg32.txt"))

# ---------- FT16-019 : odeur d'ail sourcée, dose d'atropine, citations sans marque (m2, m3) ----------
d = D("FT16-019")
d["src"] = [(a, "-Gabe sollte möglichst nicht später als 6 Stunden nach der Intoxikation erfolgen", c) if "Toxogonin" in b else (a, b, c) for a, b, c in d["src"]]
d["src"].append((OPM,"Many organophosphates have characteristic garlic-like or petroleum odors.","manuel_op_2025.txt"))
d["cs"] = ("Atropine 2 à 5 mg IV, répétée toutes les 5 à 15 minutes jusqu'à l'atropinisation, puis ajustée aux sécrétions ; obidoxime 250 mg IV lente puis 750 mg/24 h en perfusion ; "
           "soins intensifs ; surveillance d'un syndrome intermédiaire (faiblesse proximale, des muscles respiratoires) ; avis de Tox Info Suisse (145) ; évaluation psychiatrique.")

# ---------- FT16-020 : citation sans marque (m3) ----------
d = D("FT16-020")
d["src"] = [(a, "10 mg i.v. plus Prothrombin-Komplex 60 IU/kg KG i.v.", c) if "Konakion" in b else (a, b, c) for a, b, c in d["src"]]
