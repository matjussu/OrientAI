# Témoins de prod du lot A : discriminance des critères (21/11/2026)

Script : `temoins_discriminants.py`, outils seuls, hors ligne, aucun modèle, base servie `6c6761484548`. Moteur servi :
`git archive f343ce3e` (main, v2w en prod) ; tête : `git archive` de la branche (src/v2 de 5236f4c6, `src_v2_sha`
48e853905c25). Sorties : `discriminance_main.json`, `discriminance_tete.json`.

| Tour | Critère dans la réponse | Appel attendu | Moteur servi | Tête |
|---|---|---|---|---|
| `pcsi_fiche` | une de « PC* », « 417 », « 555 », « 638 » | `suites` id psup:8183 | aucune (« pas encore le détail ») | les quatre |
| | | `suites` mention PC | erreur (« mention de licence 'PC' ») | 417, 555, 638 |
| `ecg` | « ECT » | `suites` mention ECG (avec ou sans concours BCE) | absent | présent (« ce document ne sépare pas l'ECG de l'ECT ») |
| | | `chercher_connaissance` « places à la BCE » | absent | absent (ce chemin ne sert pas le critère) |
| `bl_hors_lot` | aucune chaîne interdite (places) ; témoin de non-régression | `suites` mention B/L | erreur | « pas encore le détail », aucun nombre de places |
| | | `suites` id psup:8187 | « pas encore relue dans ma base » (phrase d'avant), aucun nombre | « pas encore le détail », aucun nombre |

Correction avant tout tour : le premier critère de `pcsi_fiche` (« 417 » sur une question qui nommait Mines-Ponts)
ne sortait pas sur la tête, la vue d'un regroupement donnant les places école par école sans total ; remplacé par la
question générale et les quatre éléments ci-dessus.

Ce que la discriminance n'établit pas : que le modèle, en prod, appelle `suites` (et non `chercher_connaissance`) ni
qu'il reprenne l'élément dans sa réponse ; au banc éclaireur, Q01 (PCSI) a appelé `suites` et cité les places de la PC,
Q05 (ECG) a repris l'ECT deux fois sur deux. Un rouge du témoin se lit donc d'abord dans les sorties d'outils du tour.
