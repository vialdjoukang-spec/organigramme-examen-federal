SSP = (89, "S6.4")
# Algorithme décisionnel du SSP S6.4 (plaie infectée, retard de cicatrisation, ulcères cutanés) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin élimine d'abord l'infection nécrosante, le tétanos et le pied diabétique septique, qui tuent ou font amputer en quelques heures.", "entree": "q_fasciite"},
 {"id": "E2", "n": "É2", "titre": "Classer la plaie selon son âge et son siège", "but": "Le médecin sépare la plaie aiguë infectée de l'ulcère chronique, puis range l'ulcère selon son siège.", "entree": "q_aigu"},
 {"id": "E3A", "n": "É3A", "titre": "Plaie aiguë infectée", "but": "Le médecin identifie la porte d'entrée et l'extension de l'infection.", "entree": "q_morsure"},
 {"id": "E3B", "n": "É3B", "titre": "Ulcère de jambe : artère, artériole ou veine", "but": "Le médecin mesure l'IPS avant toute compression et situe l'ulcère.", "entree": "q_ips"},
 {"id": "E3C", "n": "É3C", "titre": "Ulcère du pied ou d'une zone d'appui", "but": "Le médecin cherche une neuropathie ou une pression prolongée, qui imposent la décharge.", "entree": "q_mpp"},
 {"id": "E3D", "n": "É3D", "titre": "Ulcère atypique ou qui résiste", "but": "Le médecin écarte un pyoderma, une mycobactérie ou un cancer avant d'accuser la cicatrisation.", "entree": "q_pyoderma"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence vitale ne se dessine : le médecin classe la plaie selon son âge et son siège.",
 "E2>E3A": "La plaie est récente et infectée : le médecin cherche la porte d'entrée et l'extension.",
 "E2>E3B": "L'ulcère siège sur la jambe : le médecin évalue d'abord la circulation artérielle.",
 "E2>E3C": "L'ulcère siège sur le pied ou une zone d'appui : le médecin cherche une neuropathie ou une pression.",
 "E2>E3D": "L'ulcère siège ailleurs ou n'a pas de profil clair : le médecin cherche une cause atypique.",
 "E3B>E3D": "Aucun mécanisme vasculaire ne se confirme : le médecin cherche une cause atypique.",
 "E3C>E3D": "Ni neuropathie ni pression n'expliquent l'ulcère : le médecin cherche une cause atypique.",
}

Q = {
 # É1
 "q_fasciite": {"e": "E1", "q": "La douleur est-elle disproportionnée, avec une induration au-delà de l'érythème, des bulles hémorragiques ou une hypoesthésie ?",
   "pourquoi": "L'infection nécrosante progresse le long du fascia plus vite que la rougeur visible, et chaque heure de retard au débridement augmente la mortalité.",
   "comment": "Le médecin palpe au-delà de l'érythème, marque ses bords, teste la sensibilité et mesure lactate et CK ; il appelle le chirurgien sans attendre l'imagerie.",
   "oui": "dx:fasciite", "non": "q_tetanos", "lo": "signes nécrosants", "ln": "pas de nécrose"},
 "q_tetanos": {"e": "E1", "q": "Le patient présente-t-il un trismus ou des contractures douloureuses après une plaie souillée ?",
   "pourquoi": "La toxine tétanique bloque l'inhibition des motoneurones et provoque des spasmes qui peuvent bloquer la respiration.",
   "comment": "Le médecin fait ouvrir la bouche, observe les spasmes déclenchés par le bruit ou le toucher, vérifie le carnet de vaccination et relit les médicaments, car une dystonie aux neuroleptiques ou au métoclopramide imite le trismus.",
   "oui": "dx:tetanos", "non": "q_piedgrave", "lo": "trismus", "ln": "pas de trismus"},
 "q_piedgrave": {"e": "E1", "q": "Un diabétique a-t-il un pied rouge, gonflé et douloureux avec un abcès, une crépitation ou des signes de sepsis ?",
   "pourquoi": "Chez le diabétique, l'infection fuse dans les loges plantaires et menace le membre puis la vie.",
   "comment": "Le médecin palpe les loges plantaires, sonde l'ulcère jusqu'à l'os, prend les constantes et demande une radiographie du pied ; un pied de Charcot est aussi rouge et chaud, mais sans porte d'entrée ni sepsis.",
   "oui": "dx:piedgrave", "non": "q_aigu", "lo": "pied septique", "ln": "pas de phlegmon"},
 # É2
 "q_aigu": {"e": "E2", "q": "La plaie est-elle récente et infectée, avec rougeur, chaleur, pus ou fièvre ?",
   "pourquoi": "Une plaie aiguë infectée relève d'un drainage ou d'un antibiotique, alors qu'un ulcère chronique relève de sa cause vasculaire, neurologique ou mécanique.",
   "comment": "Le médecin date la plaie, cherche une porte d'entrée et mesure la température.",
   "oui": "q_morsure", "non": "q_jambe", "lo": "plaie aiguë", "ln": "ulcère chronique"},
 "q_jambe": {"e": "E2", "q": "L'ulcère siège-t-il sur la jambe ?",
   "pourquoi": "Les ulcères de jambe relèvent surtout de l'artère, des artérioles ou des veines, ce qui commande l'usage de la compression.",
   "comment": "Le médecin repère le siège exact : malléole interne, face externe, orteils ou zone suspendue.",
   "oui": "q_ips", "non": "q_appui", "lo": "jambe", "ln": "autre siège"},
 "q_appui": {"e": "E2", "q": "L'ulcère siège-t-il sur la plante du pied ou sur une zone d'appui (sacrum, talon, trochanter) ?",
   "pourquoi": "La pression prolongée et la perte de sensibilité créent des ulcères aux points d'appui, qui ne guérissent qu'avec la décharge.",
   "comment": "Le médecin examine la plante, les talons et le sacrum et évalue la mobilité du patient.",
   "oui": "q_mpp", "non": "q_pyoderma", "lo": "zone d'appui", "ln": "siège atypique"},
 # É3A
 "q_morsure": {"e": "E3A", "q": "La plaie provient-elle d'une morsure animale ou humaine ?",
   "pourquoi": "La flore buccale, dont Pasteurella, infecte vite les gaines et les articulations, surtout à la main après une morsure de chat.",
   "comment": "Le médecin explore la plaie, teste la mobilité des doigts et cherche une douleur à l'extension passive sur le trajet d'une gaine.",
   "oui": "dx:morsure", "non": "q_placard", "lo": "morsure", "ln": "autre plaie"},
 "q_placard": {"e": "E3A", "q": "Un placard rouge, chaud et fébrile s'étend-il autour de la plaie avec un bord net ?",
   "pourquoi": "Le streptocoque diffuse dans le derme et donne un placard bien limité, qui relève de l'antibiotique une fois la fasciite exclue.",
   "comment": "Le médecin marque le bord du placard au feutre, mesure la température et recherche une porte d'entrée interorteils.",
   "oui": "dx:erysipele", "non": "q_pus", "lo": "placard fébrile", "ln": "pas de placard"},
 "q_pus": {"e": "E3A", "q": "La plaie suppure-t-elle localement sans rougeur étendue ni fièvre ?",
   "pourquoi": "Une infection superficielle collectée guérit par l'ouverture et le drainage, sans antibiotique.",
   "comment": "Le médecin ouvre la cicatrice, draine le pus, prélève pour culture et distingue l'inflammation normale des premières 48 heures.",
   "oui": "dx:postop", "non": "imp:aigu", "lo": "suppuration locale", "ln": "aucun profil"},
 # É3B
 "q_ips": {"e": "E3B", "q": "L'ulcère est-il distal, douloureux en position couchée, avec un IPS bas ou des pouls absents ?",
   "pourquoi": "Une ischémie empêche la cicatrisation, et une compression sur une jambe ischémique peut provoquer une nécrose.",
   "comment": "Le médecin palpe les pouls pédieux et tibiaux postérieurs et mesure l'IPS au Doppler avant toute compression ; chez le diabétique, un IPS anormalement élevé trahit des artères incompressibles et impose la pression d'orteil.",
   "oui": "dx:arteriel", "non": "q_martorell", "lo": "ischémie", "ln": "IPS normal"},
 "q_martorell": {"e": "E3B", "q": "Une nécrose très douloureuse siège-t-elle sur la face externe de la jambe chez un hypertendu ou un diabétique, avec des pouls présents ?",
   "pourquoi": "L'artériolosclérose occlut les petites artères cutanées alors que les gros troncs restent perméables.",
   "comment": "Le médecin palpe les pouls, mesure la pression et note le siège et l'intensité de la douleur.",
   "oui": "dx:martorell", "non": "q_veineux", "lo": "nécrose externe", "ln": "pas de nécrose"},
 "q_veineux": {"e": "E3B", "q": "L'ulcère siège-t-il près de la malléole interne, avec œdème, dermite ocre ou varices ?",
   "pourquoi": "L'hypertension veineuse chronique fait fuir les globules rouges dans le derme et entretient l'ulcère.",
   "comment": "Le médecin examine la jambe debout, cherche varices et dermite ocre et vérifie un IPS normal avant la compression.",
   "oui": "dx:veineux", "non": "q_pyoderma", "lo": "signes veineux", "ln": "aucun signe veineux"},
 # É3C
 "q_mpp": {"e": "E3C", "q": "Un diabétique présente-t-il un ulcère plantaire indolore entouré d'une hyperkératose ?",
   "pourquoi": "La neuropathie supprime la douleur protectrice, et l'appui répété creuse l'ulcère sous la callosité.",
   "comment": "Le médecin teste la sensibilité au monofilament, sonde l'ulcère et palpe les pouls.",
   "oui": "dx:mpp", "non": "q_escarre", "lo": "mal perforant", "ln": "pas de neuropathie"},
 "q_escarre": {"e": "E3C", "q": "Le patient est-il alité ou immobile, avec un ulcère sur une saillie osseuse ?",
   "pourquoi": "Une pression prolongée écrase les capillaires entre l'os et le plan d'appui et nécrose les tissus de la profondeur vers la surface.",
   "comment": "Le médecin classe l'escarre en stades, évalue la nutrition et la mobilité et cherche une rougeur qui ne blanchit pas.",
   "oui": "dx:escarre", "non": "q_pyoderma", "lo": "immobilité", "ln": "patient mobile"},
 # É3D
 "q_pyoderma": {"e": "E3D", "q": "L'ulcère est-il très douloureux, à bord violacé, et s'aggrave-t-il après un débridement ou un traumatisme ?",
   "pourquoi": "Un pyoderma gangrenosum s'étend à chaque agression (pathergie), et le parage chirurgical l'aggrave.",
   "comment": "Le médecin regarde le bord de l'ulcère, recherche une MICI ou une hémopathie et fait une biopsie du bord avant tout traitement.",
   "oui": "dx:pyoderma", "non": "q_buruli", "lo": "bord violacé", "ln": "bord banal"},
 "q_buruli": {"e": "E3D", "q": "L'ulcère est-il indolore, à bords sous-minés, après un séjour tropical ou un contact avec un aquarium ?",
   "pourquoi": "Les mycobactéries atypiques produisent des toxines qui détruisent la graisse sous-cutanée sans douleur.",
   "comment": "Le médecin interroge sur les voyages et les loisirs aquatiques et demande une biopsie avec culture et PCR mycobactérienne.",
   "oui": "dx:buruli", "non": "q_resiste", "lo": "exposition", "ln": "aucune exposition"},
 "q_resiste": {"e": "E3D", "q": "L'ulcère résiste-t-il à trois mois de soins bien conduits, ou ses bords bourgeonnent-ils ?",
   "pourquoi": "Un carcinome peut naître sur un ulcère ancien ou se présenter comme un ulcère banal.",
   "comment": "Le médecin fait plusieurs biopsies sur le bord et le fond de l'ulcère.",
   "oui": "dx:neoplasique", "non": "q_carence", "lo": "ulcère résistant", "ln": "évolution récente"},
 "q_carence": {"e": "E3D", "q": "Le patient fume-t-il, est-il dénutri ou prend-il des corticoïdes ou un immunosuppresseur ?",
   "pourquoi": "Le tabac, le manque de protéines et les corticoïdes freinent l'angiogenèse et la synthèse du collagène.",
   "comment": "Le médecin pèse le patient, dose l'albumine et revoit les médicaments et le tabac.",
   "oui": "dx:carence", "non": "imp:chronique", "lo": "frein à cicatriser", "ln": "aucun frein"},
}

IMPASSES = {
 "aigu": {"titre": "Aucun profil d'infection aiguë ne se confirme", "texte": "Le médecin nettoie la plaie, vérifie le rappel antitétanique, prélève si la plaie suinte et la revoit dans 48 heures."},
 "chronique": {"titre": "Aucune cause d'ulcère ne se confirme", "texte": "Le médecin adresse le patient à une consultation spécialisée des plaies pour biopsie, bilan vasculaire complet et recherche d'une vascularite."},
}

SORTIES = {
 "veineux": [{"q": "L'IPS est-il bas ou les pouls pédieux sont-ils absents ?", "vers": "q_ips", "pourquoi": "Un ulcère mixte contre-indique la compression forte : le médecin réévalue l'artère."}],
 "erysipele": [{"q": "La douleur devient-elle disproportionnée ou des bulles hémorragiques apparaissent-elles ?", "vers": "q_fasciite", "pourquoi": "Une évolution nécrosante impose le chirurgien sans délai."}],
 "postop": [{"q": "Une rougeur étendue ou une fièvre apparaissent-elles ?", "vers": "q_placard", "pourquoi": "Une cellulite associée change la prise en charge et impose l'antibiotique."}],
 "carence": [{"q": "L'ulcère persiste-t-il malgré la correction des facteurs ?", "vers": "q_resiste", "pourquoi": "Le médecin biopsie tout ulcère qui ne guérit pas pour exclure un cancer."}],
 "mpp": [{"q": "Le pied devient-il rouge, chaud, gonflé ou fébrile ?", "vers": "q_piedgrave", "pourquoi": "Une infection profonde transforme le mal perforant en urgence."}],
}
