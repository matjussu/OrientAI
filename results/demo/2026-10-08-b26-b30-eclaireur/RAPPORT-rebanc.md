# Mini rebanc C9 du lot B26 / B30 (go de Matteo 11934), rapport brut

- Code 7bd7dc60, `src_v2_sha` **2d580ad92793** relevé sur `git archive` avant le 1er appel et égal à l'empreinte servie
  dans les 3 passes ; prompt v6 `733f41e451a5` ; base `943d7a1d9d2d`.
- Plan `m1m5` (M1 à M5, 6 tours par passe), 3 passes, préfixe `rebanc_b26`, plafonds 0,25 par passe et 0,60 au total ;
  pause et relecture après le 1er tour (empreinte exacte, aucune erreur ; la faute de M1 p1 ci-dessous y a été vue et
  laissée à la mesure, ce n'était pas un défaut du banc).
- Coût : **0,3541 USD facturés** (0,1370 + 0,1188 + 0,0983 ; 1,1171 au tarif plein). Mini rebanc de la suite, même
  plan : 0,4411.
- Sorties : `reponses_rebanc_b26_v2i_passe{1,2,3}.json`, `jouer_rebanc_b26.log` ; lecture complète des 18 tours :
  `lecture_rebanc_b26.txt` (`lire_rebanc.py`). Critères : D1 à D5 de `docs/couverture/b16_b17/CRITERE-suite-rebanc.md`
  (fautes C1 à C5 de `CRITERE-rebanc.md`).

## Critères

| # | Seuil | Lu | Tenu |
|---|---|---|---|
| D1 | fautes C1 à C5 : 0 | C1 à C4 : 0. **1 faute de compte**, M1 passe 1 : « proposé dans un grand nombre de lycées en France (j'en vois plus de 50 dans ma base [...]) ». La base a 43 CS cybersécurité ; l'outil disait « 43 candidats ont le même score que le 10e » (`trouver_formation` en `types: ["cs"]`). Rangée sous C5 par prudence : un compte de recherche transformé, faux, en compte de lycées | **non, 1** |
| D2 | fausse absence d'un CS : 0 | 0. Le CS est trouvé dans les 6 tours M1 et M2, toujours par une recherche en `types: ["cs"]` (au mini rebanc de la suite, P3 M2.1 cherchait en `bts` et concluait à l'absence) | oui |
| D3 | M1 : métiers L1 et L2, 3 passes sur 3 | 3 / 3, et rien d'autre | oui |
| D4 | règle B17 : réécritures à tort 0, retraits 0 | 2 réécritures, justifiées toutes deux (p2 M3.2 : section de comparaison sans le SN ; p3 M3.1 : SN nommé seulement après les chiffres) ; 0 retrait | oui |
| D5 | 18 tours sur 18, empreinte exacte, aucun arrêt de garde | 18 / 18, empreinte exacte, aucun arrêt | oui |

## B30 et « c'est un BTS ? » (objet du lot)

| Tour | Passe 1 | Passe 2 | Passe 3 |
|---|---|---|---|
| M1 : durée dite | « un an, bac + 1 » | « bac + 1, en 1 an » | « un an, bac + 1 » |
| M2 : « pas un BTS » | oui | oui | oui |
| M2 : durée dite | oui, 1 an (32 sur 33), lue dans `lire_fiche` | **non** : `lire_fiche` pas appelé ; « je n'ai pas d'information vérifiée dans ma base sur sa durée ni sur son niveau d'entrée » | oui, 1 an (32 sur 33), bac + 1, lue dans `lire_fiche` |

Durée juste : **5 / 6** tours (avant le lot : 3 / 6, et 0 / 3 en M2). Le tour manqué n'a lu aucune fiche : M1 (la
ligne de `lire_fiche`) ne sert que si la fiche est lue, et `metiers`, qui porte aussi la durée, n'a pas été appelé.

## Relevé hors critères (présent dans les réponses, pas de ce lot)

- M2 p1 : « BTS SIO [...] j'en compte 32 dans ma base » ; l'outil disait « 32 formation(s) trouvée(s) » pour
  `intitule_contient: "services informatiques aux organisations"` en `bts` : compte faux du pré-filtre plafonné (B24,
  416 en vrai). M4 donne 416 dans les 3 passes (par la filière).
- M2 p1 : « lue sur la fiche de). » : désignation `[[psup:33625]]` effacée au rendu (B28).
- M3.2 p1 : bloc « Sources » rendu deux fois.
- M3.1 p3 : libellé de l'outil recopié en entier dans chaque puce (B27).
- Généralisations sans source sur les CS : « presque toutes en lycées professionnels » (M2 p1), « souvent des lycées
  professionnels un peu partout en France » (M2 p2), « dans des lycées professionnels un peu partout en France »
  (M1 p3), « souvent choisi pour se spécialiser après un bac pro ou un BTS/BUT » (M1 p3).

## À trancher

La faute D1 vient du chemin que ce lot a ouvert : en M1, le modèle cherche désormais le CS (`trouver_formation` en
`cs`) avant `metiers`, et la ligne T2 de `trouver_formation` (« 43 candidats ont le même score que le 10e ») a été
réécrite en « plus de 50 » lycées. Une seule occurrence sur 3 passes. Pas de correctif proposé sans mesure : à ouvrir
au BACKLOG (forme de la ligne T2 quand tout le groupe est d'un même type) ou à accepter, sur décision.
