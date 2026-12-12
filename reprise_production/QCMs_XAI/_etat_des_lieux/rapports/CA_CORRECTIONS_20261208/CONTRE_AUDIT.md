# Contre-audit d'intégrité — corrections du 08.12.2026 (FT9-052, FT9-057, GT9-042) + GT10-085
Contre-auditeur : Leona (exécutant), rejeu mécanique indépendant (`ca_rejeu.py`, aucun chiffre repris du rapport) ; 08.12.2026, 15:36 (heure de Zurich).
Rapport audité : `R_CORRECTIONS_20261208/rapport.json` sha256 6d8dbcf18a6ff34054fa0bd0b88feea8dad3d3869a2651f794f9f53b0090de54 ; `RAPPORT.md` f99d30ea9b36bf49cc1eba50468d784ef12f296f4e98aeb958dd130f5d3a88ad.

## 1. Intégrité (rejouée) — 0 écart
- sha256 fichiers = rapport : F/tour9/qcm.json 18da737c…6d8d ; G/tour9/vague03_qcm.json de470ee2…678d ; G/tour10/vague05_qcm.json d3aa4a07…b112 (inchangé).
- Sauvegardes = état avant (9e824283…41b4 ; b1f38d0c…e8dd). Diff item par item : seuls FT9-052, FT9-057, GT9-042 modifiés, tous déclarés ; ids, ordre, lettres de clé, SSP et caractéristiques intacts ; sha des 3 items = rapport.

## 2. Conformité (rejouée) — 0 écart
- verifier_items : 0 hit (F/tour9, G/tour9/vague03, G/tour10/vague05).
- controle_75 : aucune erreur nouvelle par rapport aux sauvegardes ; G10V05 : seules les erreurs kit connues (id GT*, credit/credit_url).
- Ratio clé/2e : FT9-052 1,033 ; FT9-057 0,928 ; GT9-042 0,988 ; G10V05 ≤ 1,000. Clé strictement la plus longue : F/tour9 10/64, G/tour9/v03 1/11, G10V05 0/16 (≤ 25 %).
- Anti-clone (seuil BLOQUANT 0,48) : FT9-052 0,454 (GT10-094) ; FT9-057 0,472 (FT15-092) ; GT9-042 0,387 ; GT10-085 0,394 ; G10V05 : 0 BLOQUANT, rc 0.

## 3. Fond (100 % des items corrigés, relus contre les sources sauvées)
- FT9-052 : dose présente (1000 mg max par perfusion, ≤ 20 mg/kg, 15–30 min, 2e dose ≥ 1 semaine, Hb à ≥ 4 semaines, surveillance 30 min) = AIPS Ferinject 06/2025 + SSGO n° 77 (passages vérifiés mot pour mot). Distracteurs faux et plausibles (D viole le plafond de dose unique).
- FT9-057 : clé = Onkopedia 2026 tableau 5 ; aucune option ne reprend l'intervalle IMWG 2010 de 2–3 ans, réponse unique.
- GT9-042 : AUDC présenté pour le prurit seul (RCOG grade A : pas de bénéfice périnatal) ; terme 37–39 SA compatible LUKS (≥ 37+0), KSW (≥ 37 SA), RCOG (38–39 SA) ; E (34+0–36+6) réservé ≥ 100 µmol/l.
- GT10-085 : rappels retouchés par le hub conformes à Teede 2023 (1.1.1, aménorrhée primaire ; échographie/AMH non recommandées).

## 4. Verdict : CONFORME — VALIDÉ AVEC RÉSERVES (non bloquantes)
R1. G/tour9 : 80 items avec `rappels` au format liste, hors schéma (laissé pour homogénéité ; à migrer en bloc).
R2. F/tour9 : 150 renvois vers `F/tour9/_sources/extraits/*.txt`, dossier absent du kit.
R3. G/tour9/vague03 : 7 items BLOQUANT à l'anti-clone (GT9-044, -045, -049, -050, -054, -055, -057), antérieurs aux corrections.
R4. Contre-audit fait par le même exécutant (rejeu scripté séparé) ; un second regard humain ou agent reste souhaitable.
R5. AIPS lue via le miroir arzneimittelinfo.ch (mise à jour 06/2025), non sur swissmedicinfo.ch.
