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
- `QCMs_XAI_reprise.zip.b64.part01..15` : l'archive en base64 (texte), découpée en parties de 3 Mo (limite de taille de requête de l'outil de dépôt ; bien en dessous de 25 Mo).

## Empreintes sha256
Archive reconstituée `QCMs_XAI_reprise.zip` (33176103 octets) : `1e25d478d36f70059aa8c86420bcde037a951d0da48a3d257f025781b422c575`

| Partie | Caractères | sha256 |
|---|---|---|
| `QCMs_XAI_reprise.zip.b64.part01` | 3000000 | `14085e5f96ee9b355ded737755b4dae6cd90f73611371b435de718756b0138bf` |
| `QCMs_XAI_reprise.zip.b64.part02` | 3000000 | `7461899e1b7ea8e2b5b84eabd65607b587e6e7a680ff423107398d9a9eefc610` |
| `QCMs_XAI_reprise.zip.b64.part03` | 3000000 | `fda6c97332e963103748cb4d99e11faeb89f18c0ab42302708fce236fb731598` |
| `QCMs_XAI_reprise.zip.b64.part04` | 3000000 | `e58756667738f7633d5b5cd6053bed27433da8c4cca7a89d89da25214691196d` |
| `QCMs_XAI_reprise.zip.b64.part05` | 3000000 | `be1483b359a030b3c333329ba4c4f897a9efbb19d39d200c678b9ff1c102154e` |
| `QCMs_XAI_reprise.zip.b64.part06` | 3000000 | `6f927205779efcb23a1c56a77e98b189cb06d345fa2240ec199f8d4d2c08aa58` |
| `QCMs_XAI_reprise.zip.b64.part07` | 3000000 | `140d0cf0f95c37e835b207c6cd5f11e81a1b8bb7664b08fa519d7a11bc494d14` |
| `QCMs_XAI_reprise.zip.b64.part08` | 3000000 | `cb46c961055461d9c619131bfbcdd3298fa9a5112a12682203e5886f9bee3791` |
| `QCMs_XAI_reprise.zip.b64.part09` | 3000000 | `a6f1a14d098ff1b670e3d2b12479b8c7aa696a6c268bf8bf729dcb44c237f551` |
| `QCMs_XAI_reprise.zip.b64.part10` | 3000000 | `7ab946999000fc7214ed7025f34e9f323b258ceb2dcfda0889960a497aedfda5` |
| `QCMs_XAI_reprise.zip.b64.part11` | 3000000 | `3a3f18e93fd32e54f2b3667ab0159f29dc3a9c95143fa7b4022c811d7dde8b93` |
| `QCMs_XAI_reprise.zip.b64.part12` | 3000000 | `f5ad7686e59a60b6b71d2a465ac21f70be253cdb6f55ddf2a890dd76ff2d265a` |
| `QCMs_XAI_reprise.zip.b64.part13` | 3000000 | `0a03318978eac1b30a624c18e69c2e8f2eafca3fe0b0c2631b29402cefc633e9` |
| `QCMs_XAI_reprise.zip.b64.part14` | 3000000 | `a9f8860220df81c6254e0524b7d04977f8608fd87ca1ec710e8178bd7a9a61fc` |
| `QCMs_XAI_reprise.zip.b64.part15` | 2234804 | `5742ffac361d3e48e20ca6492eabf2b0e8859bb6a627913d92e792a9d36081ad` |

Les médias (images) ne sont pas dans l'archive. Les scripts retrouvent leur racine à partir de leur emplacement (variable `RACINE` pour la forcer).
