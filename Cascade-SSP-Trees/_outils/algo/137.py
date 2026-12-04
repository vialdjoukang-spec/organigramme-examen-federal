SSP = (137, "F1.8")
# Algorithme décisionnel du SSP F1.8 (cachexie et malnutrition), reconstruit depuis les fiches auditées : questions oui/non, étages communicants, sorties de contrôle.
# Cibles : "q:<id>" (question), "dx:<id>" (fiche diagnostic du SSP), "imp:<id>" (impasse : conduite par défaut).
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin élimine d'abord la crise addisonienne, l'acidocétose, l'anorexie mentale gravissime, le syndrome de renutrition et la déshydratation sévère, qui tuent en quelques heures ou quelques jours.", "entree": "q_crise"},
 {"id": "E2", "n": "É2", "titre": "Classer l'amaigrissement selon son mécanisme", "but": "Le médecin range l'amaigrissement selon son mécanisme dominant (psychique, malabsorption, endocrinien, inflammatoire ou d'organe), car chaque mécanisme ouvre son propre étage.", "entree": "q_psy"},
 {"id": "E3A", "n": "É3A", "titre": "Cause psychique : restriction ou perte d'appétit", "but": "Le médecin sépare l'anorexie mentale, qui restreint volontairement, de la dépression, qui supprime l'appétit.", "entree": "q_tca"},
 {"id": "E3B", "n": "É3B", "titre": "Malabsorption : intestin ou pancréas", "but": "Le médecin cherche une inflammation intestinale, une maladie cœliaque ou une insuffisance pancréatique derrière une diarrhée chronique.", "entree": "q_crohn"},
 {"id": "E3C", "n": "É3C", "titre": "Cause endocrinienne : insuline ou cortisol", "but": "Le médecin cherche une carence en insuline ou en cortisol, qui fait maigrir malgré l'appétit ou avec une hypotension.", "entree": "q_dt1"},
 {"id": "E3D", "n": "É3D", "titre": "Cachexie inflammatoire, néoplasique ou d'organe", "but": "Le médecin cherche d'abord un cancer, puis une infection chronique, une dénutrition du grand âge ou une insuffisance d'organe avancée.", "entree": "q_cancer"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence vitale ne se dessine : le médecin classe maintenant l'amaigrissement selon son mécanisme.",
 "E2>E3A": "L'amaigrissement vient d'une restriction alimentaire ou d'une perte d'appétit : le médecin sépare l'anorexie mentale de la dépression.",
 "E2>E3B": "Le patient mange mais perd ses nutriments par une diarrhée ou des selles grasses : le médecin cherche l'intestin ou le pancréas en cause.",
 "E2>E3C": "Une polyurie ou une hypotension pigmentée accompagnent l'amaigrissement : le médecin cherche une carence en insuline ou en cortisol.",
 "E2>E3D": "Aucun mécanisme simple ne se dégage : le médecin cherche un cancer, une infection chronique, le grand âge ou une insuffisance d'organe.",
 "E3C>E3D": "Ni l'insuline ni le cortisol ne sont en cause : le médecin cherche une cachexie inflammatoire, néoplasique ou d'organe.",
}

Q = {
 # É1
 "q_crise": {"e": "E1", "q": "Le patient présente-t-il une hypotension ou un choc avec vomissements, douleurs abdominales ou confusion, et une hyponatrémie, une hyperkaliémie ou une hypoglycémie ?",
   "pourquoi": "La carence en cortisol provoque une vasoplégie, et le déficit en aldostérone ajoute l'hypovolémie et l'hyperkaliémie : la crise tue si l'hydrocortisone tarde.",
   "comment": "Le médecin mesure la pression, la glycémie capillaire et l'ionogramme, prélève un tube pour le cortisol et l'ACTH, puis injecte l'hydrocortisone 100 mg IV ou IM sans attendre le résultat.",
   "oui": "dx:dx16", "non": "q_acd", "lo": "choc surrénalien", "ln": "pas de crise"},
 "q_acd": {"e": "E1", "q": "Le patient qui urine et boit beaucoup vomit-il, respire-t-il de façon ample et profonde, ou sa cétonémie est-elle élevée ?",
   "pourquoi": "La carence en insuline active la cétogenèse, et l'acide bêta-hydroxybutyrique consomme les bicarbonates jusqu'à l'acidose.",
   "comment": "Le médecin mesure la glycémie capillaire, la cétonémie et la gazométrie veineuse : une glycémie supérieure ou égale à 11,1 mmol/L, un bêta-hydroxybutyrate supérieur ou égal à 3,0 mmol/L et un pH inférieur à 7,30 confirment l'acidocétose.",
   "oui": "dx:dx15", "non": "q_amgrave", "lo": "acidocétose", "ln": "pas d'acidose"},
 "q_amgrave": {"e": "E1", "q": "Le patient qui restreint volontairement son alimentation présente-t-il une bradycardie, une hypotension, une hypoglycémie ou une hypokaliémie ?",
   "pourquoi": "Un seul critère somatique grave suffit à définir l'anorexie mentale gravissime, car l'atrophie myocardique et l'épuisement des réserves exposent à la mort subite.",
   "comment": "Le médecin mesure le pouls, la pression, l'IMC et la glycémie capillaire, enregistre un ECG et dose le potassium et le phosphate ; une FC inférieure à 40/min impose l'hospitalisation.",
   "oui": "dx:dx14", "non": "q_renut", "lo": "défaillance somatique", "ln": "pas de défaillance"},
 "q_renut": {"e": "E1", "q": "Le patient dénutri, en cours de réalimentation, présente-t-il une chute du phosphore, du potassium ou du magnésium, une faiblesse respiratoire, des œdèmes ou une arythmie ?",
   "pourquoi": "L'insuline sécrétée lors de la réalimentation fait entrer ces ions dans les cellules, et une phosphatémie inférieure à 0,32 mmol/L provoque faiblesse respiratoire et dysfonction myocardique.",
   "comment": "Le médecin dose chaque jour le phosphate, le potassium et le magnésium pendant les premiers jours de réalimentation et surveille le rythme cardiaque.",
   "oui": "dx:dx12", "non": "q_deshyd", "lo": "renutrition", "ln": "pas de renutrition"},
 "q_deshyd": {"e": "E1", "q": "Le patient présente-t-il une hypotension, une oligurie ou une anurie, ou une confusion avec une créatinine élevée ?",
   "pourquoi": "Le sujet âgé dénutri, souvent sans soif, perd sa volémie, et les AINS, les IEC et les sartans abolissent l'autorégulation glomérulaire.",
   "comment": "Le médecin mesure la pression et la diurèse, exclut une rétention urinaire par échographie vésicale et dose la créatinine, le sodium et le potassium.",
   "oui": "dx:dx13", "non": "q_psy", "lo": "déshydratation", "ln": "volémie conservée"},
 # É2
 "q_psy": {"e": "E2", "q": "La perte de poids résulte-t-elle d'une restriction alimentaire volontaire ou d'une perte d'appétit avec tristesse et perte d'intérêt ?",
   "pourquoi": "Un amaigrissement par restriction ou par anhédonie relève d'une cause psychique, mais celle-ci ne se retient qu'après exclusion d'une cause organique.",
   "comment": "Le médecin interroge sur la peur de grossir, l'image du corps, l'humeur et le sommeil, et recueille le témoignage des proches.",
   "oui": "q_tca", "non": "q_malabs", "lo": "cause psychique", "ln": "pas de cause psychique"},
 "q_malabs": {"e": "E2", "q": "Le patient présente-t-il une diarrhée chronique, des selles grasses ou des douleurs abdominales récurrentes alors qu'il continue de manger ?",
   "pourquoi": "Un amaigrissement avec des apports conservés et des selles anormales oriente vers une malabsorption intestinale ou pancréatique.",
   "comment": "Le médecin fait décrire les selles, leur fréquence nocturne et leur aspect gras, et estime la fraction des repas consommée.",
   "oui": "q_crohn", "non": "q_endo", "lo": "malabsorption", "ln": "transit normal"},
 "q_endo": {"e": "E2", "q": "Le patient présente-t-il une polyurie avec soif intense, ou une hypotension avec une peau pigmentée et une envie de sel ?",
   "pourquoi": "Une glycosurie fait perdre des calories, et une carence en cortisol fait perdre l'appétit et le sel.",
   "comment": "Le médecin interroge sur les mictions et la soif, mesure la pression couché et debout et examine la peau et les muqueuses.",
   "oui": "q_dt1", "non": "q_cancer", "lo": "signe endocrinien", "ln": "aucun signe endocrinien"},
 # É3A
 "q_tca": {"e": "E3A", "q": "Le patient restreint-il volontairement son alimentation, avec une peur de grossir et une perception déformée de son corps ?",
   "pourquoi": "La restriction volontaire avec peur de grossir définit l'anorexie mentale, dont les complications somatiques peuvent être mortelles.",
   "comment": "Le médecin recherche les critères DSM-5, les purges et l'hyperactivité, et confronte les apports déclarés au récit des parents.",
   "oui": "dx:dx3", "non": "q_depr", "lo": "restriction volontaire", "ln": "pas de restriction"},
 "q_depr": {"e": "E3A", "q": "Le patient a-t-il perdu l'appétit avec une humeur triste, une perte d'intérêt et un réveil précoce ?",
   "pourquoi": "La CRH anorexigène et l'anhédonie suppriment l'appétit, et la dépression sévère porte un risque suicidaire.",
   "comment": "Le médecin conduit l'entretien clinique, s'aide du PHQ-9 et pose directement la question des idées suicidaires.",
   "oui": "dx:dx6", "non": "imp:psy", "lo": "dépression", "ln": "pas de dépression"},
 # É3B
 "q_crohn": {"e": "E3B", "q": "La diarrhée dure-t-elle plus de 4 semaines, réveille-t-elle la nuit, avec des douleurs en fosse iliaque droite, de la fièvre ou des lésions périanales ?",
   "pourquoi": "Une inflammation transmurale de l'iléon provoque diarrhée nocturne, douleurs et malabsorption, avec un risque d'abcès et de sténose.",
   "comment": "Le médecin palpe la fosse iliaque droite, examine la marge anale, dose la CRP et la calprotectine fécale et demande une iléo-coloscopie.",
   "oui": "dx:dx7", "non": "q_coeliaque", "lo": "inflammation iléale", "ln": "pas d'inflammation"},
 "q_coeliaque": {"e": "E3B", "q": "La sérologie anti-transglutaminase IgA, dosée avec les IgA totales, est-elle positive ?",
   "pourquoi": "La maladie cœliaque atrophie les villosités et provoque amaigrissement, carence martiale et diarrhée chronique.",
   "comment": "Le médecin dose les anticorps anti-transglutaminase IgA avec les IgA totales, puis demande une gastroscopie avec biopsies duodénales.",
   "oui": "dx:dx4", "non": "q_pancreas", "lo": "sérologie positive", "ln": "sérologie négative"},
 "q_pancreas": {"e": "E3B", "q": "Le patient, souvent alcoolique ou atteint de pancréatite chronique, a-t-il des selles grasses avec une élastase-1 fécale basse ?",
   "pourquoi": "Sans lipase pancréatique, les triglycérides ne sont plus absorbés, et la stéatorrhée entraîne des carences en vitamines liposolubles.",
   "comment": "Le médecin dose l'élastase-1 fécale, qui reste interprétable sous Creon, et demande une imagerie pancréatique.",
   "oui": "dx:dx10", "non": "imp:malabs", "lo": "pancréas insuffisant", "ln": "élastase normale"},
 # É3C
 "q_dt1": {"e": "E3C", "q": "La glycémie capillaire est-elle supérieure ou égale à 11,1 mmol/L chez un patient qui urine, boit et maigrit malgré l'appétit ?",
   "pourquoi": "La carence en insuline provoque une diurèse osmotique avec fuite calorique, et la perte de poids s'accélère malgré la polyphagie.",
   "comment": "Le médecin mesure au cabinet la glycémie capillaire et les cétones sanguines, puis dose les anticorps anti-GAD.",
   "oui": "dx:dx8", "non": "q_addison", "lo": "diabète inaugural", "ln": "glycémie normale"},
 "q_addison": {"e": "E3C", "q": "Le patient présente-t-il une fatigue progressive qui s'aggrave en fin de journée, une hypotension, une mélanodermie et une envie de sel ?",
   "pourquoi": "L'excès d'ACTH pigmente la peau, et le déficit en cortisol et en aldostérone provoque fatigue, hypotension et perte de sel.",
   "comment": "Le médecin dose le cortisol matinal et l'ACTH, la natrémie et la kaliémie, puis fait un test au tétracosactide.",
   "oui": "dx:dx11", "non": "q_cancer", "lo": "Addison", "ln": "pas d'Addison"},
 # É3D
 "q_cancer": {"e": "E3D", "q": "Le patient a-t-il perdu plus de 5 % de son poids en 6 mois sans explication après 50 ans, ou présente-t-il une dysphagie ou un méléna ?",
   "pourquoi": "Une perte de poids inexpliquée après 50 ans impose la recherche d'un cancer, dont les cytokines provoquent une cachexie qui résiste à la renutrition.",
   "comment": "Le médecin oriente vers la filière oncologique rapide, demande l'endoscopie et le scanner, et dose la CRP et l'albumine.",
   "oui": "dx:dx2", "non": "q_tb", "lo": "suspicion de cancer", "ln": "pas de signe de cancer"},
 "q_tb": {"e": "E3D", "q": "Le patient tousse-t-il depuis plus de trois semaines avec des sueurs nocturnes, ou présente-t-il un facteur de risque de tuberculose ou de VIH ?",
   "pourquoi": "Une infection chronique comme la tuberculose ou le VIH entretient une inflammation qui fait maigrir, et elle se transmet.",
   "comment": "Le médecin fait porter le masque au patient, demande une radiographie du thorax, les expectorations avec le test GeneXpert et un test VIH.",
   "oui": "dx:dx9", "non": "q_age", "lo": "infection chronique", "ln": "pas d'infection"},
 "q_age": {"e": "E3D", "q": "Le patient âgé mange-t-il moins, se rassasie-t-il vite et perd-il sa force, sans cancer ni infection retrouvés ?",
   "pourquoi": "L'anorexie du vieillissement et la sarcopénie font maigrir le sujet âgé et le rendent dépendant.",
   "comment": "Le médecin calcule le MNA-SF, mesure la force de préhension et la vitesse de marche, et revoit les médicaments anorexigènes.",
   "oui": "dx:dx1", "non": "q_organe", "lo": "dénutrition du grand âge", "ln": "pas de profil gériatrique"},
 "q_organe": {"e": "E3D", "q": "Le patient souffre-t-il d'une insuffisance cardiaque avancée ou d'une BPCO sévère avec dyspnée d'effort et fonte musculaire ?",
   "pourquoi": "L'insuffisance d'organe avancée associe congestion digestive, inflammation et hypercatabolisme, et les œdèmes masquent la perte musculaire.",
   "comment": "Le médecin dose le NT-proBNP, demande une échocardiographie ou des explorations fonctionnelles respiratoires et pèse le patient au poids sec.",
   "oui": "dx:dx5", "non": "imp:organique", "lo": "cachexie d'organe", "ln": "aucun organe en cause"},
}

IMPASSES = {
 "psy": {"titre": "Aucune cause psychique ne se confirme", "texte": "Le médecin reprend la recherche d'une cause organique, car une cause psychique ne se retient qu'après exclusion d'un cancer, d'une malabsorption ou d'une carence hormonale, et il demande un avis psychiatrique si le doute persiste."},
 "malabs": {"titre": "Aucune malabsorption ne se confirme", "texte": "Le médecin adresse le patient au gastro-entérologue pour une endoscopie haute et basse avec biopsies, et il recherche une cause médicamenteuse ou infectieuse de la diarrhée."},
 "organique": {"titre": "Aucune cause ne se confirme", "texte": "Le médecin confirme la malnutrition selon les critères GLIM, met en route un plan nutritionnel avec une diététicienne, pèse le patient chaque mois et reprend le bilan étiologique si la perte de poids continue."},
}

# Sorties de contrôle : après un diagnostic, une réponse « oui » renvoie vers une autre question.
SORTIES = {
 "dx3": [{"q": "La patiente présente-t-elle une bradycardie, une hypotension, une hypoglycémie ou une hypokaliémie ?", "vers": "q_amgrave", "pourquoi": "Un seul critère somatique grave fait basculer l'anorexie mentale dans la forme gravissime, à hospitaliser en médecine."}],
 "dx6": [{"q": "Le patient a-t-il plus de 50 ans avec une perte de poids qui persiste malgré l'amélioration de l'humeur ?", "vers": "q_cancer", "pourquoi": "Une dépression peut masquer un cancer, qui impose une recherche néoplasique."}],
 "dx1": [{"q": "Le sujet âgé présente-t-il une dysphagie aux solides ou une perte de poids rapide inexpliquée ?", "vers": "q_cancer", "pourquoi": "Une perte rapide inexpliquée impose la recherche d'un cancer occulte, et une dysphagie aux solides une gastroscopie rapide."},
         {"q": "La renutrition présente-t-elle un haut risque de syndrome de renutrition ?", "vers": "q_renut", "pourquoi": "Le sujet âgé gravement dénutri reçoit la thiamine dès le premier jour et une renutrition lente."}],
 "dx2": [{"q": "Le patient cachectique est-il resté sans apport depuis plus de 10 jours ?", "vers": "q_renut", "pourquoi": "Le jeûne prolongé expose au syndrome de renutrition dès la reprise alimentaire."}],
 "dx10": [{"q": "Le patient présente-t-il un ictère indolore ou un diabète d'apparition récente après 50 ans ?", "vers": "q_cancer", "pourquoi": "Ces signes imposent d'exclure en priorité un adénocarcinome pancréatique."}],
 "dx4": [{"q": "La diarrhée persiste-t-elle malgré un régime strict vérifié, avec fièvre, douleurs ou perte de poids ?", "vers": "q_cancer", "pourquoi": "Une maladie réfractaire ou un lymphome T associé à l'entéropathie doivent alors être recherchés."}],
 "dx8": [{"q": "Le patient présente-t-il des nausées, des vomissements ou une somnolence ?", "vers": "q_acd", "pourquoi": "Ces signes annoncent le basculement dans l'acidocétose, qui relève de la filière hospitalière."}],
 "dx11": [{"q": "Le patient vomit-il ou présente-t-il une hypotension qui s'aggrave ?", "vers": "q_crise", "pourquoi": "Les vomissements empêchent l'absorption orale de l'hydrocortisone et annoncent une crise addisonienne."}],
}
