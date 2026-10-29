# Banc de capture de la réflexion : règle (écrite et commitée avant le premier appel)

Demande de Matteo (13790) et de Jarvis : savoir où Claire réfléchit trop, par type d'appel et par domaine, au-delà des 22
appels du rejeu (`docs/vitesse/CARTOGRAPHIE-reflexion.md`, section 4). **Rien n'est lancé.** Cette règle est recopiée,
avec ses empreintes relevées, dans le dossier du tag avant le premier appel, sur go de Matteo.

## 1. Ce qui est joué

- **Un seul bras, la prod** : la v2r (ou la v2s si elle est en prod le jour du banc), prompt v8, archive de
  `origin/main`, chez Scaleway, clés de la prod (`railway run`).
- **Capture armée** : `ORIENTIA_BANC_RAISONNEMENT=1`. L'archive reçoit les fichiers de capture du transport, de
  l'enregistrement et du lanceur (`src/api/flux_scaleway.py`, `src/api/cerveau.py`, `src/eval/multiversion/lanceur.py`,
  `__main__.py`, `versions/v2i.py`, `versions/v2j.py`), rien sous `src/v2`.
- **Aucun réglage d'effort**, comme la prod (B296 sans objet ici).
- **Tours** : 15 conversations du banc vertical (sha `f467374be3d7`), en entier, 19 tours.
  - Tirées par script, graine 13790, 5 par domaine :
    - informatique : V-INF-01, 06, 14, 18, 20 ;
    - santé : V-SAN-09, 12, 13, 18, 20 ;
    - maths : V-MAT-02, 04, 06, 08, 09.
  - Les tours 1 apportent les réécritures et la mémoire de la conversation.
- **Ordre** : en série, une conversation à la fois (B113).

## 2. Budget et arrêts

- **Sur tours mesurés** : 0,1727 USD par tour en moyenne, 0,258 au plus (prod, recette du 29/10). Estimation : 19 ×
  0,173 = **3,3 USD environ**. Au pire mesuré : 4,9 USD.
- **Plafond : 6 USD** (déjà soumis à Matteo), réserve de 0,40 USD par conversation.
- **Arrêts** :
  - plafond ;
  - mémoire disponible sous 1 500 Mo avant chaque conversation ;
  - premier échec du lanceur ;
  - **artefact** : `--exige-raisonnement` arrête après tout tour sans texte de raisonnement non vide dans
    `appels_cerveau` (règle de Matteo 13779).
- **Témoin de démarrage**, comme au rejeu : cerveau Scaleway sans anomalie, capture armée par le transport de la racine du
  bras, aucun levier.

## 3. Lecture, fixée avant tout appel

- **Types d'appel** : recherche, rédaction, réécriture, avec la règle de `cartographie.py` du rejeu.
- **Classement manuel sur échantillon**, la seule méthode retenue au rejeu, car le classement par motifs a été contrôlé
  faux :
  - 150 paragraphes par type d'appel, tirés au hasard avec remise, pondérés par la longueur, graine écrite au rapport ;
  - classés sur leurs 200 premiers caractères ;
  - mêmes huit postes que la cartographie ;
  - intervalle de confiance à 95 % (Wilson), environ ±8 points ;
  - le même tirage, par domaine (INF, SAN, MAT) et pour les réécritures à part.
- **Secondes** : la part × les secondes de raisonnement du type, comme au rejeu.
- **Ce que le rapport dit** :
  - la carte par type et par domaine ;
  - pour chaque poste, la piste par mécanisme (donnée ou outil), confirmée ou non ;
  - rien sur la prod.

## 4. Go et empreintes (relevées le 29/10 avant le premier appel)

- **Go de Matteo 13795** (29/10, 15h55), relayé par Jarvis : 19 tours, plafond 6 USD, arrêt sur l'artefact, chez
  Scaleway, une conversation à la fois, avant l'éclaireur de la voie (b).
- **Racine** : archive de `origin/main` a0726e11, plus les 6 fichiers de capture de la tête de branche (comparés fichier
  à fichier : hors de `src/v2`, la racine ne diffère du worktree que par les versions de banc).
- **Témoin de démarrage vert** (`temoins_demarrage.jsonl`) :
  - v2r, `src_v2_sha` bcfb243c8b67 (la prod), prompt v8 6cc3df7891b4 ;
  - base 53587eaf2615 / d85f7f1d4d0c, corpus 7854a6a1a048 ;
  - cerveau Scaleway sans anomalie, date figée 2026-10-13 (celle des bancs du vertical), aucun levier ;
  - capture armée par le transport de la racine, `/health` la montre.
- **Lanceur** : `jouer.sh` de ce dossier.

## Avenant du 29/10, vers 16h15 : garde du refus 402 de Mistral

- **Ce qui s'est passé** : Mistral refuse depuis environ 16h08 (402, limite mensuelle du workspace ; alerte de Jarvis).
  Le filtre et l'embedding y sont servis.
- **Banc de capture** : arrêté à la fin de V-SAN-09, la conversation en cours (kill du seul `jouer.sh`, PID nommé).
- **Limite réglée par Matteo** (13798) : reprise.
- **Garde ajoutée** (`garde_402.py`, appelée après chaque conversation par `jouer.sh`, sortie 5) :
  - un 402 dans l'erreur d'un tour (filtre), ou dans l'erreur d'un outil (embedding), arrête le banc ;
  - le 2e cas ne fait pas échouer le tour, le modèle lit l'erreur : sans la garde, il passerait en silence.
  - Témoin hors ligne : les deux formes rougissent ; un identifiant qui contient « 402 » (`mm:1402357…`) passe.
- **Tours déjà joués** : aucune forme de 402 n'y figure. V-SAN-09.0 est une vraie échéance (appel de 95 s qui écrit
  encore, texte du raisonnement capturé), pas un refus.
