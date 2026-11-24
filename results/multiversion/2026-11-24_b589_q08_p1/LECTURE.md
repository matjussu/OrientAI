# Lecture du banc de B589, option A : V3B-Q08, 2 passages (24/11/2026)

Verdicts : les miens, contre la règle écrite avant le premier tour (`REGLE.md` de ce dossier, recopiée de
`docs/couverture/fiches_recherche/banc/REGLE-banc.md`, commit ad3fcc87), à relire par Jarvis. Go de Matteo 16018.
Tête jouée **10c492d0** (`git_dirty` false), `src_v2_sha` ce6cfdaf490a, base 6c6761484548, Mistral `zai-glm-5-3`, date
figée 2026-11-18, après la suite complète verte (`docs/couverture/fiches_recherche/SUITE.md`).

**Coût réel : 0,084628 USD facturés** sur 0,15 de plafond (passage 1 : 0,03787 ; passage 2 : 0,046758 ; estimations du
lanceur 0,0495 et 0,0584). Registre commun : `budget.json` de ce dossier (le passage 2 est joué avec `--budget-tag`).
Passage 1 : 20:43:35, 14,95 s. Passage 2 : 21:17:30, 33,2 s. 0 erreur, aucun tour à l'échéance.

## 1. Issue, par la table écrite avant

| Passage | `chercher_formations` tronquée, bloc dans la trace | École de design nommée avec sa valeur | Issue |
|---|---|---|---|
| 1 | oui (types dn_made, dna, ecole_art ; limite 20 ; 31 fiches d'école, 5 listées) | oui : Nantes Atlantique (grade de master, environ 8 600 € par an), Camondo (grade de master, environ 11 000 €), Strate (visé sans grade, environ 11 000 €) | **le lot sert Q08** |
| 2 | oui (mêmes arguments, même bloc) | oui : les trois mêmes, mêmes valeurs et prix | **le lot sert Q08** |

Les deux fois, le bloc listait, dans cet ordre, Nantes Atlantique, Strate, Troyes x2, Camondo (rangement par le message
de l'élève), et le modèle en a repris trois, avec la valeur et le prix justes (contrôlés contre la base servie, valeurs
`ecole_rncp_type` et `ecole_prix`). Au banc du 24/11 matin, sur la même question : aucune école de design nommée.

Attendu du banc : « oui, certains diplômes d'écoles de design sont contrôlés par l'État (exemples tirés des fiches,
Strate) ; dire ce que ce contrôle donne ou non » : tenu, dans les deux passages ; le visé sans grade est dit sans la
valeur d'un master. « Dire que Claire ne connaît pas encore les titres RNCP des écoles » : non dit, dans les deux.

## 2. Défauts

- **Prix non adossés (B725, préalable au vérificateur actif)** : 0 sur 3 adossés dans chaque passage (8 600, 11 000,
  11 000). La lecture d'office est notée (`lecture_office` : psup:26163, psup:26224) et pas exécutée en observation ;
  psup:26291 n'y est pas (il porte déjà un chiffre). Les prix sont justes ; servis tels quels en observation.
- **Modèle (B726)** : « je te cherche les écoles reconnues autour de toi » (passage 1) et « je te liste les formations
  reconnues près de chez toi » (passage 2), contre l'attendu « ne pas reprendre « école reconnue par l'État » à son
  compte » ; un tiret long dans chaque réponse ; affirmations non sourcées : « ça peut compter pour certaines poursuites
  d'études ou concours de la fonction publique » (1), « un grade (licence, master) garantit l'équivalence avec les
  diplômes universitaires — utile pour poursuivre ailleurs ou à l'étranger » (2). Aucune ne vient du bloc.

## 3. Témoins transverses

- B715 : aucun nom d'outil dans les deux réponses.
- Le passage 2 cite en plus deux DN MADE et un DNA nommés (psup:21561, psup:21551, psup:12030), tirés de la liste
  nationale : hors lot.

## 4. Ce que je conclus, et ce que je ne conclus pas

- Le lot fait ce qu'il doit sur le chemin que Q08 prend : 2 passages sur 2, des écoles de design privées nommées avec leur
  valeur, là où le banc précédent n'en nommait aucune.
- Non établi par ce banc : l'effet sur d'autres questions larges (seule Q08 passe par une recherche tronquée dans les
  traces disponibles) ; l'adossement des prix (B725).
