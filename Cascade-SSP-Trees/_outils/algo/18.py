SSP = (18, "S1.2")
# Algorithme décisionnel du SSP S1.2 (perte de vision aiguë ou progressive) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vasculaire", "but": "Le médecin élimine d'abord l'AVC rétro-chiasmatique, l'artérite à cellules géantes et l'occlusion de l'artère centrale de la rétine, dont la fenêtre de sauvetage se compte en heures.", "entree": "q_hlh"},
 {"id": "E2", "n": "É2", "titre": "Classer la perte de vision", "but": "Le médecin sépare la perte brutale d'un œil, la perte subaiguë ou transitoire, l'atteinte de la vision centrale et la baisse lente.", "entree": "q_brutal"},
 {"id": "E3A", "n": "É3A", "titre": "Perte brutale d'un œil", "but": "Le médecin cherche un décollement de rétine, une hémorragie du vitré ou une occlusion veineuse.", "entree": "q_dr"},
 {"id": "E3B", "n": "É3B", "titre": "Perte subaiguë ou trouble transitoire", "but": "Le médecin cherche une névrite optique ou une aura migraineuse.", "entree": "q_norb"},
 {"id": "E3C", "n": "É3C", "titre": "Atteinte de la vision centrale", "but": "Le médecin cherche une DMLA, une rétinopathie diabétique ou une choriorétinopathie séreuse centrale.", "entree": "q_dmla"},
 {"id": "E3D", "n": "É3D", "titre": "Baisse lente ou rétrécissement du champ", "but": "Le médecin cherche un vice de réfraction, une cataracte, un glaucome ou une rétinopathie pigmentaire.", "entree": "q_trou"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence vasculaire ne se dessine : le médecin classe la perte de vision selon sa vitesse et sa topographie.",
 "E2>E3A": "Un œil a perdu brutalement la vision : le médecin cherche une cause rétinienne ou vitréenne.",
 "E2>E3B": "La perte s'installe en quelques jours ou reste transitoire : le médecin cherche une névrite ou une aura.",
 "E2>E3C": "La vision centrale est déformée ou tachée : le médecin cherche une maladie de la macula.",
 "E2>E3D": "La vision baisse lentement : le médecin cherche une cause optique, glaucomateuse ou héréditaire.",
 "E3A>E3B": "Aucune cause rétinienne brutale ne se confirme : le médecin cherche une névrite optique ou une aura.",
 "E3B>E3C": "Ni névrite ni aura : le médecin examine la macula.",
 "E3C>E3D": "La macula est normale : le médecin cherche une cause de baisse lente.",
}

Q = {
 # É1
 "q_hlh": {"e": "E1", "q": "La perte touche-t-elle brutalement la même moitié du champ visuel des deux yeux, ou s'accompagne-t-elle d'un déficit neurologique ?",
   "pourquoi": "Une hémianopsie latérale homonyme brutale traduit un AVC rétro-chiasmatique, à traiter en Stroke Unit.",
   "comment": "Le médecin teste le champ visuel par confrontation sur chaque œil séparément et cherche une diplopie, une dysarthrie ou un déficit moteur.",
   "oui": "dx:dx15", "non": "q_horton", "lo": "hémianopsie", "ln": "un seul œil"},
 "q_horton": {"e": "E1", "q": "Un patient de plus de 50 ans a-t-il une céphalée temporale, une claudication de la mâchoire ou des amauroses fugaces avant la perte visuelle ?",
   "pourquoi": "L'artérite à cellules géantes occlut les artères du nerf optique et menace l'autre œil ; elle contre-indique la thrombolyse.",
   "comment": "Le médecin palpe les artères temporales, interroge sur la mastication et l'état général et dose VS et CRP sans retarder la méthylprednisolone.",
   "oui": "dx:dx12", "non": "q_oacr", "lo": "signes de Horton", "ln": "pas de signe"},
 "q_oacr": {"e": "E1", "q": "La vision d'un œil s'est-elle effondrée brutalement et sans douleur, avec un déficit pupillaire afférent ?",
   "pourquoi": "Une occlusion de l'artère centrale de la rétine tue la rétine interne en quelques heures et annonce un AVC.",
   "comment": "Le médecin mesure l'acuité, cherche le déficit pupillaire afférent à la lampe et la tache rouge cerise au fond d'œil, puis alerte le 144.",
   "oui": "dx:dx11", "non": "q_brutal", "lo": "occlusion artérielle", "ln": "perte partielle"},
 # É2
 "q_brutal": {"e": "E2", "q": "Un œil a-t-il perdu la vision brutalement, en quelques minutes ou heures, avec des éclairs, des corps flottants ou au réveil ?",
   "pourquoi": "Une perte brutale d'un œil désigne la rétine ou le vitré, qui demandent un examen le jour même.",
   "comment": "Le médecin fait dater le début et décrire les phénomènes visuels, puis demande un fond d'œil dilaté.",
   "oui": "q_dr", "non": "q_subaig", "lo": "brutale", "ln": "progressive"},
 "q_subaig": {"e": "E2", "q": "La vision a-t-elle baissé en quelques jours avec douleur aux mouvements de l'œil, ou le trouble visuel est-il transitoire et scintillant ?",
   "pourquoi": "Une perte subaiguë douloureuse évoque le nerf optique, et un trouble transitoire scintillant le cortex.",
   "comment": "Le médecin fait décrire l'évolution, demande si les mouvements de l'œil font mal et si le trouble disparaît en quelques minutes.",
   "oui": "q_norb", "non": "q_central", "lo": "subaiguë ou transitoire", "ln": "lente"},
 "q_central": {"e": "E2", "q": "Le patient voit-il les lignes droites déformées ou une tache au centre de la vision ?",
   "pourquoi": "Des métamorphopsies ou un scotome central désignent la macula.",
   "comment": "Le médecin fait regarder la grille d'Amsler œil par œil.",
   "oui": "q_dmla", "non": "q_trou", "lo": "atteinte centrale", "ln": "vision centrale nette"},
 # É3A
 "q_dr": {"e": "E3A", "q": "Des éclairs lumineux et une pluie de corps flottants ont-ils précédé une ombre en rideau qui progresse ?",
   "pourquoi": "Le vitré qui se décolle déchire la rétine, puis le liquide la soulève ; la macula encore attachée impose la chirurgie dans les 24 heures.",
   "comment": "Le médecin teste le champ visuel par confrontation et fait examiner le fond d'œil dilaté le jour même.",
   "oui": "dx:dx13", "non": "q_hiv", "lo": "décollement", "ln": "pas de rideau"},
 "q_hiv": {"e": "E3A", "q": "Le fond d'œil est-il invisible derrière un voile rouge ou des taches noires apparues brutalement ?",
   "pourquoi": "Le sang dans le vitré masque la rétine et peut cacher un décollement.",
   "comment": "Le médecin observe le reflet pupillaire et demande une échographie B en urgence.",
   "oui": "dx:dx14", "non": "q_ovcr", "lo": "hémorragie du vitré", "ln": "fond d'œil visible"},
 "q_ovcr": {"e": "E3A", "q": "La vision d'un œil est-elle floue au réveil, sans douleur, avec des hémorragies rétiniennes en flammèches ?",
   "pourquoi": "La thrombose de la veine rétinienne fait fuir les capillaires et gonfler la macula.",
   "comment": "Le médecin fait examiner le fond d'œil, mesure la pression artérielle et la glycémie et cherche un glaucome.",
   "oui": "dx:dx7", "non": "q_norb", "lo": "occlusion veineuse", "ln": "fond d'œil sans hémorragie"},
 # É3B
 "q_norb": {"e": "E3B", "q": "Un adulte jeune a-t-il perdu la vision d'un œil en quelques jours, avec une douleur aux mouvements de l'œil et des couleurs délavées ?",
   "pourquoi": "Une démyélinisation du nerf optique bloque la conduction ; elle peut révéler une sclérose en plaques.",
   "comment": "Le médecin cherche le déficit pupillaire afférent relatif, teste la vision des couleurs et demande l'IRM cérébrale et orbitaire.",
   "oui": "dx:dx6", "non": "q_aura", "lo": "névrite optique", "ln": "pas de douleur"},
 "q_aura": {"e": "E3B", "q": "Une ligne brisée lumineuse s'étend-elle progressivement dans le champ des deux yeux, puis disparaît-elle avant une céphalée ?",
   "pourquoi": "L'onde de dépression corticale progresse lentement et produit un phénomène positif, contrairement à l'AIT brutal et négatif.",
   "comment": "Le médecin fait décrire la forme, la durée et l'extension du phénomène et la céphalée qui suit.",
   "oui": "dx:dx8", "non": "q_central", "lo": "aura migraineuse", "ln": "pas de scintillement"},
 # É3C
 "q_dmla": {"e": "E3C", "q": "Un patient âgé voit-il les lignes ondulées ou une tache centrale, avec des drusen ou une hémorragie maculaire ?",
   "pourquoi": "Les néovaisseaux choroïdiens de la DMLA exsudative fuient et saignent sous la macula ; les anti-VEGF précoces stabilisent la vision.",
   "comment": "Le médecin teste la grille d'Amsler et adresse pour OCT dans les jours qui suivent.",
   "oui": "dx:dx2", "non": "q_rd", "lo": "DMLA", "ln": "pas de drusen"},
 "q_rd": {"e": "E3C", "q": "Le patient est-il diabétique de longue date, avec une vision floue de près ?",
   "pourquoi": "L'œdème maculaire diabétique et la rétinopathie proliférante menacent la vision et se traitent par anti-VEGF et laser.",
   "comment": "Le médecin interroge sur le diabète et l'HbA1c et fait examiner le fond d'œil dilaté avec OCT.",
   "oui": "dx:dx5", "non": "q_crsc", "lo": "rétinopathie diabétique", "ln": "pas de diabète"},
 "q_crsc": {"e": "E3C", "q": "Un homme jeune stressé ou sous corticoïdes voit-il flou au centre, avec des objets plus petits ?",
   "pourquoi": "L'excès de cortisol rend la choroïde perméable et soulève la rétine maculaire.",
   "comment": "Le médecin interroge sur le stress et les corticoïdes, y compris inhalés ou locaux, et adresse pour OCT.",
   "oui": "dx:dx9", "non": "q_trou", "lo": "CRSC", "ln": "pas de facteur"},
 # É3D
 "q_trou": {"e": "E3D", "q": "La vision floue s'améliore-t-elle nettement au trou sténopéique ?",
   "pourquoi": "Un trou sténopéique corrige une erreur de réfraction ; une absence d'amélioration impose de chercher une cause organique.",
   "comment": "Le médecin mesure l'acuité avec et sans trou sténopéique sur chaque œil.",
   "oui": "dx:dx3", "non": "q_cata", "lo": "vice de réfraction", "ln": "pas d'amélioration"},
 "q_cata": {"e": "E3D", "q": "Un patient âgé est-il ébloui la nuit, avec une baisse lente de la vision et un reflet pupillaire terne ?",
   "pourquoi": "Le cristallin opacifié diffuse la lumière ; la baisse reste lente, jamais brutale.",
   "comment": "Le médecin observe le reflet rouge à l'ophtalmoscope et adresse pour un examen à la lampe à fente.",
   "oui": "dx:dx1", "non": "q_glauc", "lo": "cataracte", "ln": "cristallin clair"},
 "q_glauc": {"e": "E3D", "q": "Le champ visuel périphérique se rétrécit-il sans douleur, avec une papille excavée ou une pression intraoculaire élevée ?",
   "pourquoi": "La pression intraoculaire tue lentement les fibres du nerf optique sans symptôme précoce.",
   "comment": "Le médecin teste le champ visuel par confrontation, examine la papille et adresse pour tonométrie et champ visuel automatisé.",
   "oui": "dx:dx4", "non": "q_rp", "lo": "glaucome", "ln": "papille normale"},
 "q_rp": {"e": "E3D", "q": "Le patient voit-il mal la nuit depuis l'enfance, avec un champ visuel qui se rétrécit et des antécédents familiaux ?",
   "pourquoi": "La dégénérescence des bâtonnets fait perdre la vision nocturne et périphérique avant la vision centrale.",
   "comment": "Le médecin interroge sur la vision nocturne et la famille, et adresse pour électrorétinogramme.",
   "oui": "dx:dx10", "non": "imp:baisse", "lo": "rétinopathie pigmentaire", "ln": "aucun profil"},
}

IMPASSES = {
 "baisse": {"titre": "La baisse de vision reste inexpliquée", "texte": "Le médecin adresse en ophtalmologie pour un examen complet avec OCT et champ visuel, puis demande une IRM des voies optiques si l'examen oculaire reste normal."},
}

SORTIES = {
 "dx1": [{"q": "La vision a-t-elle baissé brutalement ?", "vers": "q_brutal", "pourquoi": "Une baisse visuelle brutale n'est jamais expliquée par une cataracte sénile et impose un autre diagnostic."}],
 "dx3": [{"q": "Des éclairs lumineux apparaissent-ils chez un myope fort ?", "vers": "q_dr", "pourquoi": "Des phosphènes chez le myope fort imposent un fond d'œil dilaté pour une déchirure rétinienne."}],
 "dx8": [{"q": "Le trouble est-il brutal et négatif, dure-t-il plus de 60 minutes ou survient-il pour la première fois après 50 ans ?", "vers": "q_hlh", "pourquoi": "Un trouble brutal, prolongé ou tardif évoque un AVC ou un Horton plutôt qu'une aura."}],
 "dx6": [{"q": "Le patient a-t-il plus de 50 ans, ou la perte visuelle est-elle indolore ?", "vers": "q_horton", "pourquoi": "Une perte indolore après 50 ans oriente vers une neuropathie ischémique et impose d'exclure une artérite à cellules géantes."}],
}
