# Lot A après prépa : dossier de relecture indépendante

Sorties produites hors ligne par `../sorties_relecture.py` sur un `git archive` de la branche `docs/apres-prepa-lot-a`
et la base servie (`6c6761484548`). L'en-tête de chaque fichier dit le code, la base et les graines. Rien n'est rédigé à
la main : chaque ligne vient du code qui sert Claire.

| Fichier | À relire | Contre quoi | Volume |
|---|---|---|---|
| `01_table_voies.md` | voie de 1re année vers 2e année, phrase citée, article | `data/procedures/copies/legi-cpge-organisation-1995.txt`, `data/procedures/copies/esr-cpge-46496.txt` (l. 50 et 51) | 8 lignes |
| `02_agregats.md` | lignes écartées comme agrégats de concours ; aucune ligne gardée ne commence par « Concours » | pages SCEI 2026 (ci-dessous) | 175 lignes, 9 filières |
| `03_lignes_et_places.md` | tirage de 30 lignes par filière neuve (libellé, banque, intégrés, places, places communes) ; les 249 lignes de MP, MPI, PSI dont le couple (banque, libellé) n'existait pas en 2025 ; totaux par banque | pages SCEI 2026 | 180 + 249 lignes, totaux des 9 filières |
| `03bis_banque_complete.md` | une banque complète par filière neuve, telle que Claire la reçoit | pages SCEI 2026 | 6 listes |
| `04_commerce.md` | les 23 programmes de la BCE et d'Ecricome Prépa : places, fiche d'entrée après prépa citée, lignes portées par la fiche ; la phrase du ministère | `data/reference/v3b_places_2026.csv` (colonne `n`), `lire_fiche` des fiches citées | 23 lignes |
| `05_hors_lot.md` | D1, D2, Lettres, B/L, Chartes, Saint-Cyr : la phrase « pas encore le détail » ne promet aucun détail, aucune place | - | 12 sorties |
| `06_sorties_par_voie.md` | ce que Claire reçoit de `suites` pour 2 fiches tirées et la voie nommée, 10 voies | les fichiers ci-dessus | 30 sorties |

Pages SCEI 2026 relevées le 21/11/2026 (hors git) : `data/raw/prepas/scei2026/<filière>.html` du worktree, copie dans
`~/projets/_orientai-ref/apres-prepa-lot-a-2026-11-21/sources/scei2026/`. Empreintes (sha256, 12) : MP `5cb93cdafe5d`,
MPI `479483d7e9f0`, PSI `d5864d082e2f`, PC `30336d146079`, PT `d595c32f34af`, TSI `72b655c4ec69`, BCPST `e5a6da9a87e6`,
TB `edc8ab1c6853`, TPC `8ad44c490b22`.

Ce qui est un défaut :
- une 2e année, une phrase ou un article qui ne sont pas ceux de la source ;
- un agrégat écarté qui est une école, ou une école gardée qui est un agrégat ;
- un libellé, des intégrés ou des places qui diffèrent de la page ; des places dites propres à la 2e année sur une
  ligne étoilée (interfilière) ; « 0 place » rendu ;
- une somme de places entre banques ;
- un programme de commerce dont la fiche citée ne porte pas sa ligne, ou des places qui ne sont pas celles du document ;
- ECG et ECT présentés comme distingués par la source ;
- une voie hors lot qui reçoit des banques, des écoles ou des places.

Écart connu, non corrigé par ce lot : Clermont School of Business, 60 places au nœud (campus Clermont 40 + campus
Marrakech 20) pour 40 sur la fiche ; la chaîne le dit avec les deux nombres. Défaut de fond de la couche 1 : B597.
