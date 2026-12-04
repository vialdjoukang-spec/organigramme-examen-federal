SSP = (110, "S8.6")
# Algorithme décisionnel du SSP S8.6 (corps étrangers) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin écarte d'abord l'asphyxie, la pile bouton, la perforation, la rupture de sachet et l'œil perforé, car chacune tue ou mutile en quelques heures.", "entree": "q_larynx"},
 {"id": "E2", "n": "É2", "titre": "Classer le corps étranger selon sa voie d'entrée", "but": "Le médecin range le corps étranger selon la voie par laquelle il est entré, car chaque voie a ses pièges et son geste d'extraction.", "entree": "q_avale"},
 {"id": "E3A", "n": "É3A", "titre": "Corps étranger avalé : œsophage ou estomac", "but": "Le médecin distingue un objet bloqué dans l'œsophage d'un objet qui a franchi le cardia.", "entree": "q_oesophage"},
 {"id": "E3B", "n": "É3B", "titre": "Voies aériennes et ORL", "but": "Le médecin cherche un corps étranger bronchique méconnu, puis un objet du nez ou de l'oreille.", "entree": "q_bronche"},
 {"id": "E3C", "n": "É3C", "titre": "Œil et peau", "but": "Le médecin juge la profondeur de l'objet et choisit l'extraction au cabinet ou l'avis spécialisé.", "entree": "q_cornee"},
 {"id": "E3D", "n": "É3D", "titre": "Cavités et sites cachés", "but": "Le médecin pense au corps étranger devant des pertes chez une fillette ou une masse après une chirurgie.", "entree": "q_vagin"},
]

PASSAGES = {
 "E1>E2": "Aucune menace vitale ne se dessine : le médecin identifie maintenant la voie d'entrée du corps étranger.",
 "E2>E3A": "L'objet a été avalé : le médecin le localise dans l'œsophage ou plus bas.",
 "E2>E3B": "L'objet a été inhalé ou introduit dans le nez ou l'oreille : le médecin le cherche dans les voies aériennes et ORL.",
 "E2>E3C": "L'objet est fiché dans l'œil ou dans la peau : le médecin juge sa profondeur.",
 "E2>E3D": "Aucune voie habituelle n'explique les symptômes : le médecin cherche un corps étranger caché dans une cavité ou après une chirurgie.",
}

Q = {
 # É1
 "q_larynx": {"e": "E1", "q": "Le patient s'étouffe-t-il brutalement, sans pouvoir parler, tousser ni respirer ?",
   "pourquoi": "Un objet bloqué dans le larynx ou la trachée arrête toute ventilation, et l'hypoxie tue en quelques minutes.",
   "comment": "Le médecin applique sans aucun examen les tapes dans le dos puis les compressions abdominales, ou thoraciques chez le nourrisson, et appelle le 144.",
   "oui": "dx:larynx", "non": "q_pile", "lo": "obstruction complète", "ln": "respire"},
 "q_pile": {"e": "E1", "q": "Une pile bouton a-t-elle pu être avalée ?",
   "pourquoi": "La pile produit un courant qui brûle la paroi de l'œsophage en quelques heures, jusqu'à la perforation de l'aorte.",
   "comment": "Le médecin demande une radiographie du cou au ventre, cherche le double contour de la pile et organise l'endoscopie en moins de deux heures, quel que soit le jeûne ; une pile dans le nez ou l'oreille impose aussi l'extraction urgente par l'ORL.",
   "oui": "dx:pile", "non": "q_perforation", "lo": "pile bouton", "ln": "pas de pile"},
 "q_perforation": {"e": "E1", "q": "Après l'ingestion d'un objet pointu ou de plusieurs aimants, le ventre est-il contracturé, ou un emphysème du cou apparaît-il ?",
   "pourquoi": "Un objet pointu ou deux aimants qui s'attirent à travers deux anses percent la paroi digestive.",
   "comment": "Le médecin palpe l'abdomen et le cou, demande une radiographie à la recherche d'un pneumopéritoine et appelle le chirurgien.",
   "oui": "dx:perforation", "non": "q_bodypacking", "lo": "perforation", "ln": "ventre souple"},
 "q_bodypacking": {"e": "E1", "q": "Un transporteur de sachets de drogue devient-il agité, hyperthermique ou comateux ?",
   "pourquoi": "Un sachet qui se rompt libère une dose massive de drogue dans l'intestin.",
   "comment": "Le médecin reconnaît un toxidrome, monitore le patient, donne l'antidote d'un opiacé et appelle le chirurgien pour une rupture de cocaïne.",
   "oui": "dx:bodypacking", "non": "q_globe", "lo": "sachet rompu", "ln": "pas de sachet"},
 "q_globe": {"e": "E1", "q": "Le signe de Seidel est-il positif, ou la pupille prend-elle une forme de goutte d'eau ?",
   "pourquoi": "Une fuite d'humeur aqueuse ou une pupille déformée signent un globe perforé, et une pression sur l'œil ferait sortir son contenu.",
   "comment": "Le médecin instille de la fluorescéine, observe la pupille sans appuyer sur l'œil, pose une coque rigide et appelle l'ophtalmologue.",
   "oui": "dx:globe", "non": "q_avale", "lo": "globe perforé", "ln": "globe fermé"},
 # É2
 "q_avale": {"e": "E2", "q": "Le corps étranger a-t-il été avalé ?",
   "pourquoi": "Un objet avalé s'arrête aux rétrécissements de l'œsophage ou passe dans l'estomac, et sa position décide de l'endoscopie.",
   "comment": "Le médecin fait décrire l'objet, l'heure de l'ingestion et les symptômes, puis demande une radiographie si l'objet est radio-opaque.",
   "oui": "q_oesophage", "non": "q_orl", "lo": "avalé", "ln": "non avalé"},
 "q_orl": {"e": "E2", "q": "Le corps étranger a-t-il pu être inhalé, ou introduit dans le nez ou dans l'oreille ?",
   "pourquoi": "Les voies aériennes et ORL cachent des objets qui provoquent une infection chronique d'un seul côté.",
   "comment": "Le médecin interroge sur un épisode d'étouffement, une odeur ou un écoulement unilatéral et examine le nez et les oreilles.",
   "oui": "q_bronche", "non": "q_cutane", "lo": "voies aériennes ou ORL", "ln": "autre voie"},
 "q_cutane": {"e": "E2", "q": "L'objet est-il fiché dans l'œil ou dans la peau ?",
   "pourquoi": "La profondeur de l'objet décide de l'extraction au cabinet ou de l'avis spécialisé.",
   "comment": "Le médecin inspecte l'œil et la peau, recherche une plaie d'entrée et palpe autour de l'objet.",
   "oui": "q_cornee", "non": "q_vagin", "lo": "œil ou peau", "ln": "site caché"},
 # É3A
 "q_oesophage": {"e": "E3A", "q": "Le patient est-il incapable d'avaler sa salive après un repas de viande ou après l'ingestion ?",
   "pourquoi": "Un bol alimentaire ou un objet bloqué dans l'œsophage empêche la salive de passer, et la paroi s'ulcère.",
   "comment": "Le médecin observe si le patient crache sa salive et organise l'endoscopie, qui recherche aussi une œsophagite à éosinophiles.",
   "oui": "dx:oesophage", "non": "q_estomac", "lo": "impaction", "ln": "avale"},
 "q_estomac": {"e": "E3A", "q": "L'objet unique et mousse, sans aimants multiples, est-il situé sous le diaphragme chez un patient sans symptôme ?",
   "pourquoi": "Un objet mousse qui a franchi le cardia traverse le plus souvent l'intestin seul.",
   "comment": "Le médecin localise l'objet à la radiographie, rassure et surveille les selles et l'apparition de douleurs.",
   "oui": "dx:estomac", "non": "imp:digestif", "lo": "surveillance", "ln": "aucun profil"},
 # É3B
 "q_bronche": {"e": "E3B", "q": "Le patient présente-t-il une toux chronique, une pneumonie qui récidive au même endroit ou des sibilants d'un seul côté ?",
   "pourquoi": "Un objet bloqué dans une bronche passe inaperçu, puis il infecte le poumon en aval de façon répétée.",
   "comment": "Le médecin ausculte les deux champs, recherche un épisode d'étouffement oublié et demande une radiographie en inspiration et en expiration, puis une bronchoscopie.",
   "oui": "dx:bronche", "non": "q_nez", "lo": "objet bronchique", "ln": "poumons symétriques"},
 "q_nez": {"e": "E3B", "q": "Un enfant présente-t-il une rhinorrhée fétide d'un seul côté ?",
   "pourquoi": "Un objet oublié dans une narine s'infecte et produit un écoulement fétide unilatéral.",
   "comment": "Le médecin examine la narine à la lumière et extrait l'objet par pression positive ou avec une pince.",
   "oui": "dx:nez", "non": "q_oreille", "lo": "objet nasal", "ln": "nez libre"},
 "q_oreille": {"e": "E3B", "q": "Un objet est-il visible dans le conduit auditif externe ?",
   "pourquoi": "Un objet du conduit s'extrait doucement, sauf une pile bouton ou un tympan perforé, qui demandent l'ORL.",
   "comment": "Le médecin examine le conduit à l'otoscope, vérifie le tympan et extrait l'objet par lavage ou à la curette.",
   "oui": "dx:oreille", "non": "imp:orl", "lo": "objet auriculaire", "ln": "aucun profil"},
 # É3C
 "q_cornee": {"e": "E3C", "q": "Le patient ressent-il un grain de sable dans l'œil après un meulage, avec une acuité normale et un Seidel négatif ?",
   "pourquoi": "Une particule projetée se fixe dans l'épithélium de la cornée sans traverser le globe.",
   "comment": "Le médecin mesure l'acuité, retourne la paupière, instille de la fluorescéine et retire la particule.",
   "oui": "dx:cornee", "non": "q_hamecon", "lo": "particule superficielle", "ln": "œil indemne"},
 "q_hamecon": {"e": "E3C", "q": "Un hameçon est-il fiché dans la peau, hors de l'œil ?",
   "pourquoi": "L'ardillon de l'hameçon empêche de le retirer par simple traction.",
   "comment": "Le médecin anesthésie localement et retire l'hameçon par poussée et section ou par la technique du fil.",
   "oui": "dx:hamecon", "non": "q_echarde", "lo": "hameçon", "ln": "pas d'hameçon"},
 "q_echarde": {"e": "E3C", "q": "Une écharde superficielle reste-t-elle sous la peau, sans signe d'infection profonde ?",
   "pourquoi": "Une écharde superficielle s'extrait au cabinet, alors qu'une infection profonde demande une exploration.",
   "comment": "Le médecin palpe le trajet, recherche une rougeur qui s'étend et extrait l'écharde sous anesthésie locale.",
   "oui": "dx:echarde", "non": "imp:peau", "lo": "écharde simple", "ln": "aucun profil"},
 # É3D
 "q_vagin": {"e": "E3D", "q": "Une fillette présente-t-elle des pertes vaginales malodorantes ou sanglantes ?",
   "pourquoi": "Un objet introduit dans le vagin s'infecte et produit des pertes, et il peut aussi révéler un abus.",
   "comment": "Le médecin examine la vulve en position genu-pectorale, lave le vagin au sérum et pense à un abus sexuel.",
   "oui": "dx:vagin", "non": "q_textilome", "lo": "objet vaginal", "ln": "pas de pertes"},
 "q_textilome": {"e": "E3D", "q": "Une masse, un abcès ou une fistule sont-ils apparus après une chirurgie ?",
   "pourquoi": "Une compresse oubliée provoque une réaction inflammatoire ou un abcès, parfois des années après.",
   "comment": "Le médecin relit le protocole opératoire et demande une imagerie qui montre le marqueur radio-opaque.",
   "oui": "dx:textilome", "non": "imp:cache", "lo": "compresse oubliée", "ln": "aucun profil"},
}

IMPASSES = {
 "digestif": {"titre": "La position de l'objet reste incertaine", "texte": "Le médecin demande une radiographie ou un scanner et discute l'endoscopie avec le gastro-entérologue."},
 "orl": {"titre": "Aucun corps étranger ORL ne se confirme", "texte": "Le médecin adresse le patient en ORL ou en pneumologie pour une endoscopie si le doute persiste."},
 "peau": {"titre": "La profondeur de l'objet reste incertaine", "texte": "Le médecin demande une échographie ou une radiographie et adresse le patient au chirurgien."},
 "cache": {"titre": "Aucun corps étranger caché ne se confirme", "texte": "Le médecin reprend l'anamnèse, recherche une autre cause des symptômes et demande une imagerie ciblée."},
}

SORTIES = {
 "estomac": [{"q": "Une douleur abdominale, des vomissements ou du sang dans les selles apparaissent-ils ?", "vers": "q_perforation", "pourquoi": "Un objet qui reste bloqué peut perforer ou obstruer l'intestin."}],
 "cornee": [{"q": "La particule a-t-elle été projetée à grande vitesse par un outil métallique ?", "vers": "q_globe", "pourquoi": "Une projection à grande vitesse peut perforer le globe malgré un examen rassurant."}],
 "oreille": [{"q": "L'objet est-il une pile bouton ?", "vers": "q_pile", "pourquoi": "Une pile bouton brûle les tissus et impose l'extraction urgente."}],
 "nez": [{"q": "L'objet est-il une pile bouton ou un aimant ?", "vers": "q_pile", "pourquoi": "Une pile ou des aimants nécrosent la cloison et imposent l'extraction urgente."}],
}
