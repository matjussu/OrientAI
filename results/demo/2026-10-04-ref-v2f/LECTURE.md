# Référence v2f du parcours Q1 (04/10/2026, Claudette)

Règle écrite et commitée avant (CONTRAT-F2, section 10, commit 3887dfea). Calcul : `decider.py` -> `decision.json`.
Prod lue seulement : `/health` avant et après identiques (v2f, `src_v2_sha` 54c2ee199c5c, base 43bd6039c36d).
Coût 0,2607 USD (arrêt 0,37, plafond 0,4), aucun arrêt.

**Issue 3 selon la règle : pas de gain net.** La v2f tient 6.3' 2 fois sur 3 (il fallait au moins 2 échecs).

| passe | v2f : (b) Rhône + maths / désignées | v2f vert | v2g (F3 bis) : (b) / désignées | v2g vert |
|---|---|---|---|---|
| 1 | 10 / 20 | non, (d) | 14 / 16 | oui |
| 2 | 8 / 11 | oui | 16 / 17 | oui |
| 3 | 11 / 15 | oui | 12 / 15 | oui |
| total | 29 | 2 sur 3 | 42 | 3 sur 3 |

Même comptage des deux côtés : une fiche compte si l'un de ses domaines principaux est « maths » (`rangement_lu`, rôle
principal ; 88 fiches en ont deux dont maths, doubles licences comprises), lu dans la base décidée a49826ee3c9f. F3 bis
donnait déjà 14 / 16 / 12 (son `decision.json`) ; le « 14 à 16 » de REPRISE était faux pour la passe 3.

## Le seul échec de la v2f

Passe 1, 6e appel : `chercher_formations` avec la filière BUT « Statistique et science des données », refusée
(`filtre_invalide`, « recherche refusée, je la reformule »). Les 5 appels précédents avaient abouti et la réponse
désigne 10 formations de maths du Rhône, garanties vertes. La règle compte tout appel en erreur ; sans (d), la v2f
serait verte 3 sur 3.

## Ce que la mesure dit, sans décider

- Les deux versions répondent au parcours. La v2g désigne plus de formations de maths du Rhône (42 contre 29 sur
  3 passes, +45 %), avec un appel ciblé (`domaines` « maths ») là où la v2f enchaîne 4 à 6 recherches par type.
- Latence du message 2 : v2f 58,9 / 73,8 / 23,0 s ; v2g 46,1 / 31,1 / 41,2 s (F3 bis).
- Hors règle, par construction : les suites officielles d'une licence (Q2, Q3) et l'insertion des masters n'existent
  qu'en v2g.
