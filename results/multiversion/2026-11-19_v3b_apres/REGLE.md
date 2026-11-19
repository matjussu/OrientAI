# Règle du banc « après » de la V3b couche 1 (remplie le 19/11/2026 avant le premier tour)

À recopier dans `results/multiversion/<date>_v3b_apres/REGLE.md` AVANT le premier tour, champs entre chevrons remplis ;
`jouer_banc_apres.sh` refuse de partir sans elle. Ordre 2026-11-16-1340 ; décision D9 de Matteo, option A (15709) :
banc des 10 questions, deux passages, plafond 3,50 USD au total. Aucun tour sans go de Matteo relayé par Jarvis.

## 1. Banc et budget

Coût prévu (19/11) : environ 0,55 à 0,75 USD pour les 10 conversations. Base de l'estimation : banc « avant » du 18/11,
0,552837 USD pour 10 conversations, au plus 0,100679 par conversation ; la couche 1 n'ajoute rien au catalogue d'outils
(C3), seules les sorties des fiches d'école et des blocs alourdissent les appels suivants (estimation, non mesurée).
Plafond inchangé : 1,75 USD, arrêt du lanceur au-delà.

- `v3b_couche1` : `docs/catalogue/v3b/banc/banc_couche1.json`, sha **7045f4463223**, inchangé depuis le banc « avant ».
- Dépensé au banc « avant » : 0,552837 USD (`results/multiversion/2026-11-18_v3b_avant/budget.json`) ; reste 2,947 USD
  sur les 3,50. Plafond de ce passage : **1,75 USD** (`--plafond-mistral 1.75`), réserve 0,35 USD par conversation, sauf
  autre chiffre de Jarvis écrit ici.
- Un seul passage, pas de rejeu sans accord de Jarvis.

## 2. Version jouée : celle qui partira en prod

- Version `v2w` du lanceur (C6), code de la branche `feat/v3b-couche1-c3` à la tête `9fc7b43b` (la tête au moment du
  tour est écrite par le lanceur dans `budget.json`) ; `src_v2_sha` `d496e341b0b5` ; base reconstruite le 19/11 (A4) :
  `~/projets/_orientai-ref/v3b-construction-2026-11-19d/base_etape_c.sqlite` (fichier `6c6761484548`, canonique
  `32ea3ed05ef4`) ; corpus `1c66a8112920`, prompt `b76f2e49189e`. Go de Jarvis du 19/11 (12h), dans l'enveloppe de
  3,50 USD de la décision 10 de Matteo.
- Pas de `--empreinte-prod` : la prod sert la v2w ; `demarrer()` exige l'empreinte `ATTENDU` de la version jouée.
- Mêmes conditions que le banc « avant » (REGLE du 18/11, section 2) : `ORIENTIA_MEMOIRE=on`,
  `ORIENTIA_RELECTURE=comptage`, `ORIENTIA_VERIFICATEUR=observation`, `ORIENTIA_ECHEANCE_S=210`,
  **`ORIENTIA_DATE_FIGEE=2026-11-18`** (même date que l'avant), `ORIENTIA_CERVEAU` non posée (Mistral `zai-glm-5-3`),
  aucune mémoire passée.

## 3. Garde

- Paquets de 2 conversations au premier plan sous `/tmp/clairiere-lourd.lock` (`flock -n`), garde disque et mémoire
  relevée avant le jeu (C: et mémoire disponible écrits dans `garde.txt` du tag au lancement).
- Arrêt automatique par le contrôle d'artefacts après la 1re conversation (règle 13779) et sur tout tour sans usage.

## 4. Lecture et mesures

- Les 10 réponses rendues lisibles comme au banc « avant » (`ecrire_lecture.py`), même lecture point par point contre
  les attendus, avant / après côte à côte ; le verdict est le mien, marqué comme tel.
- **ENTREE_MAX** (B473, décision de Jarvis du 18/11) : `docs/catalogue/v3b/lanceurs/entree_max.py <jsonl>` écrit
  `entree_max.json` = plus haute entrée du 1er appel au cerveau + 150, et l'écart question par question à l'avant
  (avant : 9 233 à 9 248 jetons). Ce fichier est lu par `temoins_prod_v3b.py`. La couche 1 n'ajoute aucun caractère au
  catalogue d'outils (C3) : un écart de plus de 150 jetons sur une question est une mesure à expliquer avant le go prod.
- Poids des sorties d'outils (blocs d'école, places par porte) : jetons d'entrée des appels suivants, avant / après.
