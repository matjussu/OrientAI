# B23, question QB : reprises de la ligne T2 des ex æquo, mesurées sur les archives (08/10/2026)

Go de Matteo 11869 : mesure gratuite, aucun code. La ligne T2 de `trouver_formation` dit « E candidats ont le même
score que le 10e, dont C non montrés ». Je mesure si E ou C sont repris dans la réponse, et en particulier quand le 10e
candidat n'a qu'une correspondance partielle (score inférieur à 1).

- Script : `docs/couverture/b23/mesure_qb.py`, lecture seule, aucun modèle, aucun rejeu.
- Sortie : `docs/couverture/b23/mesure_qb.json` (sha256 `bda7479db7df`).

## Méthode

- Seules les archives qui gardent la sortie des outils sont lisibles : 62 fichiers. La ligne T2 n'est pas dans les
  flux d'événements.
- Chaque tour n'est compté qu'une fois, avec le texte de la réponse comme clé.
- Pour chaque ligne T2, le script cherche E et C dans la réponse, écrits en chiffres.
- Les nombres de 1 à 3 sont écartés : trop courants pour être attribués à T2 sans relecture.
- Un nombre que rend aussi un autre outil du même tour est marqué comme coïncidence. Exemples : « 9 sortants » de
  `lire_fiche`, « 13 formation(s) trouvée(s) » de `chercher_formations`.
- Correctif du motif pendant la mesure : « 5 » trouvait « 5 019 candidats ». Le motif exclut désormais le début d'un
  nombre à milliers.

## Résultat

| | tours |
|---|---:|
| Tours uniques avec une ligne T2 | 113 |
| dont le 10e candidat est une correspondance partielle | 84 |
| dont E ou C apparaît dans la réponse | 11 |
| dont hors coïncidence avec un autre outil | 3 |
| **dont hors coïncidence, avec un 10e partiel** | **0** |

Les 3 reprises hors coïncidence sont toutes des comptes justes, au score 1 :
- « ma base Parcoursup recense 124 prépas MPSI » (`demo/2026-10-06-metiers-v05/reponses_passe1.json`) ;
- « l'Université de Lille en propose 13 options différentes », deux fois (v2e4, vertical et gate F).

## Lecture

La ligne T2 apparaît souvent sur des correspondances partielles (84 tours sur 113), mais aucune réponse archivée n'a
repris ses nombres dans ce cas. La faute de B23 (un compte de correspondances partielles lu comme un compte de
formations) n'est **pas observée** pour T2.

Limite : 113 tours, qui ne prouvent pas que la faute n'arrivera jamais. Les reprises paraphrasées (« une centaine »)
échappent au motif. La ligne reste telle quelle, conformément au go 11869 : pas de code.
