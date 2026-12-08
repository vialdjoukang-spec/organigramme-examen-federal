# Lot 2, vague01 : 7 items anti-clone (GT9-001, -003, -007, -009, -011, -016, -019). Repart de la sauvegarde.
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from lot2_lib import mod, run

def g001(i): mod(i,
 v="Un homme de 33 ans, ingénieur à Fribourg, consulte son médecin de famille pour une asthénie qui s'aggrave depuis huit mois. Il signale des selles pâteuses par intermittence et des vésicules très démangeantes des jambes, des chevilles et des coudes, qui interrompent son sommeil. Il ne prend aucun traitement. À l'examen, l'IMC est à 20 kg/m² ; l'éruption est reproduite sur l'image. L'hémoglobine est à 98 g/l, le VGM à 76 fl, la ferritine à 8 µg/l, la TSH normale et la CRP à 3 mg/l.",
 q="Quel examen complémentaire faut-il demander en premier pour confirmer la cause de ce tableau ?",
 o={"A": "Prélèvements de la muqueuse duodénale par gastroscopie, réalisés avant toute analyse sanguine spécifique de la maladie", "B": "Dosage sanguin des anticorps dirigés contre la transglutaminase tissulaire (classe IgA), avec contrôle du taux d'IgA",
    "C": "Génotypage HLA-DQ2/DQ8, demandé d'emblée pour poser le diagnostic chez tout patient symptomatique", "D": "Iléocoloscopie avec prélèvements étagés du côlon et de l'iléon terminal", "E": "Dosage des anticorps IgG dirigés contre la gliadine native, avec contrôle du taux d'IgG"},
 rep="Dosage sanguin des anticorps dirigés contre la transglutaminase tissulaire (classe IgA), avec contrôle du taux d'IgA",
 diff={"cible": "entéropathie induite par le gluten", "cible_nom": "éruption vésiculeuse prurigineuse des faces d'extension avec ferriprivation", "discrimines": ["scabiose", "dermatite atopique"]})

def g003(i): mod(i,
 v="Un homme de 41 ans, charpentier à Moutier, est adressé par son médecin de famille aux urgences pour une asthénie, des gingivorragies et des épistaxis à répétition depuis dix jours. Il a remarqué des ecchymoses spontanées des cuisses et deux petits ganglions cervicaux. Il ne prend aucun médicament. À l'examen, la température est à 37,6 °C et la pression artérielle à 124/76 mmHg ; il y a des pétéchies des jambes, sans hépatosplénomégalie. L'hémoglobine est à 84 g/l, les plaquettes à 22 G/l et les leucocytes à 2,1 G/l. Une cellule du frottis sanguin est reproduite sur l'image.",
 q="Quel est le diagnostic le plus probable à ce stade ?",
 o={"A": "Leucémie lymphoïde chronique avec lymphocytose mûre", "B": "Mononucléose infectieuse avec complication hématologique", "C": "Leucémie aiguë de lignée myéloïde", "D": "Leucémie aiguë lymphoblastique de l'adulte", "E": "Aplasie médullaire d'origine idiopathique"},
 rep="Leucémie aiguë de lignée myéloïde",
 cor={"plus_fausse": "B — Une mononucléose n'explique ni les blastes à corps d'Auer ni la pancytopénie profonde.", "piege": "Attribuer les ganglions et l'asthénie à une infection virale sans lire le frottis."},
 diff={"cible": "hémopathie maligne aiguë", "cible_nom": "pancytopénie hémorragique avec blastes porteurs de bâtonnets azurophiles", "discrimines": ["lymphome leucémisé", "syndrome mononucléosique"]},
 red={"erreur_grave": "Renvoyer le patient avec un diagnostic viral."})

def g007(i): mod(i,
 v="Un homme de 57 ans, carrossier dans le Jura, consulte son médecin de famille pour une asthénie depuis plus d'un an et des douleurs des deuxième et troisième articulations métacarpo-phalangiennes. Un diabète est apparu il y a huit mois. Il consomme un verre de vin par semaine. Il remarque que sa peau brunit progressivement ; ses jambes, au centre et à droite de l'image, sont comparées à celles d'un témoin. À l'examen, le foie est ferme et déborde de 3 cm. La ferritine est à 1 850 µg/l, la saturation de la transferrine à 78 % et les ALAT à 68 U/l.",
 q="Quel examen faut-il demander en premier pour établir l'étiologie ?",
 o={"A": "Cortisolémie à 8 h avec dosage de l'ACTH, pour expliquer la pigmentation", "B": "Ponction-biopsie du foie, réalisée avant toute analyse génétique", "C": "Mesure non invasive du fer hépatique par résonance magnétique, sans test génétique préalable", "D": "Mesure de la céruléoplasmine sérique et de la cuprurie des 24 heures", "E": "Génotypage HFE à la recherche de l'homozygotie p.C282Y"},
 rep="Génotypage HFE à la recherche de l'homozygotie p.C282Y",
 sub=[("2 400", "1 850")],
 cor={"plus_fausse": "A — Explorer l'axe surrénalien poursuit une fausse piste devant une surcharge en fer démontrée."},
 diff={"cible": "surcharge en fer héréditaire", "cible_nom": "mélanodermie avec diabète et arthropathie des articulations métacarpo-phalangiennes", "discrimines": ["maladie d'Addison", "cirrhose alcoolique"]})

def g009(i): mod(i,
 v="Un homme de 66 ans, qui se rend en centre d'épuration le lundi, le mercredi et le vendredi pour une néphroangiosclérose, est amené par le 144, un lundi matin, aux urgences de l'Hôpital de Sion pour une paralysie progressive des jambes. Il a manqué la séance du vendredi à cause d'un week-end de pêche et n'urine plus du tout. À l'examen, la pression artérielle est à 148/86 mmHg et le pouls à 56/min. Le potassium sanguin est à 9,6 mmol/l, le pH à 7,28 et la glycémie à 7,8 mmol/l. Le tracé de l'ECG est reproduit sur l'image. Du gluconate de calcium IV et une perfusion d'insuline avec glucose ont déjà été administrés par le SMUR.",
 q="Quelle mesure est prioritaire maintenant pour éliminer le potassium de l'organisme ?",
 o={"A": "Furosémide IV à haute dose, réinjecté toutes les six heures", "B": "Salbutamol en nébulisation, répété toutes les heures", "C": "Épuration extrarénale en urgence, avec un bain pauvre en potassium (hémodialyse)", "D": "Perfusion continue de bicarbonate de sodium pendant quatre heures", "E": "Résine échangeuse de potassium par voie orale, avec contrôle de la kaliémie à six heures"},
 rep="Épuration extrarénale en urgence, avec un bain pauvre en potassium (hémodialyse)",
 diff={"cible": "urgence hyperkaliémique du dialysé", "cible_nom": "hyperkaliémie extrême chez un patient anurique après une séance sautée", "discrimines": ["bloc auriculo-ventriculaire", "hypocalcémie"]})

def g011(i): mod(i,
 v="Une femme de 26 ans, employée de banque à Neuchâtel, consulte son médecin de famille pour une prise de 7 kg en deux ans et des cycles de 45 à 90 jours depuis la puberté. Elle se plaint de poils au menton et sous le nombril, et d'une peau grasse. Elle ne prend aucun médicament. À l'examen, l'IMC est à 33 kg/m² et la pression artérielle à 118/74 mmHg ; il n'y a ni vergetures pourpres ni faiblesse musculaire proximale. La peau du coude est reproduite sur l'image. La TSH, la prolactine et la 17-hydroxyprogestérone sont normales ; le cortisol après 1 mg de dexaméthasone est à 32 nmol/l.",
 q="Quel est le diagnostic le plus probable à ce stade ?",
 lm=["Syndrome de Cushing", "Hyperphagie boulimique", "Insulinome", "Dépression"],
 pj={"Syndrome de Cushing": "Le cortisol est freiné à 32 nmol/l après dexaméthasone, sans vergetures pourpres ni faiblesse proximale.",
     "Hyperphagie boulimique": "Elle pourrait expliquer la prise de poids, mais ni les cycles espacés depuis la puberté ni l'hirsutisme.",
     "Insulinome": "Il donne des hypoglycémies à jeun ; il n'explique ni les troubles du cycle ni l'hirsutisme, et l'acanthosis traduit au contraire une insulinorésistance.",
     "Dépression": "Elle peut s'accompagner d'une prise de poids, mais pas de cycles espacés depuis la puberté ni d'une pilosité androgénique."},
 diff={"cible": "dysendocrinie ovarienne fonctionnelle", "cible_nom": "oligo-anovulation hyperandrogénique avec insulinorésistance", "discrimines": ["hypercortisolisme endogène", "hyperinsulinisme organique", "trouble du comportement alimentaire"]})

def g016(i): mod(i,
 v="Un médecin de famille est appelé à domicile, à Delémont, pour une fille de 20 mois retrouvée sans vie dans son lit par sa mère au réveil. Celle-ci raconte que l'enfant a glissé de la table à langer l'avant-veille. Le décès est constaté. À l'examen du corps, on note des hématomes d'âges différents sur le pavillon des oreilles, les fesses et le dos, ainsi qu'une déchirure du frein de la lèvre supérieure. Le carnet de santé mentionne deux consultations aux urgences pédiatriques pour une chute, et une courbe de poids qui a fléchi (8,4 kg, au 3e percentile). La famille demande une attestation pour organiser les obsèques.",
 q="Quelle est la conduite à tenir en premier ?",
 o={"A": "Signaler le décès comme non naturel ou indéterminé et en informer sans délai la police", "B": "Délivrer l'attestation habituelle, puis informer l'autorité de protection de l'enfant",
    "C": "Proposer aux parents une autopsie médicale, avec leur consentement écrit", "D": "Cocher « cause naturelle » sur l'attestation et reporter l'information des autorités à plus tard", "E": "Laisser les pompes funèbres emmener le corps en attendant l'avis d'un pédiatre"},
 rep="Signaler le décès comme non naturel ou indéterminé et en informer sans délai la police",
 diff={"cible": "maltraitance fatale", "cible_nom": "décès suspect d'un jeune enfant avec lésions traumatiques d'âges différents", "discrimines": ["mort subite du nourrisson sans lésion", "chute domestique unique"]})

def g019(i): mod(i,
 v="Un homme de 76 ans, veuf et vivant seul à Romont, consulte son médecin de famille parce que ses nuits sont devenues agitées depuis un mois : sueurs profuses, cauchemars, puis céphalée matinale. Il suit un traitement oral pour un diabète de type 2 : gliclazide à libération modifiée (90 mg par jour) et metformine (500 mg deux fois par jour). Il mange peu le soir. À l'examen, la pression artérielle est à 138/80 mmHg et le poids est stable. L'HbA1c est à 6,1 % et le DFG estimé à 41 ml/min/1,73 m². Un contrôle capillaire effectué à 3 h du matin donne 2,6 mmol/l. La TSH et la CRP sont normales.",
 q="Quelle modification du traitement est prioritaire maintenant ?",
 o={"A": "Faire prendre une collation sucrée au coucher, sans modifier les médicaments", "B": "Diviser par deux la dose de metformine, sans toucher au gliclazide", "C": "Interrompre le gliclazide et passer à un antidiabétique sans risque d'hypoglycémie",
    "D": "Substituer au gliclazide une petite dose de glimépiride prise le soir", "E": "Couper la dose de gliclazide en deux afin de maintenir l'HbA1c entre 6 % et 6,5 % chez ce patient"},
 rep="Interrompre le gliclazide et passer à un antidiabétique sans risque d'hypoglycémie",
 sub=[("2,9 mmol/l", "2,6 mmol/l"), ("38 ml/min/1,73 m²", "41 ml/min/1,73 m²"), ("homme de 78 ans", "homme de 76 ans"), ("Le glibenclamide, sulfonylurée de longue action à métabolites actifs, expose au risque d'hypoglycémie le plus élevé ; la SGED recommande uniquement le gliclazide.", "La glimépiride reste une sulfonylurée : le risque d'hypoglycémie persiste ; la SGED ne recommande que le gliclazide."), ("D — Le glibenclamide aggrave le risque d'hypoglycémie sévère ; la SGED ne recommande que le gliclazide.", "D — Passer à une autre sulfonylurée maintient le risque d'hypoglycémie sévère ; la SGED ne recommande que le gliclazide.")],
 diff={"cible": "effet indésirable médicamenteux", "cible_nom": "malaises nocturnes d'un insulinosécréteur chez un patient âgé à fonction rénale diminuée", "discrimines": ["néoplasie occulte", "infection chronique"]})

FIX = {"GT9-001": g001, "GT9-003": g003, "GT9-007": g007, "GT9-009": g009, "GT9-011": g011, "GT9-016": g016, "GT9-019": g019}
if __name__ == "__main__":
    print(run(None, "G/tour9/avant_corrections_20261208c_vague01_qcm.json", "G/tour9/vague01_qcm.json", FIX))
