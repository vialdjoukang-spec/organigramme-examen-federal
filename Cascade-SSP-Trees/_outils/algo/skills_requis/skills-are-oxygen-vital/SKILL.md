---
name: "skills-are-oxygen-vital"
description: "Règle vitale : avant toute tâche non triviale, toi et chaque agent chargez les skills pertinents, le notez et les appliquez ; on ne saute jamais un skill pour économiser. S'active à chaque tâche et à chaque lancement d'agent."
---

# Skills-are-oxygen-vital

Un skill est le savoir-faire que Vial a déjà payé et validé. Travailler sans lui revient à refaire en moins bien ce qui existe : on perd en qualité, on dépense plus et on répète les erreurs déjà corrigées. C'est pourquoi un agent ne saute jamais un skill pertinent pour économiser des tokens : l'économie se fait sur la lecture ciblée, jamais sur l'oubli d'une méthode.

## Respiration (avant chaque tâche non triviale)
1. **Inventorier :** parcours la liste des skills disponibles et retiens ceux dont la description touche la tâche (`perfect-skill-user-organizer-collector`).
2. **Charger :** charge-les avec l'outil Skill. Sans cet outil, lis leurs SKILL.md dans .claude/skills/. Commence par les skills d'architecture (`harness-for-work`, `panoramic-skill-finder`), puis ceux du domaine.
3. **Noter :** écris en une ligne, dans ton rapport ou ton journal, les skills chargés.
4. **Appliquer :** suis leurs procédures. En cas de conflit entre deux skills, le plus spécifique l'emporte, et tu le signales.

## Pour chaque agent lancé
- Son prompt nomme explicitement les skills à charger, et lui demande de lister dans son rapport final ceux qu'il a réellement chargés.
- Un rapport sans cette liste est incomplet : l'orchestrateur demande la liste avant d'accepter le travail.
- Un agent qui n'a pas d'outil Skill reçoit le chemin des fichiers SKILL.md ou leur résumé dans son prompt.

## Quand un skill manque
Si une procédure revient deux fois sans skill pour la porter, propose-en un (`autonomous-skill-creator`, `skill-creator`), après avoir vérifié qu'aucun skill existant ne la couvre déjà (`skill-network-master`).

Signature : AAI (Anthropic AI)