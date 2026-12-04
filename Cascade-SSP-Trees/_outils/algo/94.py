SSP = (94, "S6.9")
# Algorithme décisionnel du SSP S6.9 (rougeur cutanée localisée ou diffuse, rougeur des muqueuses) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin élimine d'abord l'anaphylaxie, le choc toxique et l'érythrodermie, qui tuent par collapsus, défaillance d'organe ou perte de la barrière cutanée.", "entree": "q_anaph"},
 {"id": "E2", "n": "É2", "titre": "Classer la rougeur selon son étendue et sa forme", "but": "Le médecin sépare l'exanthème diffus, la rougeur du visage, les lésions figurées et l'éruption chronique du tronc ou des plis.", "entree": "q_exantheme"},
 {"id": "E3A", "n": "É3A", "titre": "Exanthème diffus aigu", "but": "Le médecin cherche une fièvre éruptive contagieuse avant de conclure à un exanthème bénin.", "entree": "q_rougeole"},
 {"id": "E3B", "n": "É3B", "titre": "Lésions figurées ou nodulaires", "but": "Le médecin lit la forme des lésions : cocarde, anneau, nouure ou plaque fugace.", "entree": "q_cocarde"},
 {"id": "E3C", "n": "É3C", "titre": "Rougeur du visage", "but": "Le médecin écarte d'abord une infection proche de l'œil, puis une maladie de système, avant de conclure à une rosacée.", "entree": "q_face"},
 {"id": "E3D", "n": "É3D", "titre": "Éruption du tronc ou des plis", "but": "Le médecin sépare le pityriasis rosé de l'intertrigo.", "entree": "q_medaillon"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence vitale ne se dessine : le médecin classe la rougeur selon son étendue et sa forme.",
 "E2>E3A": "L'éruption est diffuse et récente : le médecin cherche une fièvre éruptive.",
 "E2>E3B": "Les lésions dessinent des cocardes, des anneaux, des nouures ou des plaques mobiles : le médecin lit leur forme.",
 "E2>E3C": "La rougeur siège surtout au visage : le médecin cherche une infection, une maladie de système ou une rosacée.",
 "E2>E3D": "La rougeur touche le tronc ou les plis sans forme particulière : le médecin sépare pityriasis rosé et intertrigo.",
}

Q = {
 # É1
 "q_anaph": {"e": "E1", "q": "L'urticaire ou la rougeur s'accompagne-t-elle de dyspnée, d'un gonflement de la langue ou de la gorge, ou d'une hypotension ?",
   "pourquoi": "La libération massive d'histamine dilate les vaisseaux, fait fuir le plasma et ferme les voies aériennes en quelques minutes.",
   "comment": "Le médecin écoute la voix et la respiration, mesure la pression et injecte l'adrénaline IM dans la cuisse sans attendre ; il appelle le 144.",
   "oui": "dx:anaphylaxie", "non": "q_choctox", "lo": "signes systémiques", "ln": "peau seule"},
 "q_choctox": {"e": "E1", "q": "Une fièvre élevée s'accompagne-t-elle d'un érythème diffus et d'une hypotension ?",
   "pourquoi": "Une toxine staphylococcique ou streptococcique agit comme superantigène et provoque un choc avec défaillance de plusieurs organes.",
   "comment": "Le médecin mesure la pression, recherche un tampon, une plaie ou un corps étranger et l'enlève, puis prélève des hémocultures.",
   "oui": "dx:choctox", "non": "q_erythro", "lo": "choc fébrile", "ln": "pas de choc"},
 "q_erythro": {"e": "E1", "q": "La rougeur squameuse couvre-t-elle presque tout le corps ?",
   "pourquoi": "Une peau entièrement enflammée perd chaleur, eau et protéines et laisse entrer les bactéries.",
   "comment": "Le médecin estime la surface atteinte, prend la température et recherche un psoriasis, un eczéma, un médicament ou un lymphome.",
   "oui": "dx:erythrodermie", "non": "q_exantheme", "lo": "érythrodermie", "ln": "rougeur partielle"},
 # É2
 "q_exantheme": {"e": "E2", "q": "La rougeur est-elle une éruption diffuse apparue en quelques jours ?",
   "pourquoi": "Un exanthème diffus et récent oriente vers un virus, une toxine bactérienne ou un médicament.",
   "comment": "Le médecin note le début, l'ordre d'extension, la fièvre et les médicaments récents.",
   "oui": "q_rougeole", "non": "q_visage", "lo": "exanthème", "ln": "rougeur limitée"},
 "q_visage": {"e": "E2", "q": "La rougeur siège-t-elle surtout sur le visage ?",
   "pourquoi": "Le visage concentre l'érysipèle de la face, le lupus et la rosacée, qui exigent des conduites très différentes.",
   "comment": "Le médecin observe la répartition sur le front, les joues, le nez et les paupières.",
   "oui": "q_face", "non": "q_figure", "lo": "visage", "ln": "autre siège"},
 "q_figure": {"e": "E2", "q": "Les lésions forment-elles des cocardes, des anneaux, des nodules ou des plaques en relief qui se déplacent ?",
   "pourquoi": "La forme des lésions reflète leur mécanisme : réaction immune en cible, infection qui s'étend, inflammation de l'hypoderme ou œdème du derme.",
   "comment": "Le médecin palpe les lésions, mesure leur diamètre et marque leur bord pour suivre l'évolution.",
   "oui": "q_cocarde", "non": "q_medaillon", "lo": "lésions figurées", "ln": "rougeur sans forme"},
 # É3A
 "q_rougeole": {"e": "E3A", "q": "Un patient non vacciné a-t-il une fièvre élevée avec toux, rhinite et conjonctivite, puis un exanthème qui descend depuis le visage ?",
   "pourquoi": "La rougeole est très contagieuse par voie aérienne et expose à la pneumonie et à l'encéphalite.",
   "comment": "Le médecin isole le patient, cherche le signe de Köplik, vérifie le statut vaccinal et déclare le cas au médecin cantonal.",
   "oui": "dx:rougeole", "non": "q_scarlatine", "lo": "catarrhe et fièvre", "ln": "pas de catarrhe"},
 "q_scarlatine": {"e": "E3A", "q": "Une angine s'accompagne-t-elle d'un exanthème rugueux sans intervalle de peau saine et d'une langue framboisée ?",
   "pourquoi": "Une toxine du streptocoque A produit un exanthème typique et expose au rhumatisme articulaire aigu.",
   "comment": "Le médecin examine la gorge et la langue, fait un test rapide streptococcique et traite par amoxicilline.",
   "oui": "dx:scarlatine", "non": "q_mp", "lo": "angine + exanthème", "ln": "pas d'angine"},
 "q_mp": {"e": "E3A", "q": "L'exanthème maculo-papuleux est-il apparu sans fièvre élevée, sans atteinte des muqueuses et sans douleur cutanée ?",
   "pourquoi": "Un exanthème viral ou médicamenteux sans signe de gravité guérit avec l'arrêt du produit suspect.",
   "comment": "Le médecin recherche œdème facial, fièvre, douleur cutanée, décollement et atteinte muqueuse, puis arrête le médicament suspect.",
   "oui": "dx:exantheme", "non": "imp:gravite", "lo": "exanthème simple", "ln": "signe de gravité"},
 # É3B
 "q_cocarde": {"e": "E3B", "q": "Des cocardes à trois zones siègent-elles aux extrémités, avec des érosions des muqueuses, après un herpès ?",
   "pourquoi": "Une réaction immune au virus herpès dessine des cibles typiques et peut atteindre la bouche et les yeux.",
   "comment": "Le médecin compte les zones de la cocarde, examine la bouche et les yeux et recherche un herpès récent.",
   "oui": "dx:ep", "non": "q_migrant", "lo": "cocardes", "ln": "pas de cocarde"},
 "q_migrant": {"e": "E3B", "q": "Un anneau rouge de plus de 5 cm s'étend-il lentement après une piqûre de tique ?",
   "pourquoi": "Borrelia diffuse dans la peau à partir de la piqûre et dessine un anneau qui s'agrandit.",
   "comment": "Le médecin mesure l'anneau, retrouve la piqûre et traite par doxycycline sans attendre la sérologie.",
   "oui": "dx:lyme", "non": "q_nouures", "lo": "anneau migrant", "ln": "pas d'anneau"},
 "q_nouures": {"e": "E3B", "q": "Des nodules rouges, chauds et douloureux siègent-ils sur les deux faces antérieures des jambes ?",
   "pourquoi": "Une inflammation de l'hypoderme répond à une infection, une sarcoïdose ou une MICI.",
   "comment": "Le médecin palpe les nouures et demande un frottis de gorge, une radiographie du thorax et recherche une MICI.",
   "oui": "dx:noueux", "non": "q_fugace", "lo": "nouures", "ln": "pas de nouure"},
 "q_fugace": {"e": "E3B", "q": "Les plaques en relief démangent-elles et disparaissent-elles en moins de 24 heures pour réapparaître ailleurs ?",
   "pourquoi": "Les mastocytes libèrent de l'histamine, qui crée un œdème du derme fugace et migrateur.",
   "comment": "Le médecin entoure une plaque au feutre et vérifie le lendemain qu'elle a disparu.",
   "oui": "dx:urticaire", "non": "imp:figure", "lo": "plaques fugaces", "ln": "lésions fixes"},
 # É3C
 "q_face": {"e": "E3C", "q": "Un placard rouge, chaud et fébrile siège-t-il sur le visage, près de l'œil ?",
   "pourquoi": "Une infection de la face peut gagner l'orbite et le sinus caverneux.",
   "comment": "Le médecin teste les mouvements oculaires, l'acuité visuelle et la douleur à la mobilisation de l'œil.",
   "oui": "dx:visage", "non": "q_papillon", "lo": "placard fébrile", "ln": "pas de fièvre"},
 "q_papillon": {"e": "E3C", "q": "Un érythème des pommettes épargne-t-il les sillons nasogéniens, ou un érythème périunguéal s'accompagne-t-il de faiblesse musculaire ?",
   "pourquoi": "Le lupus et la dermatomyosite donnent des rougeurs photosensibles qui révèlent une maladie de système.",
   "comment": "Le médecin teste la force des racines des membres et dose anticorps antinucléaires et CK.",
   "oui": "dx:lupus", "non": "q_rosacee", "lo": "érythème systémique", "ln": "pas de signe"},
 "q_rosacee": {"e": "E3C", "q": "La rougeur centrale du visage s'accompagne-t-elle de bouffées, de télangiectasies et de papules sans comédons ?",
   "pourquoi": "Une instabilité vasomotrice et une inflammation du follicule entretiennent la rougeur du centre du visage.",
   "comment": "Le médecin recherche les déclencheurs (chaleur, alcool, épices) et vérifie l'absence de comédons.",
   "oui": "dx:rosacee", "non": "imp:visage", "lo": "flushes", "ln": "aucun profil"},
 # É3D
 "q_medaillon": {"e": "E3D", "q": "Un médaillon isolé a-t-il précédé de petites plaques ovales disposées sur le tronc en sapin ?",
   "pourquoi": "Une réaction probablement virale donne une éruption typique qui guérit seule en quelques semaines.",
   "comment": "Le médecin recherche le médaillon initial et examine les paumes, les plantes et la bouche pour exclure une syphilis.",
   "oui": "dx:rose", "non": "q_plis", "lo": "médaillon", "ln": "pas de médaillon"},
 "q_plis": {"e": "E3D", "q": "La rougeur vernissée des plis s'accompagne-t-elle de petites pustules satellites ?",
   "pourquoi": "L'humidité et la macération favorisent Candida, qui donne une rougeur luisante avec des pustules en périphérie.",
   "comment": "Le médecin examine les plis, recherche un diabète et prélève pour examen mycologique.",
   "oui": "dx:intertrigo", "non": "imp:figure", "lo": "pustules satellites", "ln": "aucun profil"},
}

IMPASSES = {
 "gravite": {"titre": "L'exanthème présente un signe de gravité", "texte": "Le médecin arrête tout médicament suspect, dose hémogramme, éosinophiles et transaminases et adresse le patient en urgence au dermatologue pour exclure un DRESS ou une nécrolyse."},
 "figure": {"titre": "La rougeur reste inexpliquée", "texte": "Le médecin biopsie une lésion persistante et demande une sérologie syphilis et un bilan inflammatoire."},
 "visage": {"titre": "Aucune cause de rougeur faciale ne se confirme", "texte": "Le médecin recherche une dermite de contact ou séborrhéique et adresse au dermatologue si la rougeur persiste."},
}

SORTIES = {
 "urticaire": [{"q": "Une gêne respiratoire, un gonflement de la gorge ou un malaise apparaissent-ils ?", "vers": "q_anaph", "pourquoi": "Une urticaire peut évoluer vers une anaphylaxie."}],
 "exantheme": [{"q": "Une fièvre, un œdème du visage, une douleur cutanée ou une atteinte muqueuse apparaissent-ils ?", "vers": "imp:gravite", "pourquoi": "Un exanthème bénin peut annoncer un DRESS ou une nécrolyse."}],
 "rose": [{"q": "Les paumes et les plantes sont-elles atteintes ?", "vers": "imp:figure", "pourquoi": "Une atteinte palmo-plantaire impose d'exclure une syphilis secondaire."}],
 "rosacee": [{"q": "La rougeur épargne-t-elle les sillons et augmente-t-elle au soleil avec des douleurs articulaires ?", "vers": "q_papillon", "pourquoi": "Un lupus peut imiter une rosacée."}],
 "scarlatine": [{"q": "Une hypotension apparaît-elle ?", "vers": "q_choctox", "pourquoi": "Un streptocoque toxinogène peut provoquer un choc toxique."}],
}
