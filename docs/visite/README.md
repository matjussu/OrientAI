# Visite de la base

Page autonome qui fait visiter la base de l'étape C à quelqu'un qui ne code pas (ordre 2026-10-03-1928, option A de
Matteo, 11332). Cinq parties : carte des formations, plan de la base, sources, traitement, recherche d'une fiche ; plus
un glossaire des champs. Diffusion interne, publiée en artifact privé par Jarvis.

## Régénérer

```bash
cd ~/projets/OrientIA
.venv/bin/python -m scripts.visite.generer_visite --base data/processed/base_etape_c.sqlite --sortie docs/visite/sortie
```

- Lecture seule : la base est ouverte en `mode=ro&immutable=1`, son sha est relu après la génération.
- Le script refuse une base qui n'est pas celle de la prod (épingle `ATTENDU["base_sha256"]` de `src/api/v2.py`) ;
  `--sha-libre` pour décrire une autre base. La page dit alors en tête qu'elle ne décrit pas la base en service.
- Sorties (`docs/visite/sortie/`, hors git) : `visite.html` (page, données principales en ligne, environ 0,7 Mo) et
  `visite-valeurs.json` (chiffres de chaque fiche, environ 6,5 Mo, chargé au premier usage de la recherche). Les deux
  se publient ensemble : la page lit le JSON par un chemin relatif.
- Aucun chiffre n'est écrit à la main. Ce qui n'est pas dans la base vient d'un fichier du dépôt que la base cite :
  libellés des types (`data/reference/types_etape_c.csv`, sha contrôlé contre `meta.entrees.table_types`) et niveaux de
  source prévus (`docs/debouches/CONTRAT-donnees-debouches.md`, ligne « Niveau de source »).
- Fond de carte : dessiné à partir des centres de commune de la table `commune` (aucune tuile, aucun fichier externe).

## Vérifier (verify-kit v2)

```bash
.venv/bin/python -m pytest tests/test_visite_de_la_base.py -q          # VISITE_BASE=<chemin> si la base est ailleurs
node docs/visite/verify/visite.verif.mjs                               # harness : 4 rendus, gestes, 0 erreur console
node docs/visite/verify/apercu.mjs /tmp/visite-apercu
VK_TEST_DIR=$PWD/docs/visite/verify VK_BASE_URL=http://localhost:4391 \
VK_SERVER='node ~/projets/.claude/verify-kit/servir.mjs /tmp/visite-apercu 4391' \
~/projets/.claude/verify-kit/node_modules/.bin/playwright test --config ~/projets/.claude/verify-kit/visual.config.mjs
```

- Les tests : lecture seule (sha avant et après), empreinte égale à `empreinte_canonique`, comptes égaux à ceux de la
  base, lignes « reliées par le graphe » égales à `valeur_lue` moins `valeur`, et une falsification (une source retirée
  d'une copie : la page en compte une de moins, et le script refuse la copie sans `--sha-libre`).
- Le harness rend la page à 1200 et 390 px, en clair et en sombre, et écrit les captures dans `captures/` (JPEG en
  tranches de 12 000 px : au-delà de 65 535 px, Playwright écrit un JPEG vide sans erreur, d'où le contrôle de taille).
- Les baselines (`verify/__baselines__/`) décrivent la base 43bd6039c36d. Une base neuve change des chiffres, donc les
  captures : régénérer la page, relire les captures, puis relancer avec `--update-snapshots`. Témoin joué le 03/10 :
  l'accent du thème clair changé dans une copie de la page rougit 1200-clair et 390-clair (le second grâce à la capture
  du plan ; sans elle, l'accent couvrait moins de 1 % des captures à 390 px et passait).
- L'aperçu (`verify/apercu.mjs`) enveloppe `visite.html` dans le même squelette que l'artifact (doctype, charset,
  viewport), sans quoi la page serait rendue en mode quirks.

## Ce que la page ne montre pas

Les textes rédigés par les établissements sur Parcoursup ne sont pas dans la base (mesure : le plus long texte de la
table `valeur` fait 426 caractères, champ `cout.texte_source`, Onisep et Code du travail). La page le dit en une phrase.
