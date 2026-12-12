# Lot 2, vague02 : 9 items anti-clone (GT9-021, -022, -025, -029, -030, -031, -035, -038, -040). Repart de la sauvegarde.
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from lot2_lib import mod, run

def g021(i): mod(i,
 v="Un homme de 59 ans, alpiniste, est héliporté par la Rega aux urgences de l'Hôpital de Viège ; il a été retrouvé prostré dans une cabane de berger non chauffée, vers 2 000 m, après une nuit de tempête. Son corps est glacé et raide, sans tremblements. À l'examen, le thermomètre œsophagien indique 27,4 °C, la tension est à 86/52 mmHg, le pouls à 44/min et le Glasgow à 9. Il n'y a ni arrêt circulatoire ni traumatisme évident ; la glycémie est à 5,1 mmol/l et l'ECG montre une bradycardie sinusale sans arythmie ventriculaire. L'équipe de garde demande la suite.",
 q="Quelle décision est la plus appropriée à ce stade ?",
 o={"A": "Réchauffement externe actif aux urgences, puis hospitalisation en soins intermédiaires pour surveillance", "B": "Évacuation vers une structure disposant d'une circulation extracorporelle (ECLS), mobilisations réduites",
    "C": "Adrénaline 1 mg IV toutes les 3 à 5 minutes, puis transfert une fois l'état stabilisé", "D": "Immersion immédiate dans un bain à 40 °C, jusqu'à ce que la température centrale atteigne 35 °C", "E": "Réchauffement externe aux urgences, transfert vers un centre ECLS seulement en cas d'arrêt"},
 rep="Évacuation vers une structure disposant d'une circulation extracorporelle (ECLS), mobilisations réduites.",
 diff={"cible": "perte de chaleur corporelle en milieu isolé", "cible_nom": "refroidissement central profond avec instabilité hémodynamique, sans arrêt circulatoire", "discrimines": ["arrêt hypothermique", "insuffisance surrénalienne"]})

def g022(i): mod(i,
 v="Un homme de 33 ans, kayakiste, est extrait de l'eau glacée de l'Aar près de Thoune après un chavirage et pris en charge par la Rega. Le premier rythme enregistré est une fibrillation ventriculaire. La température œsophagienne est à 24,8 °C. Le massage dure depuis 35 minutes, avec défibrillateur et voie intra-osseuse ; deux chocs ont été délivrés sans reprise d'activité. La kaliémie qui vient d'arriver est à 5,4 mmol/l. L'équipe se demande s'il faut continuer, et comment.",
 q="Quelle est la décision la plus appropriée à ce stade ?",
 o={"A": "Interrompre la réanimation : la FV reste réfractaire après 35 minutes de massage", "B": "Donner 1 mg d'adrénaline toutes les trois à cinq minutes jusqu'à 32 °C",
    "C": "Délivrer trois chocs de plus, puis 300 mg d'amiodarone avant d'acheminer le patient vers un centre ECMO", "D": "Continuer le massage sans adrénaline, avec au plus un choc supplémentaire, et organiser une ECMO", "E": "Cesser les manœuvres, car une kaliémie à 5,4 mmol/l est de mauvais pronostic"},
 rep="Continuer le massage sans adrénaline, avec au plus un choc supplémentaire, et organiser une ECMO.",
 diff={"cible": "arrêt circulatoire en eau froide", "cible_nom": "fibrillation ventriculaire réfractaire chez un noyé en eau glacée avec filière ECMO disponible", "discrimines": ["noyade normothermique", "intoxication"]})

def g025(i): mod(i,
 v="Un homme de 44 ans, géomètre à Morges, consulte son médecin de famille pour une envie de boire permanente depuis six semaines : il avale 9 litres de liquide par jour et se réveille quatre fois par nuit pour vider sa vessie. Depuis un mois, il a des maux de tête frontaux au réveil ; à l'examen, il perçoit mal les objets présentés sur les côtés, des deux yeux (hémianopsie bitemporale). L'IMC est de 24 kg/m². La glycémie capillaire est à 5,0 mmol/l, sans glycosurie. Le sodium plasmatique est à 148 mmol/l et l'osmolalité d'un échantillon d'urine à 120 mOsm/kg.",
 q="Quel est le diagnostic le plus probable à ce stade ?",
 o={"A": "Diabète sucré de type 1 inaugural, avec polyurie par diurèse osmotique et soif", "B": "Déficit en AVP d'origine centrale (anciennement DI central) sur lésion hypothalamo-hypophysaire",
    "C": "Potomanie psychogène avec polyurie hypotonique de dilution et natrémie basse", "D": "Hypokaliémie chronique avec polyurie par perte du pouvoir de concentration rénale", "E": "Néphropathie interstitielle avec polyurie par défaut de concentration des urines"},
 pj={"A": "La glycémie est à 5,0 mmol/l, sans glycosurie : ce n'est pas une polyurie osmotique du diabète sucré.", "C": "Une polydipsie primaire n'explique ni l'hémianopsie bitemporale ni une natrémie déjà élevée ; elle abaisse plutôt la natrémie.", "D": "Rien n'oriente vers une hypokaliémie chronique (diurétiques, vomissements) ; le champ visuel reste inexpliqué dans cette hypothèse.", "E": "Aucune donnée n'évoque une néphropathie, et l'hémianopsie resterait sans cause."},
 rep="Déficit en AVP d'origine centrale (anciennement DI central) sur lésion hypothalamo-hypophysaire.",
 diff={"cible": "déficit antidiurétique", "cible_nom": "polyurie hypotonique avec hémianopsie bitemporale : lésion chiasmatique et déficit en vasopressine", "discrimines": ["hyperglycémie osmotique", "polydipsie compulsive"]})

def g029(i): mod(i, car_sans=[63],
 v="Une femme de 74 ans, ancienne fumeuse, hypertendue et dyslipidémique, consulte son médecin de famille à Baden pour une perte de 9 kg en six mois. Elle a cessé peu à peu de dîner : chaque repas copieux provoque, 15 à 30 minutes plus tard, une douleur épigastrique et péri-ombilicale intense qui cède au repos. Elle a gardé l'appétit mais redoute de s'alimenter. À l'examen, l'abdomen est souple, sans masse, et l'on perçoit un souffle abdominal. La gastroscopie récente est normale, de même que la coloscopie et l'échographie abdominale. La lipasémie et les transaminases sont normales.",
 q="Quelle est la conduite la plus utile maintenant ?",
 o={"A": "Double dose d'inhibiteur de la pompe à protons pendant huit semaines, puis réévaluation du poids et des symptômes", "B": "Angiographie par scanner des artères digestives (tronc cœliaque, mésentériques supérieure et inférieure)",
    "C": "Sérologie anti-transglutaminase IgA et nouvelles biopsies duodénales de contrôle", "D": "Consultation psychiatrique pour un trouble des conduites alimentaires apparu tardivement", "E": "Scintigraphie biliaire avec calcul de la fraction d'éjection de la vésicule"},
 rep="Angiographie par scanner des artères digestives (tronc cœliaque, mésentériques supérieure et inférieure).",
 diff={"cible": "insuffisance vasculaire digestive chronique", "cible_nom": "angor mésentérique : douleur post-prandiale avec sitophobie et souffle abdominal", "discrimines": ["gastroduodénite", "néoplasie digestive occulte", "lithiase biliaire"]})

def g030(i): mod(i,
 v="Une femme de 61 ans, opérée il y a deux ans d'un remplacement valvulaire aortique par bioprothèse, est adressée par son médecin de famille aux urgences de l'Hôpital de Fribourg pour des nuits trempées de sueur depuis trois semaines, une fièvre par intermittence (38,4 °C) et une grande lassitude. À l'auscultation, on entend un souffle diastolique d'insuffisance aortique, qui ne figurait pas dans le compte rendu de contrôle de l'an dernier. La pression artérielle est à 102/48 mmHg, la fréquence à 98/min. Le bilan neurologique est normal. Aucune hémoculture n'a encore été prélevée. L'interne rédige quatre affirmations.",
 q="Quelles affirmations sur la prise en charge prioritaire de cette patiente sont correctes à ce stade ?",
 o={"a": "On donne d'abord une dose d'antibiotique, puis on prélève une hémoculture unique de contrôle.", "b": "On prélève au moins trois paires d'hémocultures, avant toute antibiothérapie, le plus vite possible.",
    "c": "Une échocardiographie est demandée en urgence (voie transthoracique, puis transœsophagienne si besoin).", "d": "Après les hémocultures, on sollicite l'équipe d'endocardite ; en cas de sepsis, l'antibiotique n'est pas retardé."},
 diff={"cible": "infection endovasculaire sur matériel", "cible_nom": "infection de valve prothétique avec nouveau souffle de régurgitation", "discrimines": ["syndrome grippal", "pyélonéphrite"]})

def g031(i): mod(i,
 v="Un homme de 66 ans, sans antécédent hépatique, consulte son médecin de famille à Wetzikon pour des démangeaisons intenses, surtout nocturnes, depuis trois semaines, avec des urines sombres et des selles claires. Il a maigri de 5 kg. Il n'a ni fièvre ni colique hépatique typique. À l'examen, on note un subictère conjonctival et une vésicule biliaire palpable, indolore. Les transaminases sont à deux fois la norme, les phosphatases alcalines à 385 U/l, la bilirubine totale à 72 µmol/l, surtout conjuguée. L'INR est à 1,1 et les éosinophiles sont normaux.",
 q="Quelle est la conduite la plus appropriée à ce stade ?",
 o={"A": "Acide ursodésoxycholique avec dosage des anticorps antimitochondriaux, contrôle clinique à six semaines", "B": "Antihistaminique H1 et émollients, avec contrôle du bilan hépatique à quatre semaines",
    "C": "Échographie des voies biliaires, puis avis pour CPRE ou drainage et recherche d'une cause maligne", "D": "Corticothérapie orale pour une hépatite auto-immune présumée, après dosage des auto-anticorps", "E": "Cholestyramine contre le prurit, avec contrôle de la bilirubine et des PAL à un mois"},
 rep="Échographie des voies biliaires, puis avis pour CPRE ou drainage et recherche d'une cause maligne.",
 sub=[("420 U/l", "385 U/l")],
 diff={"cible": "obstruction des voies biliaires extra-hépatiques", "cible_nom": "ictère rétentionnel indolore avec vésicule palpable chez un patient amaigri", "discrimines": ["cholangite biliaire primitive", "toxicité médicamenteuse hépatique", "xérose du sujet âgé"]})

def g035(i): mod(i,
 v="Un homme de 57 ans est découvert inanimé dans sa camionnette, garée sur le parking d'un chantier près de Delémont, par le chef de chantier. Le médecin de permanence, appelé sur place, ne trouve aucun médecin de famille à contacter. L'identité est confirmée par le permis de conduire. Il n'y a ni plaie, ni désordre, ni lettre d'adieu, ni boîte de médicaments visible. À l'examen, la rigidité est complète, les lividités sont fixées dans le dos et la peau de l'abdomen verdit. Selon ses collègues, il n'était pas venu travailler depuis quatre jours. Son frère, joint par téléphone, souhaite organiser des obsèques dès le lendemain, avec crémation.",
 q="Quelle est la conduite juridiquement correcte en premier ?",
 o={"A": "Cocher la mention « cause indéterminée » sur la déclaration de décès, sans autre démarche", "B": "Donner l'accord à l'incinération le jour même, sur la demande des proches du défunt",
    "C": "Déclarer le décès comme naturel à l'issue d'un examen externe complet, sans lésion visible", "D": "Retenir un infarctus du myocarde probable comme cause du décès, pour clore le dossier", "E": "Refuser la mention naturelle et informer la police ou le ministère public du décès"},
 rep="Refuser la mention naturelle et informer la police ou le ministère public du décès.",
 diff={"cible": "mort d'origine indéterminée", "cible_nom": "décès d'un homme isolé découvert dans son véhicule, sans antécédent médical documenté", "discrimines": ["cause naturelle certifiable", "suicide évident"]},
 red={"red_flag": "Décès d'une personne isolée sans médecin de famille identifié, cause indéterminée, demande de crémation."})

def g038(i): mod(i,
 v="Un homme de 47 ans, suivi par son médecin de famille et par un endocrinologue pour une maladie d'Addison, est amené aux urgences de l'Hôpital de Liestal. Il a interrompu l'hydrocortisone depuis quatre jours à cause de vomissements. À l'examen, la température tympanique est à 35,1 °C, la pression artérielle à 78/46 mmHg et la fréquence à 118/min ; il est somnolent, nauséeux, sans foyer infectieux évident. La natrémie est à 126 mmol/l, le potassium à 5,9 mmol/l, la glycémie à 3,4 mmol/l. Le cortisol vient d'être prélevé et le résultat n'arrivera pas avant plusieurs heures. Quatre affirmations sont proposées.",
 q="Quelles affirmations sur la prise en charge prioritaire de ce patient sont correctes à ce stade ?",
 o={"a": "On injecte d'emblée 100 mg d'hydrocortisone par voie veineuse, avec un remplissage vasculaire, avant le retour du cortisol sanguin.", "b": "On attend le résultat du dosage du cortisol avant de donner l'hydrocortisone, une fois le remplissage fait.",
    "c": "Une lévothyroxine intraveineuse est associée dès l'admission quand une thyroïdite auto-immune est connue.", "d": "Si l'hypotension persiste après le remplissage, on remplace l'hydrocortisone par de la noradrénaline."},
 diff={"cible": "carence cortisolique aiguë", "cible_nom": "décompensation addisonienne après arrêt du traitement substitutif, avec hypothermie", "discrimines": ["état septique non surrénalien", "exposition au froid"]})

def g040(i): mod(i,
 v="Un homme de 52 ans, chauffeur de bus à Wil, consulte son médecin de famille parce qu'il s'endort au volant depuis un an. Sa compagne décrit des ronflements bruyants entrecoupés de pauses respiratoires. Il se réveille épuisé, avec des maux de tête, et s'endort dès qu'il s'assied. À l'examen, l'IMC est à 34,6 kg/m², le tour de cou à 44 cm et la pression artérielle à 148/92 mmHg. L'échelle d'Epworth est à 16 sur 24. Une polygraphie réalisée récemment montre un index d'apnées-hypopnées à 38 par heure, avec des désaturations jusqu'à 79 %. Il n'a pas encore de traitement et demande s'il peut « juste prendre un somnifère ».",
 q="Quelle est la conduite la plus appropriée à ce stade ?",
 o={"A": "Benzodiazépine à faible dose le soir, associée à des règles d'hygiène du sommeil", "B": "Programme d'amaigrissement encadré par une diététicienne, avec nouvelle polygraphie dans six mois",
    "C": "Ventilation en pression positive continue nocturne, avec information sur l'aptitude à conduire", "D": "Oxygénothérapie nocturne à 2 l/min, avec contrôle de l'oxymétrie dans un mois", "E": "Modafinil le matin contre la somnolence diurne, avec réévaluation à trois mois"},
 rep="Ventilation en pression positive continue nocturne, avec information sur l'aptitude à conduire.",
 diff={"cible": "trouble respiratoire obstructif du sommeil", "cible_nom": "somnolence diurne sévère chez un conducteur professionnel avec index d'apnées-hypopnées élevé", "discrimines": ["hypersomnie d'origine centrale", "insomnie chronique"]})

FIX = {"GT9-021": g021, "GT9-022": g022, "GT9-025": g025, "GT9-029": g029, "GT9-030": g030, "GT9-031": g031, "GT9-035": g035, "GT9-038": g038, "GT9-040": g040}
if __name__ == "__main__":
    print(run(None, "G/tour9/avant_corrections_20261208c_vague02_qcm.json", "G/tour9/vague02_qcm.json", FIX))
