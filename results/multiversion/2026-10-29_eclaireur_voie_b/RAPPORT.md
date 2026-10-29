# Éclaireur de la voie (b) contre la prod : rapport (29/10, Claudette 2)

Go de Matteo 13795. Règle : `REGLE.md` de ce dossier (critères en section 4 ; avenants : 402, deux faux arrêts
d'artefact, lecture du critère 4). Mesures :
- `lecture.json`, produit par `lire_eclaireur.py` ;
- **à relire** : `a_relire.md` (3 réponses côte à côte, les 89 valeurs écrites depuis un jeton avec leur ligne,
  discordances) ;
- traces : `v2r__vertical.jsonl` et `v2rb__vertical.jsonl`.

Rien sur la prod : remis à Jarvis pour Matteo.

## 1. Verdict selon la règle : (b) ne passe pas, sur le critère 1

| Critère (écrit avant) | A (prod) | (b) | |
|---|---|---|---|
| 1. Pas plus d'échéances que A | 3 | 4 | **tombé** |
| 2. Durée médiane du tour ≤ 1,1 × A | 73,9 s | 80,0 s (× 1,083) | tenu |
| 3. 0 paire fausse servie | | 0 sur 89 valeurs relues | tenu |
| 4. 0 mot changé servi | | 0 sur 6 tours à jetons (script) | tenu |

- **Joué** : 11 conversations entières, 16 tours par bras, le même jour chez Scaleway, en alternance.
- **4,468219 USD** facturés, plafond 7 (estimation de la règle : 5,8). Aucun 402.

## 2. Ce que le critère 1 recouvre

| Tour | A | (b) |
|---|---|---|
| V-INF-14.0 | échéance avant la rédaction (fiches servies) | échéance pendant une réécriture, pour un motif autre que les chiffres (brouillon servi) |
| V-SAN-04.1 | pas d'échéance | échéance pendant une recherche, avant toute rédaction (réponse vide) |
| V-SAN-12.0 | échéance pendant la réécriture (brouillon) | échéance avant la rédaction (réponse vide) |
| V-SAN-20.1 | échéance pendant la réécriture (brouillon) | échéance (brouillon servi) |

- **Aucune échéance de (b) ne vient de l'appel qui pose les jetons** : sur ces 4 tours, il n'a pas été atteint.
- Le seul tour où (b) coupe et A non (V-SAN-04.1) coupe **avant la rédaction**. Jusque-là, le code des deux bras est le
  même : c'est la variance du modèle, pas le mécanisme.
- C'est une lecture, pas une révision du critère. Le critère est écrit strictement, et il tombe.

## 3. Ce que (b) change, mesuré

- **Réécritures : 1 en (b) contre 6 en A.** Les chiffres ne déclenchent plus la réécriture. Le banc de capture le
  prévoyait : 5 réécritures sur 6 y étaient dues à des chiffres.
- **Coût : 2,163346 USD en (b) contre 2,304873 en A**, l'appel qui pose les jetons compris. Les réécritures évitées le
  paient.
- **L'appel qui pose les jetons** :
  - fait 10 fois, médiane 8,7 s, effort « low » envoyé à chaque fois ;
  - **92 jetons posés**, 0 écarté, 1 discordant ;
  - 2 sorties rejetées pour texte changé (V-INF-16.0, V-MAT-04.0), soit 2 sur 10 : la réponse v8 a été servie telle
    quelle. À la sonde, avec l'instrument ajusté, c'était 0 sur 6 ;
  - sauté 2 fois à juste titre : moins de 25 s restantes (V-SAN-04.0) et aucun chiffre adossé (V-SAN-19.0).
- **La discordance attrape un vrai défaut de la v8** : V-INF-11.0, « Près d'1 candidat sur 2 » écrit pour 44 % (6
  points, au-delà de la propre règle de la v8). Il n'est pas servi.
- **Critère 3** : les 89 valeurs relues une à une sont dans une proposition qui désigne leur formation, par son marqueur,
  par le point-virgule d'une liste, ou par le nom écrit par le code. Les deux licences voisines de Saint-Charles et
  Montperrin sont justes, et la fourchette des IFSI de Côte-d'Or prend le bon minimum et le bon maximum.

## 4. Ce que les critères ne mesurent pas, et qui compte (à relire, `a_relire.md`)

- **La forme de (b) est moins bonne que celle de A**, à cause du rendu du lot, pas de l'appel :
  - « Près d'(chiffre à vérifier sur sa fiche officielle) a reçu une proposition » (V-INF-11.0, B297) ;
  - « plus d'56 % » : l'élision de la v8 reste devant la valeur écrite par le code (V-INF-11.0, B298) ;
  - le nom de la formation, écrit par le code en parenthèses, revient à chaque ligne : « (Université Grenoble Alpes,
    Saint-Martin-d'Hères) » quatre fois de suite en V-INF-21.0 (B298). La v8 la nommait une fois en tête.
- **Perte de contenu** : V-MAT-02.1, deux phrases justes retirées après la pose (« une petite promotion de 48 places »)
  par les règles de paire du lot, alors que A les sert.
  - Cause supposée : le nom de la formation est ambigu, deux parcours de la même université (`noms_ambigus`).
  - Non vérifié : la table des fiches n'est pas dans la trace.
- **V-SAN-20.0** (budget) : les deux bras écrivent « quelques centaines d'euros par an », la généralisation chiffrée déjà
  relevée par Jarvis. Elle n'est pas propre à (b).

## 5. Ce que j'en tire (proposition, la décision est à Jarvis et Matteo)

- Le mécanisme fait ce qu'il promettait : moins de réécritures, coût plus bas, 0 paire fausse, 0 mot changé servi, et un
  arrondi fautif de la v8 attrapé.
- Ce qui bloque n'est pas l'appel :
  - le critère 1 tombe d'une échéance, venue avant la rédaction ;
  - le rendu du lot dégrade la forme (B297, B298).
- Prochaine marche proposée, à 0 USD d'abord :
  - corriger B297 et B298 ;
  - comprendre la phrase retirée de V-MAT-02.1.
- Puis, sur go, un éclaireur plus large. La règle à décider avant dira si une échéance ne compte que lorsqu'elle survient
  après la 1re rédaction, ou lorsque A n'en a pas sur le même tour, comme à la recette du lot. Sur 16 tours, une
  échéance d'écart ne sépare pas le mécanisme du hasard.

## 6. Ce qui a mal marché de mon côté pendant ce banc

- **Deux faux arrêts** du contrôle d'artefacts, même cause : `jouer.sh` lance le lanceur une conversation à la fois.
  Corrigés, testés, consignés dans la règle.
  - Aucun tour n'a été perdu ni rejoué.
  - Coût : du temps, pas d'argent.
- **La lecture du critère 4** comptait comme un mot changé le texte que le code écrit à la place d'un jeton discordant.
  Ma première correction ne marchait pas, ce que le témoin a montré ; elle est corrigée.
- **Une pause de 7 min**, demandée par Jarvis pour le rejeu de Claudette 1 : pas d'effet sur l'appariement, qui reste
  par conversation.
