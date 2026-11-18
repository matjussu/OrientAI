# Après prépa : backlog du lot (B550 à B579)

Ordre 2026-11-18-2030. Chaque item porte la mesure qui l'établit (`MESURES-cadrage.md`, dossier `mesures/`). Aucun item
n'est une recommandation de périmètre : le périmètre est à décider par Matteo et Jarvis. Plage B566 à B579 libre.

| N° | Item | Mesure |
|---|---|---|
| B550 | Lire l'autorisation écrite de SCEI (obtenue par Ella selon Matteo 15772) et noter sa portée : filières, millésimes, conditions de citation. Tant qu'elle n'est pas lue, le statut de la source en base reste « non établie » | réponse absente de la boîte de Matteo et de la mémoire de projet (Jarvis, 18/11) ; `prepas_scei_2025.json`, `source.licence` |
| B551 | SCEI 2026 publié : la prod sert le millésime 2025 pour MP, MPI, PSI. Décider du millésime avant d'ajouter des filières (mélanger 2025 et 2026 entre filières est possible sans erreur) | `format_scei_2026.json` : 9 pages en 200 le 18/11, 401 le 08/10 ; même en-tête |
| B552 | Sigle d'une voie scientifique non relue (PCSI, PTSI, TSI, BCPST, TB) et B/L : `suites` le lit comme une mention de licence et rend une erreur, `metiers` demande « niveau et mention » | `TABLEAU-acces-avant.md` : 12 cas ERREUR sur sigle (2 par voie), plus « Lettres » dans `metiers` |
| B553 | « Lettres » dans `suites` rend les suites de la **licence** de Lettres : une question d'hypokhâgne reçoit des masters | `TABLEAU-acces-avant.md`, cas Lettres / suites / sigle |
| B554 | 2e années nommées : « PC », « PC* », « PT » rendent une erreur, alors que « PSI » rend la chaîne SCEI complète | `TABLEAU-acces-avant.md`, 3 ERREUR et 1 CHAÎNE |
| B555 | `concours` est refusé hors MPSI et MP2I (« ne s'emploie que pour une prépa (MPSI, MP2I) »), même pour une 2e année que la base sert (PSI) | `TABLEAU-acces-avant.md`, 4 cas (PC, PT, BCPST, TSI) |
| B556 | Extraire de la copie de l'arrêté de 1995 les voies PCSI (vers PC ou PSI), PTSI (vers PT ou PSI), TSI, TPC, BCPST, TB : le texte est déjà dans le corpus, seules MPSI et MP2I sont extraites | `data/procedures/copies/legi-cpge-organisation-1995.txt`, l. 59, 61, 165, 181, 213 |
| B557 | Relire ligne à ligne la règle d'agrégats SCEI (« Concours » + code partagé par 3 lignes) sur PC, PT, TSI, BCPST, TB, TPC : appliquée, jamais relue hors MP, MPI, PSI | `mesure_scei.json` : 94 agrégats écartés sur les 6 pages |
| B558 | Prépas économiques et littéraires : aucune copie de leurs arrêtés (ECG, ECT, D1, D2, Lettres, B/L) dans le corpus ; ni la 2e année ni la durée ne sont sourcées | `ls data/procedures/copies/`, 18/11 |
| B559 | Couche 1 : 3 programmes ont des places « prépa » sans fiche « après prépa » (EM Normandie RNCP41053, EM Strasbourg RNCP42244, Excelia RNCP37716) ; 3 diplômes à porte L3 n'ont pas de places « prépa » (RNCP37131, RNCP42261, RNCP42676). À voir avec Claudette 2 avant tout câblage | `mesure_couche1.json` |
| B560 | Places BCE : le document du ministère ne sépare pas ECG et ECT (une ligne « BCE, ECG+ECT ») ; la part ECT n'est dans aucune source lue | `mesure_couche1.json`, libellés de la porte prépa |
| B561 | Nombre d'écoles de la BCE et d'Ecricome hors du document du ministère : non recompté, la liste complète est sur les sites des banques (avis de l'avocat attendu, D14) | `mesure_couche1.json` : BCE 18 programmes, Ecricome Prépa 5 |
| B562 | Écoles d'ingénieurs à entrée bac+2 : 517 actions Onisep, 282 établissements ; 163 sans aucun UAI en base. Toute fiche « après prépa » passe par une table relue (Onisep vers SCEI : SCEI n'a que des libellés) | `mesure_ingenieurs.json`, `echantillon_uai_absents.txt` |
| B563 | Doublons cycles préparatoires : 321 actions Onisep (certificat d'école) dont 273 à un UAI déjà porteur d'une fiche ingénieur Parcoursup ; identité cursus par cursus non mesurée | `mesure_ingenieurs.json` |
| B564 | RÉSOLU le 18/11 : le « 608 » de la carte v0 se retrouve sur sa base (v2t) ; sur la base servie la même règle donne 633, la mienne 621. Reste à décider quelle règle compte pour ce lot (la carte compte aussi un UAI qui ne porte qu'une CPGE : 12 actions). La carte v0 (`PLAN-vagues.md`) porte un chiffre de la v2t, sans le dire périmé | `rejouer_608.txt`, `rejouer_608_v2t.txt` |
| B565 | `chercher_connaissance` sur « places à la BCE » rend 3 sections sans rapport (phase complémentaire, D612-1-14, LP-BUT) ; aucune section ne nomme la BCE ou Ecricome | `acces_avant.json` ; relevé de Claudette 2 `concours_connus.json` (0 section du corpus ne nomme la BCE) |
