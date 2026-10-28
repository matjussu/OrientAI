# Éclaireur des chiffres désignés, reprise : ce qui change (écrit et commité AVANT le premier appel)

Go de Matteo 13739 (28/10, 10h50), relayé par Jarvis : reprise des 19 tours restants sous un nouveau tag. Prompt v9
`b4062fbb60ee`, code de la branche, plafond **2,50 USD facturés** avec arrêt automatique. La règle de lecture est celle de
`../2026-10-28_eclaireur_chiffres/REGLE.md` ; seul change ce que la reprise impose, listé ici.

1. **Version jouée** : `v2r9`, avec des empreintes exigées relevées à nouveau : `src_v2_sha` 34da165071de, prompt
   v9 b4062fbb60ee. Ce sont le code et le texte corrigés après le diagnostic
   (`../2026-10-28_eclaireur_chiffres/DIAGNOSTIC.md`) :
   - règle de même proposition stricte, tolérances retirées après le test de falsification ;
   - libellé à parenthèse imbriquée résolu ;
   - B243 ;
   - valeur d'ensemble B241, inerte ici (pas d'ensemble hors de la v2s) ;
   - v9 : chaque puce chiffrée reprend l'identifiant, « Texte publié par la source » n'est pas une valeur.
   Base, corpus, cerveau Mistral, date figée 2026-10-13 : inchangés.
2. **Tours** :
   - vertical : V-INF-10, V-INF-11, V-INF-12, V-INF-14, V-INF-16, V-INF-21, V-MAT-02, V-MAT-04, V-SAN-04, V-SAN-12,
     V-SAN-19, V-SAN-20 ;
   - lot v2 : PIE-02 ;
   - soit 19 tours.
   Les 5 tours du 1er passage (V-INF-02, V-INF-03, V-INF-05) ne sont pas rejoués.
3. **Budget** : registre `budget.json` de ce tag, au coût facturé, plafond Mistral **2,50 USD**. Réserve par
   conversation : 0,30 USD. Le 1er passage a mesuré un maximum de 0,253703 USD facturés pour une conversation
   (`../2026-10-28_eclaireur_chiffres/budget.json`).
4. **Rapport sur les 24 tours** :
   - chaque mesure est donnée pour les 19 tours de la reprise (code final), pour les 5 du 1er passage (code d'avant le
     diagnostic, à lire avec lui), puis en total ;
   - le coût total additionne les deux registres : 0,555371 USD facturés au 1er passage, plus les appels coupés non
     mesurés (DIAGNOSTIC section 1) ;
   - lecture : `lire_eclaireur.py` de ce dossier (celle du 1er passage, étendue aux deux dossiers).
5. **Les 3 réponses** restent celles choisies avant tout appel : V-INF-11.0 et V-SAN-19.1, jouées ici, et V-INF-05.1,
   jouée au 1er passage (sous l'ancien code, rendue par le secours après une échéance : elle est montrée telle quelle,
   avec cette mention).
6. **Arrêts** : ceux de la règle (plafond, plus de 10 % de tours en erreur, C: sous 15 Go, mémoire disponible sous
   3 Go au départ de chaque banc). Le lanceur s'arrête aussi à son premier échec, sans enchaîner le banc suivant.
