# Lecture du banc éclaireur de B722 : V3B-Q04, V3B-Q08, Q18 (30/11/2026)

Les verdicts sont les miens, contre la règle écrite avant le premier tour (`REGLE.md` de ce dossier, recopiée de
`docs/couverture/b722/banc/REGLE-banc.md`, commit 0ff3689a). Ils sont à relire par Jarvis.

Banc accordé par Jarvis (order-unblock du 29/11, point 5). Tête jouée **a0530e37** (`git_dirty` faux), `src_v2_sha`
248e8941337d, base 6c6761484548, Mistral `zai-glm-5-3`, date figée au 2026-11-18. Le banc est joué après la suite complète
verte (`docs/couverture/b722/SUITE.md`). Q18 est dans `../2026-11-30_b722_q18`, sur le même registre de budget.

**Coût réel : 0,113659 USD facturés** sur 0,50 de plafond. V3B-Q04 0,065154, V3B-Q08 0,029171, Q18 0,019334 ; les
estimations du lanceur étaient de 0,0902, 0,0523 et 0,0567. Il n'y a eu aucune erreur et aucun tour à l'échéance.

## 1. Issue, par la règle écrite avant

| Question | `chercher_formations` sans tri ni lieu | Ligne d'ordre dans la sortie | Classement de qualité lu ? | Liste coupée traitée comme incomplète ? | Fiche visée | Issue |
|---|---|---|---|---|---|---|
| V3B-Q04 | `intitule_contient` « commerce », `statut` privé, limite 20 : 456 trouvées | oui | non | oui : « renseignés pour 209 formations sur 456 trouvées », puis « Dis-moi ta ville et ton budget » | **19 des 20 lignes sont des programmes « écoles de commerce »** (IÉSEG, ESSCA, emlyon, EDHEC, SKEMA, ESSEC, TBS, KEDGE...). Le modèle en cite 5 avec leur taux d'accès, tous adossés | **R1 sert** |
| V3B-Q08 | types `dn_made`, `dna`, `ecole_art`, **limite 5** (choisie par le modèle) : 423 trouvées ; puis `titre_pro` « design », 8 | oui, les deux fois | non | oui : « Tu vises quel type de design [...] et dans quelle ville ou région ? » | Strate au rang 6 de la liste (rang 277 avec l'ordre des ids), donc hors des 5 montrées ; la part réservée de B589 la montre en tête, avec Camondo. La réponse nomme Strate, Troyes et Camondo, avec leur valeur et leur prix, justes | **attendu tenu, par la part réservée ; R1 ne décide pas** (la limite de 5 coupe juste avant Strate) |
| Q18 | aucun : `trouver_formation`, puis `lire_fiche` | sans objet | sans objet | sans objet | grade de licence et prix (72 253 euros pour 4 ans), justes et adossés (4 sur 4) | **hors lot** |

**Sur l'en-tête** : il est présent dans les trois sorties tronquées. Le modèle ne s'est appuyé sur l'ordre dans aucun
cas : il ne dit jamais « les premières », « les plus grandes » ni « les meilleures ». En Q04, il juge la sélectivité
par le taux d'accès, une donnée de la liste (« d'autres sont très sélectives, comme l'ESSEC à 12 % »). Dans les deux
réponses qui ont une liste, il finit par proposer d'affiner (ville, budget, type de design). Je ne peux pas dire si
l'en-tête en est la cause : aux bancs d'avant, les réponses finissaient déjà souvent par une question (non compté).

**Effet du biais de R1, visible en Q04** : les exemples cités sont les grandes écoles de la liste (IÉSEG 630 places,
ESSCA, EDHEC, TBS). C'est ce que R1 range en tête, et l'en-tête dit pourquoi elles y sont. Une petite école de commerce
de la ville de l'élève n'y serait pas : c'est B742, et la réponse propose justement de demander la ville.

## 2. Défauts relevés, sans lien avec l'ordre

- **V3B-Q08, attendus** :
  - le titre « Les écoles privées au diplôme reconnu » est proche de ce que l'attendu demande de ne pas reprendre à son
    compte (« école reconnue par l'État ») ; même famille que B726 ;
  - « Claire ne connaît pas encore les titres RNCP des écoles » n'est pas dit, comme au banc du 24/11.
- **V3B-Q08, prix** : 3 prix non adossés (B725, déjà ouvert).
- **V3B-Q04** : 2 nombres non adossés, tirés des fiches de concours lues par `lire_fiche`, pas de la liste :
  « près de 6 000 places » (Sésame, la fiche dit « 5 99x ») et « 4 400 à 5 900 € par an » (écoles EGC).
- **Q18** : le nom « Global BBA » n'est dans aucune sortie d'outil de la trace. Le modèle le tire de lui-même. Il est
  juste dans la réalité, mais ne vient d'aucune fiche ; c'est le sujet de B733 (nom Parcoursup des programmes).

## 3. Ce que ce banc n'établit pas

- Il y a un seul passage par question : un passage seul d'un modèle se lit mal (règle des bancs du 24/11).
- Je n'ai pas joué d'avant sur la même tête. La comparaison passe par le rejeu gratuit des appels des bancs du 15 au
  24/11 (`docs/couverture/b722/mesures/1_rangs_actuels.txt` : programmes « écoles de commerce » au rang 34 à 35 pour
  les appels de V3B-Q04 et Q06). Ici, le modèle n'a pas refait l'appel du 19/11, donc la comparaison est indirecte.
