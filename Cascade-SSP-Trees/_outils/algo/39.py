SSP = (39, "S1.23")
# Algorithme décisionnel du SSP S1.23 (troubles visuels, photophobie, éclairs, corps flottants, diplopie) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin exclut d'abord l'AVC, l'apoplexie pituitaire, l'artérite et l'occlusion de l'artère centrale de la rétine, qui détruisent la vision ou la vie en quelques heures.", "entree": "q_avc"},
 {"id": "E2", "n": "É2", "titre": "Classer le trouble visuel", "but": "Le médecin sépare les phénomènes entoptiques, la baisse aiguë d'un œil, la baisse lente et les troubles transitoires ou qualitatifs.", "entree": "q_eclairs"},
 {"id": "E3A", "n": "É3A", "titre": "Éclairs, corps flottants ou voile", "but": "Le médecin cherche un décollement de rétine derrière les phénomènes vitréens.", "entree": "q_voile"},
 {"id": "E3B", "n": "É3B", "titre": "Baisse aiguë d'un œil", "but": "Le médecin oppose la névrite optique douloureuse à la maculopathie qui déforme les lignes.", "entree": "q_norb"},
 {"id": "E3C", "n": "É3C", "titre": "Baisse visuelle progressive", "but": "Le médecin cherche un toxique, une rétinopathie ou un glaucome avant de retenir une cataracte ou une amétropie.", "entree": "q_toxique"},
 {"id": "E3D", "n": "É3D", "titre": "Trouble transitoire ou qualitatif", "but": "Le médecin reconnaît l'aura migraineuse et la dyschromatopsie congénitale.", "entree": "q_aura"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence vasculaire ne se dessine : le médecin classe maintenant le trouble visuel.",
 "E2>E3A": "Le patient voit des éclairs, des corps flottants ou un voile : le médecin cherche un décollement de rétine.",
 "E2>E3B": "Un œil a perdu de la vision en quelques heures ou jours : le médecin cherche une névrite ou une maculopathie.",
 "E2>E3C": "La vision baisse lentement : le médecin cherche une cause toxique, vasculaire ou dégénérative.",
 "E2>E3D": "Le trouble est transitoire ou porte sur les couleurs : le médecin cherche une aura ou une dyschromatopsie.",
 "E3A>E3D": "Les phénomènes lumineux ne viennent pas du vitré : le médecin cherche une aura migraineuse.",
}

Q = {
 # É1
 "q_avc": {"e": "E1", "q": "Le patient a-t-il perdu brutalement une moitié du champ visuel des deux yeux, ou présente-t-il un autre déficit neurologique ?",
   "pourquoi": "Une hémianopsie latérale homonyme brutale signe un AVC occipital, qui relève de la filière AVC.",
   "comment": "Le médecin teste le champ visuel de chaque œil par confrontation, puis la parole et la force, et note l'heure du début.",
   "oui": "dx:avc", "non": "q_apoplex", "lo": "déficit binoculaire", "ln": "champ normal"},
 "q_apoplex": {"e": "E1", "q": "Une céphalée en coup de tonnerre s'accompagne-t-elle d'une baisse visuelle ou d'une paralysie oculomotrice ?",
   "pourquoi": "Une hémorragie dans un adénome hypophysaire comprime le chiasma et provoque une insuffisance surrénalienne aiguë.",
   "comment": "Le médecin cherche une diplopie et une hémianopsie bitemporale, prend la pression, donne l'hydrocortisone et demande une IRM.",
   "oui": "dx:apoplex", "non": "q_horton", "lo": "coup de tonnerre", "ln": "pas de coup de tonnerre"},
 "q_horton": {"e": "E1", "q": "Le patient de plus de 50 ans a-t-il une céphalée récente, une claudication de la mâchoire ou un cuir chevelu douloureux ?",
   "pourquoi": "L'artérite à cellules géantes occlut les artères ciliaires et peut rendre aveugle l'œil adelphe en quelques jours.",
   "comment": "Le médecin palpe les artères temporales, dose VS et CRP et débute la corticothérapie le jour même.",
   "oui": "dx:horton", "non": "q_oacr", "lo": "signes artéritiques", "ln": "aucun signe"},
 "q_oacr": {"e": "E1", "q": "Un œil a-t-il perdu brutalement et sans douleur presque toute sa vision ?",
   "pourquoi": "L'occlusion de l'artère centrale de la rétine est un AVC de l'œil : la rétine meurt en quelques heures.",
   "comment": "Le médecin mesure l'acuité, cherche un déficit pupillaire afférent et adresse le patient dans la filière AVC.",
   "oui": "dx:oacr", "non": "q_eclairs", "lo": "perte brutale", "ln": "pas de perte brutale"},
 # É2
 "q_eclairs": {"e": "E2", "q": "Le patient voit-il des éclairs, des corps flottants nouveaux ou un voile qui s'étend ?",
   "pourquoi": "Les phénomènes entoptiques traduisent une traction du vitré sur la rétine.",
   "comment": "Le médecin fait décrire les phénomènes, leur date d'apparition et leur côté.",
   "oui": "q_voile", "non": "q_aigu", "lo": "phénomènes vitréens", "ln": "aucun"},
 "q_aigu": {"e": "E2", "q": "La vision d'un œil a-t-elle baissé en quelques heures ou quelques jours ?",
   "pourquoi": "Une baisse monoculaire subaiguë oriente vers le nerf optique ou la macula.",
   "comment": "Le médecin mesure l'acuité de chaque œil séparément avec la correction habituelle.",
   "oui": "q_norb", "non": "q_lent", "lo": "baisse subaiguë", "ln": "pas de baisse aiguë"},
 "q_lent": {"e": "E2", "q": "La vision baisse-t-elle lentement depuis des mois ?",
   "pourquoi": "Une baisse lente oriente vers une cause dégénérative, toxique, métabolique ou réfractive.",
   "comment": "Le médecin compare l'acuité actuelle aux mesures anciennes et fait préciser la gêne quotidienne.",
   "oui": "q_toxique", "non": "q_aura", "lo": "baisse lente", "ln": "trouble transitoire"},
 # É3A
 "q_voile": {"e": "E3A", "q": "Une ombre ou un voile s'étend-il depuis la périphérie du champ visuel ?",
   "pourquoi": "Un voile signe que la rétine se décolle ; la macula reste sauvable si le geste est rapide.",
   "comment": "Le médecin teste le champ visuel par confrontation et adresse le patient pour un fond d'œil dilaté le jour même.",
   "oui": "dx:dr", "non": "q_dpv", "lo": "voile", "ln": "pas de voile"},
 "q_dpv": {"e": "E3A", "q": "Des corps flottants ou des éclairs sont-ils apparus récemment chez un patient de plus de 50 ans ou myope ?",
   "pourquoi": "Le vitré qui se décolle de la rétine provoque éclairs et corps flottants ; une déchirure doit être exclue.",
   "comment": "Le médecin demande un fond d'œil dilaté pour exclure une déchirure et revoit le patient si un voile apparaît.",
   "oui": "dx:dpv", "non": "q_aura", "lo": "décollement du vitré", "ln": "profil absent"},
 # É3B
 "q_norb": {"e": "E3B", "q": "L'œil blanc fait-il mal aux mouvements, avec des couleurs ternes ?",
   "pourquoi": "L'inflammation du nerf optique fait mal lors des mouvements de l'œil et altère la vision des couleurs.",
   "comment": "Le médecin cherche un déficit pupillaire afférent relatif, teste la vision du rouge et demande une IRM cérébrale et orbitaire.",
   "oui": "dx:norb", "non": "q_dmla", "lo": "douleur aux mouvements", "ln": "indolore"},
 "q_dmla": {"e": "E3B", "q": "Les lignes droites paraissent-elles déformées sur la grille d'Amsler ?",
   "pourquoi": "Des néovaisseaux sous la macula soulèvent la rétine et déforment l'image.",
   "comment": "Le médecin présente la grille d'Amsler à chaque œil et adresse le patient en ophtalmologie dans la semaine.",
   "oui": "dx:dmla", "non": "imp:aigu", "lo": "métamorphopsies", "ln": "grille normale"},
 # É3C
 "q_toxique": {"e": "E3C", "q": "La baisse est-elle bilatérale, sous éthambutol, avec une consommation d'alcool ou une malnutrition ?",
   "pourquoi": "Un toxique ou une carence atteint les fibres maculaires des deux nerfs optiques.",
   "comment": "Le médecin relit le traitement, teste la vision des couleurs et arrête le toxique.",
   "oui": "dx:toxique", "non": "q_rd", "lo": "toxique", "ln": "aucun toxique"},
 "q_rd": {"e": "E3C", "q": "Le patient qui voit flou est-il diabétique ?",
   "pourquoi": "L'hyperglycémie chronique lèse les capillaires rétiniens et provoque un œdème maculaire.",
   "comment": "Le médecin demande l'HbA1c et adresse le patient pour un fond d'œil et une OCT maculaire.",
   "oui": "dx:rd", "non": "q_gcao", "lo": "diabétique", "ln": "non diabétique"},
 "q_gcao": {"e": "E3C", "q": "La pression intraoculaire est-elle élevée, ou la papille est-elle excavée au fond d'œil ?",
   "pourquoi": "Le glaucome chronique détruit le nerf optique sans douleur, et la perte du champ visuel reste muette jusqu'à un stade tardif.",
   "comment": "Le médecin interroge sur un glaucome familial et adresse le patient pour une tonométrie, un fond d'œil et un champ visuel.",
   "oui": "dx:gcao", "non": "q_cataracte", "lo": "signe glaucomateux", "ln": "nerf normal"},
 "q_cataracte": {"e": "E3C", "q": "Le patient est-il ébloui par les phares ou le soleil, avec un reflet rouge terne ?",
   "pourquoi": "Un cristallin opacifié diffuse la lumière et cause éblouissement et baisse progressive.",
   "comment": "Le médecin examine le reflet rouge à l'ophtalmoscope et fait préciser la gêne à la conduite de nuit.",
   "oui": "dx:cataracte", "non": "q_ametropie", "lo": "éblouissement", "ln": "pas d'éblouissement"},
 "q_ametropie": {"e": "E3C", "q": "L'acuité remonte-t-elle quand le patient regarde à travers un trou sténopéique ?",
   "pourquoi": "Le trou sténopéique corrige une erreur de réfraction mais pas une lésion de l'œil.",
   "comment": "Le médecin mesure l'acuité de chaque œil sans puis avec le trou sténopéique.",
   "oui": "dx:ametropie", "non": "imp:lent", "lo": "acuité corrigée", "ln": "acuité inchangée"},
 # É3D
 "q_aura": {"e": "E3D", "q": "Un scotome scintillant s'étend-il en plusieurs minutes, puis disparaît-il en moins d'une heure ?",
   "pourquoi": "Une dépression corticale envahissante progresse lentement dans le cortex occipital et donne l'aura migraineuse.",
   "comment": "Le médecin fait décrire la marche du trouble, sa durée et la céphalée qui suit, et vérifie que l'examen neurologique est normal.",
   "oui": "dx:aura", "non": "q_dalton", "lo": "aura typique", "ln": "profil absent"},
 "q_dalton": {"e": "E3D", "q": "L'altération des couleurs est-elle ancienne, stable et bilatérale chez un homme ?",
   "pourquoi": "Un défaut génétique des cônes lié à l'X donne une dyschromatopsie stable depuis l'enfance.",
   "comment": "Le médecin réalise le test d'Ishihara et interroge sur l'ancienneté du trouble.",
   "oui": "dx:dalton", "non": "imp:lent", "lo": "congénitale", "ln": "acquise"},
}

IMPASSES = {
 "aigu": {"titre": "Aucune cause de baisse aiguë ne se confirme", "texte": "Le médecin adresse le patient en ophtalmologie le jour même pour un examen à la lampe à fente et un fond d'œil dilaté."},
 "lent": {"titre": "Aucune cause ne se confirme", "texte": "Le médecin adresse le patient pour un bilan ophtalmologique complet avec champ visuel et OCT, et demande une IRM si un déficit campimétrique apparaît."},
}

SORTIES = {
 "aura": [{"q": "Le trouble dure-t-il plus d'une heure ou survient-il pour la première fois après 50 ans ?", "vers": "q_avc", "pourquoi": "Une aura atypique impose d'écarter un AVC."}],
 "dpv": [{"q": "Un voile apparaît-il ou les corps flottants se multiplient-ils ?", "vers": "q_voile", "pourquoi": "Une déchirure peut évoluer vers un décollement de rétine."}],
 "cataracte": [{"q": "La vision a-t-elle baissé brutalement ?", "vers": "q_oacr", "pourquoi": "Une cataracte ne baisse jamais brutalement la vision."}],
 "norb": [{"q": "Le patient a-t-il plus de 50 ans avec une céphalée ?", "vers": "q_horton", "pourquoi": "Une neuropathie optique ischémique artéritique impose la corticothérapie immédiate."}],
 "ametropie": [{"q": "Une baisse persiste-t-elle malgré la correction ?", "vers": "q_gcao", "pourquoi": "Une baisse non corrigée trahit une lésion de l'œil."}],
}
