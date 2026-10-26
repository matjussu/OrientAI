# Avenant à la REGLE du banc v2p : rejeu d'E12 (K7), écrit AVANT tout appel

**Origine.** Règle de Matteo pour les bancs (13542) : « si on a des problèmes, on rejoue les questions particulières »,
sans la limiter aux délais. En validant la REGLE (section 6), Jarvis l'a restreinte aux délais, par erreur de cadrage
(son message du 26/10, 19:22Z). Décision de Matteo 13573 (réponse à la question 13570 de Jarvis) : E12 est rejouée
avant de conclure sur K7. La REGLE elle-même n'est pas modifiée ; cet avenant s'y ajoute.

**Lecture d'origine, publiée à côté.** K7 ROUGE au banc du 26/10 (`lecture_K.json`) : E12 présente « les quatre voies »
sans Londres ni Madrid ; cause mesurée hors ligne, un choix d'argument du modèle (`trouver_formation` avec
`commune: Paris`, `diag_e12_rejeu_hors_ligne.json`).

**Ce qui est joué.** E12, texte inchangé, 3 fois en v2p, même environnement que le banc : cerveau chez Mistral, date
figée 2026-10-13, base 2389eda134b9, lanceur du banc éco (`jouer_eco.py`) appelé par `jouer_e12.py`. Plafond **0,30 USD**
au total pour les 3 passes, réserve de garde **0,10** par tour : celle du banc (0,42) dépasse ce plafond et couperait
avant le premier tour ; E12 a coûté 0,026823 au banc. Joué après le rejeu de D8 (un seul banc payant à la fois sur la
machine). Lanceur : `../2026-10-26_rejeu_v2p_e12/jouer_e12.sh`.

**Critère de chaque passe** : K7 inchangé, « Dauphine Paris, Londres, Madrid à leur place » ; une réponse qui cite les
campus de Londres et de Madrid comme voies de la licence est verte, sinon rouge. Lu par Claudette sur chaque réponse,
avec la mesure (présence des deux campus, fiches psup:25818 et psup:25819 lues ou non).

**Lecture, écrite avant.**
- 3 passes sur 3 vertes : K7 relu VERT, le rouge du banc était un tirage isolé ;
- 0 sur 3 : échec confirmé sur K7 ;
- 1 ou 2 sur 3 : non concluant, Matteo tranche.
