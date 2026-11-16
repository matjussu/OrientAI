# Règle du banc : « supérieur, avant » (écrite avant le premier tour, 16/11/2026)

Ordre 2026-11-16-1340, ajout de Jarvis du 16/11 : go de Matteo 15549 (plafond 5 USD). But : savoir où Claire en est
réellement aujourd'hui sur les étudiants du supérieur, et rejouer le même banc à l'identique après chaque train.

- **Banc** : `docs/couverture/carte_v0/banc_reel/banc_superieur_avant.json`, sha 2367a55410da (`BANCS_SHA` du lanceur),
  30 conversations d'un tour. Ce sont les 30 questions du banc à sec, mot pour mot (fichier
  `docs/couverture/carte_v0/banc_a_sec/questions.json`, commit dc15f261, sha 10ef1ed07d1b, contrôlé par
  `ecrire_banc.py`) ; le verdict à sec de chacune est recopié dans `attendus`, pour la lecture seulement.
- **Versions** :
  - `v2w` du lanceur, la version servie : branche `chore/banc-superieur-avant` tirée de main afa1dc62 (aucun fichier de
    `src/v2` modifié), base liée `data/processed/base_etape_c.sqlite` (2e86c1b31161, celle de `/health`) ; `demarrer()`
    refuse si une empreinte diffère d'`ATTENDU_V2W` ;
  - `chatgpt` du lanceur, comme repère : GPT-5.5 par l'API, sans recherche web, prompt et paramètres du run du 05/09
    (`versions/chatgpt.py`). Ce n'est pas l'app ChatGPT.
- **Conditions de la v2w** (variables du processus de banc seulement, jamais en prod) : `ORIENTIA_V2_VERSION=v2w`,
  `ORIENTIA_MEMOIRE=on`, `ORIENTIA_RELECTURE=comptage`, `ORIENTIA_VERIFICATEUR=observation`, `ORIENTIA_ECHEANCE_S=210`
  (le mode et la limite de la prod, `/health` du 16/11), `ORIENTIA_DATE_FIGEE=2026-11-16` (même date à chaque rejeu).
  Aucune mémoire passée : chaque question est le premier tour d'un compte sans mémoire. Cerveau : `ORIENTIA_CERVEAU` non
  posée, donc Mistral `zai-glm-5-3`, le même modèle que la prod (servie par Scaleway), comme la mesure de fin du 15/11.
- **Garde** :
  - plafond dur 3,00 USD Mistral (`--plafond-mistral 3`) et 2,00 USD OpenAI (`--plafond-openai 2`) : 5 USD en tout.
    Estimations (supposées) : v2w 30 x 0,088 USD au plus = 2,64 (conversation la plus chère de la mesure de fin du 15/11) ;
    GPT-5.5 au prix du lanceur (5 USD par million de jetons en entrée, 30 en sortie), de l'ordre de 1,4 USD pour 30
    réponses de 1 500 jetons, plus s'il raisonne longuement ; le plafond l'arrête sinon ;
  - réserve 0,10 USD par conversation Mistral (la plus chère de la mesure de fin : 0,088) ;
  - arrêt par le contrôle d'artefacts après la 1re conversation (règle 13779), et sur tout tour sans coût facturé ;
  - la v2w est jouée en deux appels de 15 questions au premier plan (le lanceur reprend les conversations faites), sous
    le verrou `clairiere-lourd` ; ChatGPT ensuite, en un appel.
- **Un seul passage**, pas de rejeu sans accord de Jarvis.
- **Juge** : le juge à l'aveugle du lanceur (`juger preparer --bancs superieur_avant`, `claude -p` par le lanceur shell du
  tag, sans clé API), rubrique de la batterie (références, compréhension, expression, couverture ; refus ; erreur
  factuelle ; cause d'échec), aucune fiche de référence donnée au juge. Un seul passage.
- **Lecture** (`RAPPORT.md` du tag) : par question, le verdict à sec contre le réel ; « sourcé » lu dans la trace (fiches
  désignées dans la réponse) ; les deux écarts nommés : la donnée existe mais Claire ne la trouve pas (à sec oui ou
  partiel, réel faible), et Claire répond bien sans la donnée (à sec non, réel bon : à relire, connaissance générale ou
  invention). Note globale par critère, coût réel par fournisseur.
