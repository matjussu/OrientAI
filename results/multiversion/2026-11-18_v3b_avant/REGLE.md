# Règle du banc « avant » de la V3b couche 1 (écrite avant le premier tour, 18/11/2026)

Ordre 2026-11-16-1340 ; décision D9 de Matteo, option A (15709) : banc des 10 questions, deux passages (avant, après),
plafond 3,50 USD au total ; plafond de ce passage fixé par Jarvis (session-resume du 18/11) : **1,75 USD**.

## 1. Banc

- `v3b_couche1` : `docs/catalogue/v3b/banc/banc_couche1.json`, sha **7045f4463223**, 10 questions d'un tour figées avant
  toute construction (commit 2ade1071), attendus écrits dans le même fichier.
- Un seul passage, pas de rejeu sans accord de Jarvis.

## 2. Version jouée : la version servie

- `v2w` du lanceur, code de `docs/v3b-mesures` dont `src/` est celui d'`origin/main` 6f0c6b1a (train 1 en prod) à
  l'exception de l'enregistrement du banc dans `src/eval/multiversion/` (aucun fichier de `src/v2` touché, `git diff
  origin/main --stat -- src/v2` vide).
- Empreinte exigée par `demarrer()` : `ATTENDU_V2W` ; et `--empreinte-prod` : le bloc `v2` de `/health` de la prod doit
  être égal à l'empreinte jouée. `/health` lu le 18/11 avant le jeu : v2w, `src_v2_sha` 370fa0340033, prompt
  b76f2e49189e, base fichier 0cf2d76283bc, canonique 03cf2b976d58, corpus 7f55d16cf496, vérificateur observation,
  échéance 210 s.
- Base : `~/projets/_orientai-ref/train1-2026-11-17-d/base_etape_c.sqlite` (fichier 0cf2d76283bc), par
  `ORIENTIA_BASE_C_PATH`, lue sans écriture.
- Variables du processus de banc seulement (jamais en prod), comme les bancs du 16/11 et du 17/11 :
  `ORIENTIA_V2_VERSION=v2w`, `ORIENTIA_MEMOIRE=on`, `ORIENTIA_RELECTURE=comptage`, `ORIENTIA_VERIFICATEUR=observation`,
  `ORIENTIA_ECHEANCE_S=210`, `ORIENTIA_DATE_FIGEE=2026-11-18` (le banc « après » rejouera la même date).
- Cerveau : `ORIENTIA_CERVEAU` non posée, Mistral `zai-glm-5-3`, comme les bancs du 16/11 et du 17/11. **Écart connu à la
  prod**, qui sert le même modèle chez Scaleway : choisi pour que le coût soit mesuré par le registre du lanceur et que
  avant et après se comparent ; le banc « après » joue les mêmes conditions.
- Aucune mémoire passée : chaque question est le premier tour d'un compte sans mémoire.

## 3. Garde

- Plafond dur Mistral **1,75 USD** (`--plafond-mistral 1.75`, registre `budget.json` de ce tag), réserve **0,35 USD**
  par conversation (`--reserve-mistral 0.35` : la plus chère du train 1, 0,331 USD), aucun appel OpenAI.
- Estimation (supposée, d'après le banc du train 1 : 0,04 à 0,33 USD facturés par conversation, 2,26 USD pour 40) :
  environ 0,6 à 1,2 USD.
- Arrêt automatique par le contrôle d'artefacts après la 1re conversation (règle de Matteo 13779,
  `src/eval/multiversion/artefacts.manques_lanceur` : réponse, usage, coût facturé, champs de trace du cerveau v2), et
  sur tout tour sans usage mesuré. Une réponse vide compte comme une panne à chaque tour.
- Paquets de 2 conversations au premier plan, sous le verrou `/tmp/clairiere-lourd.lock` (`flock -n`), garde disque et
  mémoire (C: 13 Go libres, 3,3 Go de mémoire disponible le 18/11 avant le jeu).

## 4. Lecture (aucun juge payant)

Les 10 réponses rendues lisibles (question, réponse de Claire, attendu « doit » et « ne doit pas », verdict par point)
dans `LECTURE.md`, lues par Jarvis puis Matteo. Le verdict est le mien, ligne à ligne contre les attendus ; il est
marqué comme tel et ne remplace pas leur lecture.
