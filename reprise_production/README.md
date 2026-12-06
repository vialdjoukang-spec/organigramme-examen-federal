# Kit de reprise de la production QCMs_XAI

Kit autonome : une autre session d'IA, sans accès à la machine d'origine, peut continuer la production de la banque (examen fédéral suisse EFMH/IML) jusqu'au matin sans intervention humaine.

## Démarrer
1. Récupérer ce dossier : `git clone --branch reprise-production-20261207 --depth 1 https://github.com/vialdjoukang-spec/organigramme-examen-federal.git`, puis `cd organigramme-examen-federal/reprise_production`.
2. `python3 RECONSTITUER.py` : recolle les parties, vérifie les sha256 et extrait `QCMs_XAI/`.
   (À la main : `cat QCMs_XAI_reprise.zip.b64.part* | base64 -d > QCMs_XAI_reprise.zip`, puis dézipper.)
3. `cd QCMs_XAI && python3 TEST_ACTIVATION.py` : doit afficher `ACTIVATION : OK` (python3 ≥ 3.9 et numpy requis).
4. Lire `PROMPT_REPRISE_PRODUCTION.md` (section 6 : travail autonome jusqu'à 8:00, heure de Zurich) et l'appliquer.

## Contenu
- `PROMPT_REPRISE_PRODUCTION.md` : le prompt à suivre (aussi dans `QCMs_XAI/_etat_des_lieux/`).
- `TEST_ACTIVATION.py` : test d'activation (aussi à la racine de `QCMs_XAI/`).
- `RECONSTITUER.py` : recollage et vérification.
- `QCMs_XAI_reprise.zip.b64.part01..03` : l'archive en base64, découpée en parties de moins de 25 Mo.

## Empreintes sha256
Archive reconstituée `QCMs_XAI_reprise.zip` (33176103 octets) : `1e25d478d36f70059aa8c86420bcde037a951d0da48a3d257f025781b422c575`

| Partie | Caractères | sha256 |
|---|---|---|
| `QCMs_XAI_reprise.zip.b64.part01` | 16000000 | `4ecb26e927b96357eb34fc9d7c36dc7c8808e2cda82ed20bcce494f89ac9fbe8` |
| `QCMs_XAI_reprise.zip.b64.part02` | 16000000 | `89dda1f7e6bbfd47a207dc9442ebcfddb647f6fa8016832ded839c70dafdb60a` |
| `QCMs_XAI_reprise.zip.b64.part03` | 12234804 | `4681db82931662e9edee8d802ca3be9b23cd05f85a7bf544378bcfc9d601de64` |

Les médias (images) ne sont pas dans l'archive. Les scripts retrouvent leur racine à partir de leur emplacement (variable `RACINE` pour la forcer).
