# Sonde de l'appel qui pose les jetons : règle (écrite et commitée avant le premier appel)

**Décision de Matteo 13790 (29/10, 14h57), relayée par Jarvis** : voie (b), étape 2. Deux candidats sur les 6 mêmes
réponses v8 :
- glm-5.3, effort « low » ;
- un petit modèle sans raisonnement servi chez Scaleway.

Mesurés sur la durée, le coût et le taux de sorties rejetées par le contrôle mot pour mot. Plafond de 0,30 USD au total,
contrôle d'artefacts après le 1er appel. Le code est agnostique du modèle.

Conception : `docs/chiffres/CONCEPTION-voie-b.md`. Code : `src/v2/pose_jetons.py` (260e55ed).

## 1. Ce qui est joué

- **Candidats** :
  - `glm-5.3`, `reasoning_effort="low"`, `max_tokens` 4 000 ;
  - `mistral-small-3.2-24b-instruct-2506`, `temperature` 0, `max_tokens` 4 000. Choisi dans le catalogue de Scaleway
    (`GET /v1/models`, lu le 29/10), le seul modèle Mistral de petite taille, sans raisonnement.
- **Serveur** : les deux chez Scaleway (`https://api.scaleway.ai`), clé de la prod (`railway run`), SDK Mistral sans flux,
  échéance de 90 s.
- **Entrées** : `entrees.json`, extrait par `extraire.py` des traces déjà écrites, sans la base. Ce sont les 6 premiers
  tours du bras A (v2r, prompt v8) de la recette du lot dont le 1er brouillon porte au moins 3 chiffres adossés :
  V-INF-02.0, 02.1, 03.0, 05.0, 05.1, 10.0. Valeurs et identifiants rendus cumulés sur la conversation.
  - La réponse posée est le 1er brouillon (`trace.brouillons[0]`) : celui que l'appel recevrait en (b), avant toute
    réécriture.
- **Ordre** : une réponse à la fois, les deux candidats l'un après l'autre, ordre alterné (glm puis small, puis small
  puis glm).

## 2. Budget et arrêts

- **Plafond 0,30 USD.** Avant chaque appel, arrêt si le cumul plus 0,06 USD (borne d'un appel) dépasse 0,30.
- Coût compté au tarif de glm-5.3 pour les deux candidats (2,0205 et 6,17375 USD par million de jetons,
  `src/eval/battery/config.py`). C'est une borne haute pour mistral-small, dont le tarif chez Scaleway n'est pas dans le
  dépôt.
- Estimation : 12 appels, 0,13 USD à la borne (témoin hors ligne à 3 000 jetons d'entrée et 800 de sortie).
- **Arrêt sur l'artefact** (règle de Matteo 13779) : le 1er appel doit rendre une sortie non vide, un usage et un contrôle
  joué. Témoin hors ligne du 29/10 :
  - un faux client qui rend une sortie vide arrête la sonde au 1er appel (code 3) ;
  - un faux client normal la laisse jouer les 12 appels.

## 3. Ce qui est lu (fixé avant tout appel)

Par candidat :
- **durée** : médiane, et maximum ;
- **jetons** : d'entrée, de sortie, de raisonnement ;
- **coût** à la borne ;
- **rejets** du contrôle mot pour mot (`ok` faux), avec leur motif ;
- **jetons posés**, comparés aux chiffres adossés de la réponse ;
- **paires discordantes** (le nombre remplacé ne dit pas la valeur désignée), chacune relue : erreur de l'appel, ou vraie
  paire fausse de la rédaction v8.

**Seuil proposé pour l'éclaireur, pas une décision** : un candidat n'y va que s'il tient les trois conditions suivantes,
et Jarvis tranche :
- au plus 1 rejet sur 6 ;
- durée médiane d'au plus 12 s (borne haute de la conception) ;
- aucune paire discordante qui soit une erreur de l'appel.

## 4. Passage 1 arrêté sur l'artefact, avenant pour le passage 2

- **Passage 1** (29/10, après le signal de Jarvis) : 1er appel, glm-5.3 sur V-INF-02.0. Il a raisonné 4 000 jetons sur
  4 000 en 45,6 s, sans aucun texte, et la sonde s'est arrêtée seule sur l'artefact (code 3). Dépense : 0,030530 USD.
  Trace : `sonde_passage1_effort_non_envoye.jsonl`, `sonde.log`.
- **Cause, mesurée hors ligne** : le SDK Mistral n'envoie `reasoning_effort` que pour `none` et `high`. Toute autre
  valeur disparaît du corps sans erreur : l'appel est parti en effort par défaut. Noté B296 (le repli L3 de la prod pose
  aussi « low »).
- **Passage 2**, même go, même plafond :
  - glm-5.3 passe par `ClientHTTP` (HTTP brut, même serveur, même clé) ; mistral-small reste sur le SDK ;
  - avant tout appel, `temoin_corps()` vérifie que le corps envoyé porte `reasoning_effort: low`. Il est vert, alors que
    le même contrôle appliqué au SDK trouve le réglage absent ;
  - la dépense du passage 1 est comptée dans le plafond de 0,30 USD (`DEJA_DEPENSE_USD`).
