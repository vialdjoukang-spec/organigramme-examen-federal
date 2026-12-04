SSP = (75, "S4.14")
# Algorithme décisionnel du SSP S4.14 (incontinence urinaire et énurésie) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin élimine d'abord la compression de la queue de cheval ou de la moelle, l'acidocétose et le globe qui détruit les reins.", "entree": "q_queue"},
 {"id": "E2", "n": "É2", "titre": "Classer les fuites selon leur mécanisme", "but": "Le médecin sépare l'enfant, les fuites par urgence, les fuites à l'effort et les autres fuites, car chaque mécanisme ouvre son propre étage.", "entree": "q_enfant"},
 {"id": "E3A", "n": "É3A", "titre": "Fuites par urgence : infection, douleur ou hyperactivité", "but": "Le médecin écarte une cystite et une vessie douloureuse avant de retenir une hyperactivité vésicale.", "entree": "q_brulures"},
 {"id": "E3B", "n": "É3B", "titre": "Fuites à l'effort : pures ou mixtes", "but": "Le médecin confirme la fuite à la toux et vérifie qu'aucune urgenturie ne s'y ajoute.", "entree": "q_toux"},
 {"id": "E3C", "n": "É3C", "titre": "Fuites sans effort ni urgence : nerf, fistule ou fragilité", "but": "Le médecin cherche une maladie neurologique, une fistule ou une incontinence fonctionnelle du sujet âgé.", "entree": "q_neuro"},
 {"id": "E3D", "n": "É3D", "titre": "Enfant : malformation ou énurésie", "but": "Le médecin sépare l'enfant mouillé en permanence de l'énurésie nocturne isolée.", "entree": "q_ectopique"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence vitale ne se dessine : le médecin classe maintenant les fuites selon leur mécanisme.",
 "E2>E3A": "Les fuites suivent un besoin pressant : le médecin cherche une cystite, une vessie douloureuse ou une hyperactivité.",
 "E2>E3B": "Les fuites surviennent à l'effort : le médecin confirme le mécanisme et cherche une urgenturie associée.",
 "E2>E3C": "Les fuites ne suivent ni un effort ni une urgence : le médecin cherche une cause neurologique, une fistule ou une cause fonctionnelle.",
 "E2>E3D": "Le patient est un enfant : le médecin cherche une malformation avant de retenir une énurésie.",
 "E3B>E3C": "La toux ne provoque aucune fuite : le médecin cherche un autre mécanisme.",
}

Q = {
 # É1
 "q_queue": {"e": "E1", "q": "L'incontinence ou la rétention s'accompagne-t-elle d'une anesthésie en selle, d'une lombalgie ou d'une sciatique bilatérale ?",
   "pourquoi": "Une compression des racines sacrées paralyse la vessie et le périnée ; la récupération dépend de la rapidité de la décompression.",
   "comment": "Le médecin teste la sensibilité du périnée et le tonus anal au toucher rectal, mesure le résidu et demande une IRM lombaire en urgence.",
   "oui": "dx:queue", "non": "q_medullaire", "lo": "queue de cheval", "ln": "périnée normal"},
 "q_medullaire": {"e": "E1", "q": "Les troubles sphinctériens s'accompagnent-ils d'une faiblesse des jambes, de réflexes vifs ou d'un niveau sensitif ?",
   "pourquoi": "Une compression de la moelle par une tumeur ou un abcès provoque une paraplégie définitive si elle n'est pas levée.",
   "comment": "Le médecin teste la force, les réflexes et le signe de Babinski et cherche un niveau sensitif sur le tronc ; il demande une IRM médullaire en urgence.",
   "oui": "dx:medullaire", "non": "q_acido", "lo": "syndrome médullaire", "ln": "examen neurologique normal"},
 "q_acido": {"e": "E1", "q": "Des fuites ou une énurésie récentes s'accompagnent-elles d'une soif intense, d'une polyurie ou d'un amaigrissement ?",
   "pourquoi": "Une hyperglycémie provoque une diurèse osmotique qui déborde la vessie ; chez l'enfant, elle révèle souvent un diabète en acidocétose.",
   "comment": "Le médecin mesure immédiatement la glycémie capillaire et la cétonémie et trempe une bandelette urinaire ; un enfant déshydraté qui urine encore beaucoup oriente vers l'acidocétose et non vers une gastro-entérite.",
   "oui": "dx:acido", "non": "q_globe", "lo": "polyurie", "ln": "pas de polyurie"},
 "q_globe": {"e": "E1", "q": "Des fuites goutte à goutte s'accompagnent-elles d'un globe vésical palpable ou d'un résidu élevé ?",
   "pourquoi": "Une vessie pleine qui déborde signe un obstacle ou une vessie qui ne se contracte plus, avec un risque d'atteinte rénale.",
   "comment": "Le médecin palpe et percute l'hypogastre et mesure le résidu au BladderScan après une miction.",
   "oui": "q_creat", "non": "q_enfant", "lo": "globe", "ln": "vessie vide"},
 "q_creat": {"e": "E1", "q": "La créatinine est-elle élevée ?",
   "pourquoi": "Une pression vésicale chronique remonte vers les reins et les détruit ; la levée de l'obstacle expose ensuite à une polyurie dangereuse.",
   "comment": "Le médecin dose créatinine et électrolytes, pose une sonde et surveille la diurèse et le poids après la levée.",
   "oui": "dx:irobs", "non": "dx:regorgement", "lo": "rein atteint", "ln": "rein préservé"},
 # É2
 "q_enfant": {"e": "E2", "q": "Le patient est-il un enfant ?",
   "pourquoi": "Chez l'enfant, les fuites relèvent surtout de la maturation, d'une malformation ou d'une cause médicale révélée par une énurésie secondaire.",
   "comment": "Le médecin vérifie l'âge, l'acquisition de la propreté et la présence d'épisodes secs antérieurs.",
   "oui": "q_ectopique", "non": "q_urgence", "lo": "enfant", "ln": "adulte"},
 "q_urgence": {"e": "E2", "q": "Les fuites suivent-elles un besoin pressant, impossible à retenir ?",
   "pourquoi": "Une contraction involontaire du détrusor provoque l'urgence ; elle se traite par médicaments et rééducation, non par chirurgie.",
   "comment": "Le médecin fait décrire la dernière fuite et demande un calendrier mictionnel sur trois jours.",
   "oui": "q_brulures", "non": "q_toux", "lo": "urgenturie", "ln": "sans urgence"},
 # É3A
 "q_brulures": {"e": "E3A", "q": "L'urgenturie est-elle récente, avec des brûlures mictionnelles et une bandelette positive ?",
   "pourquoi": "Une cystite irrite la paroi vésicale et déclenche des urgences qui disparaissent après le traitement.",
   "comment": "Le médecin fait une bandelette urinaire et une culture d'urine avant l'antibiotique.",
   "oui": "dx:cystite", "non": "q_douleurvessie", "lo": "cystite", "ln": "urines stériles"},
 "q_douleurvessie": {"e": "E3A", "q": "Une douleur vésicale qui augmente au remplissage et diminue après la miction accompagne-t-elle les envies, avec des urines stériles ?",
   "pourquoi": "Une vessie douloureuse chronique impose d'exclure un cancer in situ et relève d'un traitement spécifique.",
   "comment": "Le médecin vérifie plusieurs cultures stériles, cherche une hématurie et adresse la patiente pour une cystoscopie.",
   "oui": "dx:cystinterstitielle", "non": "q_aussieffort", "lo": "vessie douloureuse", "ln": "pas de douleur"},
 "q_aussieffort": {"e": "E3A", "q": "Des fuites à la toux ou à l'effort s'ajoutent-elles aux fuites par urgence ?",
   "pourquoi": "Dans l'incontinence mixte, le contrôle de l'urgenturie précède toute chirurgie de l'effort, qui peut sinon aggraver l'urgence.",
   "comment": "Le médecin fait tousser la patiente vessie pleine et compte les deux types de fuites sur le calendrier mictionnel.",
   "oui": "dx:mixte", "non": "q_hyperactive", "lo": "mixte", "ln": "urgence pure"},
 "q_hyperactive": {"e": "E3A", "q": "Les urgences s'accompagnent-elles d'une pollakiurie et d'une nycturie, avec un résidu faible ?",
   "pourquoi": "Une hyperactivité du détrusor provoque des mictions fréquentes de petit volume sans rétention.",
   "comment": "Le médecin mesure le résidu post-mictionnel et analyse le calendrier mictionnel.",
   "oui": "dx:urgenturie", "non": "imp:fuites", "lo": "hyperactivité", "ln": "aucun profil"},
 # É3B
 "q_toux": {"e": "E3B", "q": "La toux ou l'effort, vessie pleine, provoquent-ils une fuite immédiate ?",
   "pourquoi": "Une fuite contemporaine de l'effort traduit une défaillance du soutien urétral ou du sphincter.",
   "comment": "Le médecin fait tousser la patiente debout vessie pleine et observe le méat.",
   "oui": "q_effortpur", "non": "q_neuro", "lo": "fuite à l'effort", "ln": "pas de fuite"},
 "q_effortpur": {"e": "E3B", "q": "Les fuites surviennent-elles uniquement à l'effort, sans aucune urgence ?",
   "pourquoi": "Une incontinence d'effort pure relève d'abord de la rééducation périnéale, puis d'une chirurgie si elle échoue.",
   "comment": "Le médecin vérifie le calendrier mictionnel et l'absence de résidu.",
   "oui": "dx:effort", "non": "dx:mixte", "lo": "effort pur", "ln": "urgences associées"},
 # É3C
 "q_neuro": {"e": "E3C", "q": "Le patient souffre-t-il d'une sclérose en plaques, d'une maladie de Parkinson, d'une lésion médullaire ou d'une neuropathie diabétique ?",
   "pourquoi": "Une atteinte des voies nerveuses de la miction désorganise la vessie et menace les reins si la pression reste élevée.",
   "comment": "Le médecin fait l'examen neurologique, mesure le résidu et adresse le patient pour un bilan urodynamique.",
   "oui": "dx:neurogene", "non": "q_fistule", "lo": "vessie neurologique", "ln": "pas de maladie neurologique"},
 "q_fistule": {"e": "E3C", "q": "Les fuites sont-elles continues, jour et nuit, après une chirurgie pelvienne, une radiothérapie ou un accouchement difficile ?",
   "pourquoi": "Une communication entre la vessie et le vagin court-circuite le sphincter, ce qui donne des fuites permanentes.",
   "comment": "Le médecin examine le vagin au spéculum et fait un test au bleu de méthylène instillé dans la vessie.",
   "oui": "dx:fistule", "non": "q_age", "lo": "fistule", "ln": "fuites intermittentes"},
 "q_age": {"e": "E3C", "q": "Le patient âgé a-t-il des troubles cognitifs, une mobilité réduite, un nouveau médicament ou une constipation ?",
   "pourquoi": "Chez le sujet âgé, la fuite vient souvent d'un obstacle à atteindre les toilettes ou d'une cause réversible.",
   "comment": "Le médecin révise les médicaments (diurétiques, sédatifs, anticholinergiques), fait un toucher rectal et évalue la marche et la cognition.",
   "oui": "dx:ageing", "non": "imp:fuites", "lo": "cause fonctionnelle", "ln": "aucun profil"},
 # É3D
 "q_ectopique": {"e": "E3D", "q": "Une fille est-elle mouillée en permanence depuis la naissance, alors qu'elle urine aussi normalement ?",
   "pourquoi": "Un uretère qui s'abouche sous le sphincter ou dans le vagin laisse couler l'urine en continu malgré des mictions normales.",
   "comment": "Le médecin inspecte la vulve à la recherche d'un orifice anormal et demande une échographie rénale et une uro-IRM.",
   "oui": "dx:ectopique", "non": "q_enuresie", "lo": "fuites permanentes", "ln": "fuites nocturnes"},
 "q_enuresie": {"e": "E3D", "q": "L'enfant mouille-t-il son lit la nuit depuis toujours, sans fuites diurnes ni période sèche antérieure ?",
   "pourquoi": "L'énurésie nocturne primaire isolée reflète un retard de maturation et guérit souvent avec l'âge.",
   "comment": "Le médecin vérifie l'absence de symptômes diurnes, de constipation et de ronflement, et fait une bandelette urinaire.",
   "oui": "dx:enuresie", "non": "imp:enfant", "lo": "énurésie primaire", "ln": "énurésie secondaire"},
}

IMPASSES = {
 "fuites": {"titre": "Le mécanisme des fuites reste indéterminé", "texte": "Le médecin fait tenir un calendrier mictionnel, mesure le résidu et adresse le patient pour un bilan urodynamique."},
 "enfant": {"titre": "L'énurésie reste inexpliquée", "texte": "Le médecin cherche une infection urinaire, une constipation, des apnées du sommeil ou un événement de vie, et adresse l'enfant au pédiatre."},
 "hematurie": {"titre": "Une hématurie doit être explorée", "texte": "Le médecin adresse le patient à l'urologue pour une cystoscopie et une cytologie urinaire."},
}

SORTIES = {
 "urgenturie": [{"q": "Une hématurie ou des urgences récentes chez un fumeur accompagnent-elles les symptômes ?", "vers": "imp:hematurie", "pourquoi": "Un cancer de la vessie peut imiter une hyperactivité vésicale."}],
 "effort": [{"q": "Le résidu post-mictionnel est-il élevé ?", "vers": "q_globe", "pourquoi": "Des fuites à l'effort peuvent cacher un regorgement."}],
 "enuresie": [{"q": "L'énurésie est-elle apparue après une période sèche, avec soif ou polyurie ?", "vers": "q_acido", "pourquoi": "Une énurésie secondaire fait rechercher un diabète."}],
 "ageing": [{"q": "Un globe vésical est-il palpable ?", "vers": "q_globe", "pourquoi": "Une rétention avec regorgement est fréquente chez le sujet âgé."}],
 "cystite": [{"q": "Les urgences persistent-elles avec des urines devenues stériles ?", "vers": "q_douleurvessie", "pourquoi": "Le médecin cherche une vessie douloureuse ou une hyperactivité."}],
}
