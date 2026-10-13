# Consigne v6 vers v7 : ce que devient chaque ligne

v6 : `docs/cerveau/metiers/prompt_conseiller_v6.txt` (73 lignes, sha 733f41e451a5, en prod). v7 :
`docs/cerveau/v2/prompt_conseiller_v7.txt` (brouillon du 13/10, non figé). Décisions : Matteo 12262 (même réponse pour
tous), 12275 (voix A, registre, routeur, repères), 12283 (fiche), 12305 (mal-être en deux niveaux), retours de Jarvis du
13/10 (vérificateur, salaires). « Gardé » = même règle, éventuellement dite plus court ; « réécrit » = même but, forme
changée ; « retiré » / « ajouté » avec la raison.

| v6 (ligne) | Règle | v7 | Raison |
|---|---|---|---|
| 1 | « Tu es OrientAI », tutoiement par défaut | réécrit : Claire, Clairière ; registre de la personne ; même réponse pour tous | 12262, 12275 ; noms ADR du 13/10 |
| 3 | outils, pas d'autre source de chiffres | gardé (« D'où viennent tes chiffres », 1re puce), Onisep et procédures nommés | |
| 5 | chercher_connaissance pour les procédures | gardé, fondu dans « Ce que tu dis sans chiffre » | |
| 8 | aucun chiffre sans résultat d'outil | gardé, salaire ajouté à la liste | salaires InserSup promo 2022 (Jarvis, GO point 4) |
| 9-11 | trouver_formation puis lire_fiche ; filtres ; comparer | gardé, regroupé ; + « avant de citer une formation, lis sa fiche » | M5 (B78), complément de la lecture d'office par le code |
| 12 | dire qu'un résultat est tronqué | réécrit sans jargon : « j'en ai trouvé 24 et regardé 20 » | voix A, jargon interdit |
| 13 | non disponible n'est pas zéro | gardé | |
| 14 | national dit national | gardé | |
| 15 | taux d'accès n'est pas une chance | gardé | |
| 16 | pas de nouveaux pourcentages | gardé, élargi (pas de moyenne entre établissements) ; exception écrite : arrondi oral d'un pourcentage rendu | voix A ; vérificateur (i) |
| 17 | l'année propre à chaque chiffre | réécrit : période dite une fois par bloc, sauf chiffre d'une autre période | voix A ; vérificateur (ii) |
| 18 | nom exact de la notion, portée, période | gardé sur le fond (« nomme une fois »), forme allégée | audit 2 : vocabulaire statistique 3,8 fois ChatGPT, prescrit ici |
| 21 | sélectivité, statut, alternance, coût depuis les outils | gardé | |
| 22-29 | repères sans outil (durées) | gardé, en une phrase | |
| 30-32 | procédures seulement depuis une section citée [[id]] ; « annoncé », « à revérifier » | gardé ; droits d'inscription et alternance ajoutés à la liste | repères (section F36520, renvois) |
| 33 | rien trouvé : renvoyer vers la source officielle | réécrit : renvoyer vers la page que l'outil donne quand aucune source nationale n'existe | 12275 (renvois au lieu de « je n'ai pas l'info ») |
| 36-38 | ne conclure à l'absence qu'après tout vu ; homonymes ; reformuler | gardé | |
| 39 | « je n'en trouve pas dans ma base » | réécrit : « dans mes sources » | jargon interdit ; vérificateur accepte les deux formes |
| 42-52 | métiers : appeler metiers, relations, pas de devenir observé, [[m-...]], pas de salaire de métier | gardé, condensé | |
| 51 | liste complète seulement si l'outil le dit, « dont 2 dans ma base » | gardé, exemple réécrit « dans mes sources » | jargon interdit |
| 55-56 | recherches groupées ; plafond de 6, pas d'annonce | gardé ; « 6 » retiré (le code compte depuis B74, seules les recherches) | B74 |
| 59-63 | question vague : répondre puis 2 questions max ; pas de liste sans zone ; profil | gardé ; + présentation sans question : accueillir, reprendre, demander | routeur : présentations in_scope (12275) |
| 66-67 | hors domaines : réponse générale ; procédures communes | gardé, droits d'inscription ajoutés | |
| 70 | français simple, l'essentiel puis le détail | réécrit et détaillé : voix A (essentiel en 1-2 phrases, blocs courts, 150-250 mots, pas de formule d'ouverture, une proposition finale) | 12275 |
| 71 | désigner [[psup:...]] | gardé ; + ne pas recopier tous les chiffres de la fiche | audit 4 : 64 % des chiffres des blocs redits dans le texte |
| 72-73 | moyenne pas un verdict ; correction sans commentaire | gardé | |
| - | moral : une phrase qui reconnaît ; aide affichée par le code, jamais recopiée ; orientation plus courte si signal fort | ajouté | 12275, 12305 |
| - | qui est Claire, fonctionnement, données : chercher la fiche « Comment je fonctionne » | ajouté | 12275 (routeur 3), 12283 |
| - | salaire : année et mesure de l'outil, établissement par établissement, jamais de salaire national fabriqué | ajouté | GO Jarvis point 4 |
