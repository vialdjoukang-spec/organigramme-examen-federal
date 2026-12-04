SSP = (103, "S7.9")
# Algorithme décisionnel du SSP S7.9 (troubles de la sensibilité) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence", "but": "Le médecin élimine d'abord l'AVC sensitif, le syndrome de la queue de cheval, la myélite et l'intoxication marine.", "entree": "q_avc"},
 {"id": "E2", "n": "É2", "titre": "Classer le trouble selon sa vitesse et sa topographie", "but": "Le médecin sépare les épisodes transitoires, l'atteinte centrale, l'atteinte distale symétrique et l'atteinte d'une racine ou d'un nerf.", "entree": "q_paroxys"},
 {"id": "E3A", "n": "É3A", "titre": "Épisodes sensitifs transitoires", "but": "Le médecin lit la vitesse d'extension : crise focale, aura ou hyperventilation.", "entree": "q_jackson"},
 {"id": "E3B", "n": "É3B", "titre": "Atteinte sensitive centrale", "but": "Le médecin cherche une SEP, une syringomyélie ou un trouble fonctionnel.", "entree": "q_sep"},
 {"id": "E3C", "n": "É3C", "titre": "Atteinte distale et symétrique", "but": "Le médecin sépare la polyneuropathie des grosses fibres de la neuropathie des petites fibres.", "entree": "q_pnp"},
 {"id": "E3D", "n": "É3D", "titre": "Atteinte d'une racine ou d'un nerf", "but": "Le médecin sépare la radiculopathie, la névralgie post-zostérienne et le syndrome canalaire.", "entree": "q_radiculo"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence ne se dessine : le médecin classe le trouble selon sa vitesse et sa topographie.",
 "E2>E3A": "Le trouble survient par épisodes qui cèdent : le médecin mesure la vitesse d'extension.",
 "E2>E3B": "Le trouble suit une topographie centrale : le médecin cherche une lésion du cerveau ou de la moelle.",
 "E2>E3C": "Le trouble est distal et symétrique : le médecin cherche une polyneuropathie.",
 "E2>E3D": "Le trouble suit un dermatome ou un nerf : le médecin cherche une racine ou un tronc nerveux.",
}

Q = {
 # É1
 "q_avc": {"e": "E1", "q": "Une perte de sensibilité d'un hémicorps, ou de la main et de la bouche du même côté, est-elle apparue brutalement, même si elle a déjà régressé ?",
   "pourquoi": "Un infarctus thalamique ou pariétal donne un déficit hémicorporel brutal, et la thrombolyse dépend de l'heure de début.",
   "comment": "Le médecin note l'heure de début, mesure la glycémie, recherche un déficit moteur et appelle le 144.",
   "oui": "dx:avc", "non": "q_qdc", "lo": "hémicorps brutal", "ln": "pas d'hémicorps"},
 "q_qdc": {"e": "E1", "q": "Une perte de sensibilité du périnée ou des troubles urinaires nouveaux accompagnent-ils une lombalgie ou une sciatique ?",
   "pourquoi": "La compression des racines sacrées fait perdre définitivement la continence si la décompression tarde.",
   "comment": "Le médecin teste la sensibilité périnéale, le tonus anal, mesure le résidu post-mictionnel et demande une IRM lombaire en urgence.",
   "oui": "dx:qdc", "non": "q_myelite", "lo": "anesthésie en selle", "ln": "périnée normal"},
 "q_myelite": {"e": "E1", "q": "Un niveau sensitif sur le tronc s'accompagne-t-il d'une faiblesse des jambes ou d'une rétention ?",
   "pourquoi": "Une lésion médullaire, compressive ou inflammatoire, menace la marche et les sphincters.",
   "comment": "Le médecin cherche le niveau à la piqûre, palpe le globe et demande une IRM médullaire pour exclure une compression.",
   "oui": "dx:myelite", "non": "q_ciguatera", "lo": "niveau sensitif", "ln": "pas de niveau"},
 "q_ciguatera": {"e": "E1", "q": "Des fourmillements autour de la bouche avec inversion du chaud et du froid sont-ils apparus après un poisson de récif ?",
   "pourquoi": "La ciguatoxine ouvre les canaux sodiques des nerfs et peut troubler le rythme cardiaque.",
   "comment": "Le médecin interroge sur le repas et le voyage, enregistre un ECG et appelle Tox Info Suisse (145).",
   "oui": "dx:ciguatera", "non": "q_paroxys", "lo": "intoxication marine", "ln": "pas de poisson"},
 # É2
 "q_paroxys": {"e": "E2", "q": "Le trouble survient-il par épisodes de quelques minutes qui cèdent complètement ?",
   "pourquoi": "Un trouble transitoire relève d'un phénomène cortical ou métabolique, et non d'une lésion fixe.",
   "comment": "Le médecin fait décrire la durée, la marche d'extension et la fin d'un épisode.",
   "oui": "q_jackson", "non": "q_central", "lo": "épisodes", "ln": "trouble permanent"},
 "q_central": {"e": "E2", "q": "Le trouble touche-t-il un hémicorps, une bande suspendue sur le tronc ou s'accompagne-t-il de signes pyramidaux ?",
   "pourquoi": "Une topographie centrale désigne le cerveau ou la moelle, et non les nerfs.",
   "comment": "Le médecin cartographie la sensibilité et teste les réflexes.",
   "oui": "q_sep", "non": "q_distal", "lo": "topographie centrale", "ln": "topographie périphérique"},
 "q_distal": {"e": "E2", "q": "Le trouble touche-t-il les pieds puis les mains, de façon symétrique ?",
   "pourquoi": "Les fibres les plus longues souffrent en premier dans une neuropathie métabolique ou toxique.",
   "comment": "Le médecin teste la sensibilité de la pointe des pieds vers les genoux et compare les deux côtés.",
   "oui": "q_pnp", "non": "q_radiculo", "lo": "longueur-dépendant", "ln": "territoire focal"},
 # É3A
 "q_jackson": {"e": "E3A", "q": "Des fourmillements stéréotypés de moins de deux minutes s'étendent-ils d'une main au bras et à la face ?",
   "pourquoi": "Une décharge du cortex sensitif s'étend vite le long de l'homonculus.",
   "comment": "Le médecin fait décrire la marche jacksonienne, cherche une perte de conscience associée et demande un EEG et une IRM.",
   "oui": "dx:crise", "non": "q_aura", "lo": "marche jacksonienne", "ln": "extension lente"},
 "q_aura": {"e": "E3A", "q": "Des fourmillements de la main et de la bouche s'étendent-ils lentement en plusieurs minutes, puis cèdent-ils avant une céphalée ?",
   "pourquoi": "La dépression corticale envahissante progresse lentement, ce qui la distingue de l'AIT et de la crise.",
   "comment": "Le médecin fait préciser la vitesse d'extension et recherche une histoire de migraine.",
   "oui": "dx:aura", "non": "q_hypervent", "lo": "aura", "ln": "pas d'aura"},
 "q_hypervent": {"e": "E3A", "q": "Les fourmillements touchent-ils les deux mains et la bouche, avec une respiration rapide ou une crampe des mains ?",
   "pourquoi": "L'alcalose respiratoire ou l'hypocalcémie abaissent le calcium ionisé et excitent les nerfs.",
   "comment": "Le médecin recherche un signe de Trousseau et de Chvostek et dose calcium et gaz du sang.",
   "oui": "dx:hypervent", "non": "imp:episode", "lo": "bilatéral péribuccal", "ln": "aucun profil"},
 # É3B
 "q_sep": {"e": "E3B", "q": "Un adulte jeune décrit-il des troubles sensitifs installés en quelques jours, avec une décharge électrique à la flexion du cou ?",
   "pourquoi": "Une plaque inflammatoire des cordons postérieurs donne un signe de Lhermitte.",
   "comment": "Le médecin fait fléchir la nuque, recherche des épisodes antérieurs et demande une IRM cérébrale et médullaire.",
   "oui": "dx:sep", "non": "q_syringo", "lo": "signe de Lhermitte", "ln": "pas de Lhermitte"},
 "q_syringo": {"e": "E3B", "q": "La sensibilité à la chaleur et à la douleur est-elle perdue en pèlerine sur les épaules, alors que le tact est conservé ?",
   "pourquoi": "Une cavité centromédullaire interrompt les fibres qui croisent la ligne médiane.",
   "comment": "Le médecin teste le chaud, le froid et la piqûre séparément du tact et demande une IRM cervicale.",
   "oui": "dx:syringo", "non": "q_fonct", "lo": "dissociation", "ln": "pas de dissociation"},
 "q_fonct": {"e": "E3B", "q": "L'hypoesthésie s'arrête-t-elle exactement à la ligne médiane ou dessine-t-elle une manche à limite nette ?",
   "pourquoi": "Une limite qui ne suit aucune anatomie nerveuse oriente vers un trouble fonctionnel, après exclusion d'une lésion.",
   "comment": "Le médecin compare la vibration de part et d'autre du sternum et vérifie la cohérence de la carte.",
   "oui": "dx:fonctionnel", "non": "imp:central", "lo": "limite non anatomique", "ln": "aucun profil"},
 # É3C
 "q_pnp": {"e": "E3C", "q": "La vibration et le tact sont-ils diminués aux pieds, avec des réflexes achilléens abolis ?",
   "pourquoi": "Le diabète, l'alcool et les carences lèsent d'abord les grosses fibres les plus longues.",
   "comment": "Le médecin teste le diapason et le monofilament et dose glycémie, HbA1c, vitamine B12 et TSH.",
   "oui": "dx:pnp", "non": "q_petites", "lo": "grosses fibres", "ln": "vibration normale"},
 "q_petites": {"e": "E3C", "q": "Le patient décrit-il des brûlures des pieds alors que la vibration et les réflexes sont normaux ?",
   "pourquoi": "Les petites fibres qui portent la douleur et la température échappent à l'ENMG standard.",
   "comment": "Le médecin teste la piqûre et le froid et demande une biopsie cutanée si nécessaire.",
   "oui": "dx:petites", "non": "imp:central", "lo": "brûlures", "ln": "aucun profil"},
 # É3D
 "q_radiculo": {"e": "E3D", "q": "Une douleur en trajet avec fourmillements suit-elle un dermatome du bras ou de la jambe ?",
   "pourquoi": "Une hernie discale ou une arthrose comprime une racine et projette la douleur dans son dermatome.",
   "comment": "Le médecin fait les manœuvres de Lasègue ou de Spurling et teste force et réflexes de la racine.",
   "oui": "dx:radiculo", "non": "q_pzv", "lo": "dermatome", "ln": "pas de dermatome"},
 "q_pzv": {"e": "E3D", "q": "Une brûlure et une douleur au toucher persistent-elles dans le territoire d'un ancien zona ?",
   "pourquoi": "Le virus a lésé le ganglion sensitif et laisse des neurones hyperexcitables.",
   "comment": "Le médecin recherche des cicatrices dans le dermatome et teste l'allodynie au frottement.",
   "oui": "dx:pzv", "non": "q_canal", "lo": "ancien zona", "ln": "pas de zona"},
 "q_canal": {"e": "E3D", "q": "Les fourmillements réveillent-ils la nuit dans les trois premiers doigts, ou restent-ils limités au territoire d'un nerf ?",
   "pourquoi": "Un nerf comprimé dans un canal ostéo-fibreux souffre surtout la nuit, poignet fléchi.",
   "comment": "Le médecin fait les tests de Tinel et de Phalen et demande un ENMG.",
   "oui": "dx:canalaire", "non": "imp:central", "lo": "territoire tronculaire", "ln": "aucun profil"},
}

IMPASSES = {
 "episode": {"titre": "Les épisodes restent inexpliqués", "texte": "Le médecin traite un premier épisode comme un AIT possible : il demande une imagerie cérébrale, un bilan vasculaire et un EEG."},
 "central": {"titre": "Le trouble sensitif reste inexpliqué", "texte": "Le médecin demande un ENMG et une IRM cérébrale ou médullaire selon la topographie, puis un avis neurologique."},
}

SORTIES = {
 "aura": [{"q": "S'agit-il d'un premier épisode, ou les fourmillements durent-ils plus d'une heure ?", "vers": "q_avc", "pourquoi": "Le médecin exclut un AIT avant de conclure à une aura."}],
 "hypervent": [{"q": "Les fourmillements sont-ils unilatéraux ou stéréotypés ?", "vers": "q_jackson", "pourquoi": "Un trouble unilatéral n'est pas une hyperventilation et fait rechercher une crise ou un AIT."}],
 "fonctionnel": [{"q": "Une faiblesse des jambes ou une rétention apparaissent-elles ?", "vers": "q_myelite", "pourquoi": "Un signe objectif impose l'IRM médullaire."}],
 "radiculo": [{"q": "Une anesthésie en selle ou des troubles sphinctériens apparaissent-ils ?", "vers": "q_qdc", "pourquoi": "Un syndrome de la queue de cheval impose une décompression en urgence."}],
 "pnp": [{"q": "Les troubles montent-ils en quelques jours avec une faiblesse ?", "vers": "imp:central", "pourquoi": "Une polyradiculonévrite aiguë impose l'hospitalisation et la mesure de la capacité vitale."}],
}
