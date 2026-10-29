# Recette du lot du vérificateur des chiffres : proposition (29/10, Claudette 2, pour Jarvis puis Matteo)

Rien n'est joué sans go de Matteo. Rapport du lot : `docs/chiffres/RAPPORT-lot-verificateur.md`. La recette dit si le
mécanisme entre dans la version suivante (P2.1 ou P3), et sous quelle forme du v9.

## 1. Ce qui est comparé, le même jour, chez Scaleway (le cerveau de la prod)

| Bras | Code | Prompt | Rôle |
|---|---|---|---|
| A | v2r de la prod (`bcfb243c8b67`) | v8 `6cc3df7891b4` | référence du jour : latence, échéances, contenu |
| B | code du lot (`d82d6252` ou suivant) | v9 `b403fa4aefd9` | le mécanisme tel quel |
| C | code du lot | v9 allégée (section 2, texte à valider avant le banc) | piste 1 de la latence |

- **Pourquoi le même jour** : le débit du cerveau varie d'un jour à l'autre (Mistral : 581 caractères par seconde le
  28/10, 934 le 29/10, `docs/chiffres/mesures/latence_v9.json`). Chez Scaleway, la v2p (prompt v8) avait déjà 4
  échéances sur 9 de ces tours le 27/10 (`results/multiversion/2026-10-27_banc_v2q/v2p__vertical.jsonl`, latence
  médiane 79 s). Sans bras A rejoué le même jour, une échéance du bras B ne dit rien du mécanisme.
- **Ordre** : conversation par conversation, A, B, C en alternance. Une conversation à la fois (Scaleway refuse au-delà
  de 2 ou 3 simultanées, B113). Date figée au 2026-10-13, base L3 53587eaf2615, conditions des bancs v2q.
- **Tours** : les 24 de l'éclaireur (16 questions, dont les 10 tours du ciblé). Plus de tours que le ciblé, pour que la
  latence et les échéances se lisent sur un nombre utile.

## 2. Texte de la v9 allégée (à valider avant le banc)

Maintenant que le code nomme une valeur hors de sa proposition (B285, nom distinctif, jamais ambigu) et met les
chiffres nationaux hors règle, deux lignes du v9 demandent au modèle ce que le code fait déjà. Proposé : les remplacer
par une seule.
- Retirées :
  - « La phrase qui porte un jeton de valeur désigne sa formation par son identifiant, et aucune autre formation : dans
    une liste, chaque puce qui porte un chiffre reprend l'identifiant, par exemple ... ; un intertitre ou une phrase
    précédente ne suffit pas. Pour comparer deux formations, fais deux phrases, ou sépare-les par un point-virgule,
    chacune avec son identifiant. » ;
  - la ligne B286 (« Dans une liste, sous un intertitre ou après un point-virgule ... »).
- Ajoutée : « - Ne place jamais le jeton de valeur d'une formation dans une phrase qui en désigne une autre ; ailleurs,
  le code écrit le nom de la formation à côté du chiffre. »

**Supposé, non établi** : moins de règles à tenir, moins de raisonnement. La mesure du 29/10 l'appuie sans le prouver :
le raisonnement de la 1re rédaction est 1,65 fois plus long en v9 qu'en v8 à débit égal, et cette hausse dépend peu du
nombre de jetons (corrélation 0,3 ; déjà 1,68 fois sans aucun jeton). C'est ce que le bras C mesure.

## 3. Critère, à fixer avant tout appel (proposé)

Pour B et C, chacun contre A du même jour :
1. **0 phrase juste retirée, hors chiffres libres** (relecture, comme l'éclaireur ciblé).
2. **Aucune perte de contenu due au mécanisme face à A** (relue par Claudette 2 puis par Jarvis). Une échéance compte
   comme perte du mécanisme seulement si A ne l'a pas sur le même tour.
3. **Paire 0 fausse** : relecture de chaque chiffre rendu par le code, portée comprise.
4. **Latence** (proposé, à trancher) :
   - pas plus d'échéances que A sur les 24 tours ;
   - durée médiane de la 1re rédaction au plus 1,3 fois celle de A.
5. Choix entre B et C : C est retenue si elle tient 1 à 4 et rédige plus vite que B (durée médiane de la 1re
   rédaction). Sinon B, si elle tient 1 à 4. Sinon le lot n'entre pas.

## 4. Budget (sur tours mesurés)

- **Mesuré chez Scaleway**, le 27/10 sur 9 des 10 tours du ciblé : 0,9436 USD facturés pour la v2p, soit 0,105 USD par
  tour ; conversation la plus chère 0,22 USD (v2q).
- **Effet du v9 mesuré chez Mistral** : 0,644596 USD contre 0,549229 pour la v2r sur les 10 tours du ciblé, soit +17 %.
- **Estimation** pour 24 tours par bras : A ~2,5 USD, B et C ~2,9 USD chacun, ~8,4 USD en tout.
- **Plafond proposé : 11,00 USD facturés**, les trois bras dans un seul registre ; réserve de 0,40 USD par conversation.
- Si Matteo préfère un banc plus court, les 10 tours du ciblé seuls : ~3,5 USD estimés, plafond 4,50 USD. La latence s'y
  lit sur 10 tours seulement.

## 5. Avant le banc

- La v9 allégée validée, puis enregistrée comme prompt du lot (`prompt.py`, `Dockerfile`, `.dockerignore`), sha relevé.
- Une version du lanceur par bras, avec ses empreintes relevées et commitées avant le premier appel (comme `v2r9.py`).
- Le témoin gratuit du cerveau avant chaque lanceur (`cerveau.choix()` rend `scaleway`, aucune anomalie), comme au
  banc v2q.
- La règle de lecture écrite et commitée avant le premier appel ; lecture par `lire_cible.py`, étendue aux trois bras.
