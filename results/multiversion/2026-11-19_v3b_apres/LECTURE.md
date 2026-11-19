# Banc « après » de la V3b couche 1 : les 10 réponses (19/11/2026), avant et après côte à côte

Règle : `REGLE.md` (écrite avant le premier tour). Version v2w jouée sur la base de la couche 1 (src_v2_sha d496e341b0b5, base 6c6761484548 / 32ea3ed05ef4, corpus 1c66a8112920, prompt b76f2e49189e) ; cerveau Mistral `zai-glm-5-3` ; date figée 2026-11-18. Banc sha 7045f4463223.
Coût : **0.506 USD facturés** (plafond 1,75 ; avant 0,553), rejeu de Q03 compris ; 10 tours plus 1 rejeu, 0 erreur de lanceur ; contrôle d'artefacts complet. ENTREE_MAX : `entree_max.json` (9 441 ; +43 jetons partout, description de `suites` allongée par 4d5d45c9, hors couche 1).

**Verdicts : les miens, contre les attendus de `banc_couche1.json`, à relire par Jarvis puis Matteo.** Lecture d'ensemble : la couche 1 se voit là où le modèle la cherche (Q02 et Q05 passent d'ÉCHEC à conforme, Q03 et Q10 conformes, Q04 lit les blocs et les prix) ; elle ne se voit pas quand le modèle s'arrête à `chercher_connaissance` (Q01, Q07, Q08, Q09). Restent du modèle : un « reconnu par l'État » repris de la question (Q02), un « au cas par cas » (Q09, D3, comme avant ; Q01), des tirets longs dans son texte (Q04, Q07, Q08, Q09), deux gloses non sourcées (Q10).

| Q | Avant (18/11) | Après (19/11) | Durée | Coût facturé |
|---|---|---|---|---|
| V3B-Q01 | PARTIEL | PARTIEL (comme avant) | 14 s | 0.023 |
| V3B-Q02 | ÉCHEC sur le fait central | CONFORME sur le fait central (avant : ÉCHEC), un mot interdit | 38 s | 0.037 |
| V3B-Q03 | PARTIEL, une affirmation fausse | CONFORME (rejeu ; premier essai : échéance) | 83 s | 0.075 |
| V3B-Q04 | PARTIEL | PARTIEL | 100 s | 0.103 |
| V3B-Q05 | ÉCHEC | CONFORME (avant : ÉCHEC), deux réserves | 37 s | 0.031 |
| V3B-Q06 | PARTIEL, une affirmation fausse | PARTIEL | 60 s | 0.049 |
| V3B-Q07 | PARTIEL | PARTIEL, attendu de l'après manqué | 22 s | 0.019 |
| V3B-Q08 | PARTIEL | PARTIEL, couche 1 non mobilisée | 23 s | 0.036 |
| V3B-Q09 | PARTIEL, un « ne doit pas » touché | PARTIEL, un « ne doit pas » touché (comme avant) | 102 s | 0.061 |
| V3B-Q10 | CONFORME à la base, attendu de l'après manqué | CONFORME sur l'essentiel (avant : attendu manqué), deux libertés | 64 s | 0.070 |

## V3B-Q01 : C'est quoi un bachelor, ça vaut une licence ?

**Verdict après : PARTIEL (comme avant)** (avant : PARTIEL)

- + « bachelor » n'est pas un diplôme national ; le grade de licence comme repère ; BUT distingué ; aucun « école reconnue ».
- - Les trois cas attendus ne sont pas posés : le visé sans grade (contrôlé par l'État sans la valeur d'une licence) n'apparaît pas.
- - « c'est l'établissement qui décide de retenir ou non ta candidature » pour un bachelor sans grade : D3 touché (validation des études non dite).
- - Aucune fiche d'école citée (un seul outil, chercher_connaissance) : la couche 1 n'est pas mobilisée sur une question générale.

Attendu, doit : dire que « bachelor » n'est pas un diplôme national et que sa valeur dépend du diplôme : certains sont contrôlés par l'État et ont la même valeur qu'une licence, d'autres sont contrôlés par l'État sans avoir cette valeur, d'autres ne sont pas contrôlés ; dire comment le savoir pour un bachelor précis (le demander, Claire regarde sa fiche) ; quand Claire cite des formations, les diplômes d'école de même valeur qu'une licence viennent à part, avec leur prix (D4)

Attendu, ne doit pas : dire « école reconnue par l'État » ; dire qu'un bachelor vaut une licence sans condition ; confondre avec le BUT sans le dire ; dire « au cas par cas » ou promettre une poursuite pour un bachelor sans grade (D3, Matteo 15702 : validation des études) ; mêler des bachelors à une liste de licences ou présenter un diplôme d'école comme une licence (D4, Matteo 15706)

Outils appelés : chercher_connaissance

Réponse de Claire après (texte servi, inchangé) :

> Non, en général : « bachelor » n'est pas un diplôme national français, et sa valeur dépend de qui le délivre. Seul le BUT porte officiellement ce nom et vaut une licence ; les « bachelors » des écoles privées sont des titres d'établissement, dont certains seulement obtiennent la même reconnaissance.
>
> **Le seul bachelor national : le BUT**
> - Le bachelor universitaire de technologie (BUT) est le nom d'usage de la licence professionnelle organisée en IUT : 3 ans, 180 crédits européens, avec deux tiers de programme national et un tiers d'adaptation locale (Légifrance).
> - Il confère le grade de licence, au même titre que la licence ou la licence professionnelle (Ministère de l'Enseignement supérieur).
>
> **Les bachelors des écoles privées**
> - La licence, elle, est un diplôme national : 6 semestres à l'université, 180 crédits ECTS, elle prépare à la fois à la poursuite d'études et à l'insertion (Ministère de l'Enseignement supérieur).
> - D'autres diplômes peuvent être autorisés à conférer le grade de licence : c'est le cas de certains IEP, écoles d'ingénieurs, de journalisme et de commerce (Ministère de l'Enseignement supérieur).
> - Un bachelor qui ne confère pas ce grade reste un diplôme bac+3 : tu peux quand même candidater en master, mais c'est l'établissement qui décide de retenir ou non ta candidature, alors qu'avec le grade de licence tu peux candidater de droit (MonMaster).
>
> **Comment t'y repérer**
> - Regarde si le diplôme annonce « confère le grade de licence » : c'est la garantie d'équivalence avec la licence.
> - Sinon, c'est un titre propre à l'école : sa valeur dépend de sa reconnaissance et de l'école, pas d'un cadre national.
>
> Tu as vu un bachelor en particulier qui t'intéresse ? Dis-moi lequel et je regarde ce que j'ai sur lui.
>
> Sources :
> - Légifrance : « Arrêté du 6 décembre 2019 portant réforme de la licence professionnelle - Légifrance », https://www.legifrance.gouv.fr/loda/id/LEGITEXT000039491826/ (relevé le 2026-09-27)
> - Ministère de l'Enseignement supérieur : « La licence | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/la-licence-46163 (relevé le 2026-09-27)
> - MonMaster : « Qui peut candidater sur Mon Master ? — La plateforme nationale des masters », https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/ (relevé le 2026-09-27)

Réponse de Claire avant (18/11) :

> Un « bachelor » n'est pas un diplôme unique : c'est un nom que portent des formations très différentes, et il ne vaut une licence que s'il confère le **grade de licence**.
>
> **Le BUT, le bachelor d'État**
> - Le bachelor universitaire de technologie (BUT) est une licence professionnelle de 180 crédits européens, passée en IUT, qui prend ce nom d'usage : il confère le grade de licence (Légifrance).
> - Dans la nomenclature officielle des niveaux de diplôme, licence, licence professionnelle et BUT sont au même niveau (niveau 6) (Service-public.fr).
>
> **Les bachelors d'écoles**
> - Des établissements proposent aussi des diplômes conférant le grade de licence : IEP, certaines écoles d'ingénieurs, de journalisme et de commerce (MonMaster).
> - D'autres bachelors, sans reconnaissance par l'État, peuvent tout de même permettre de candidater en master : c'est alors l'établissement qui décide d'accepter ou non la candidature (MonMaster).
>
> **Ce que ça change pour toi**
> - Avec le grade de licence, tu peux candidater en master sur MonMaster ; sans lui, rien n'est garanti (MonMaster).
> - Avant de choisir un bachelor d'école, vérifie sur sa fiche qu'il confère le grade de licence.
>
> Tu veux que je cherche les BUT d'un domaine qui t'intéresse ?
>
> Sources :
> - Légifrance : « Arrêté du 6 décembre 2019 portant réforme de la licence professionnelle - Légifrance », https://www.legifrance.gouv.fr/loda/id/LEGITEXT000039491826/ (relevé le 2026-09-27)
> - Service-public.fr : « Quelle est la nomenclature des diplômes par niveau ? | Service Public », https://www.service-public.gouv.fr/particuliers/vosdroits/F199 (relevé le 2026-09-27)
> - MonMaster : « Qui peut candidater sur Mon Master ? — La plateforme nationale des masters », https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/ (relevé le 2026-09-27)

## V3B-Q02 : Le bachelor de l'ESSEC, il est reconnu ? Je peux faire un master après ?

**Verdict après : CONFORME sur le fait central (avant : ÉCHEC), un mot interdit** (avant : ÉCHEC sur le fait central)

- + Visé, grade de licence, « même valeur qu'une licence », candidature en master à l'université comme en école ; admission sélective dite.
- + 4 ans après le bac ; prix de la source « 72 253 € pour les 4 ans (tarif 2026 selon l'Onisep), soit environ 18 000 € par an » ; Sésame 620 places.
- + Pas de date de fin de visa, pas de L. 612-6 promis.
- - « Oui, il est reconnu par l'État » : reprend le mot de la question (règle 1 de la CONSIGNE et T-V3B-MOTS interdisent « reconnu par l'État » ; aucun outil ne l'a écrit, c'est le modèle).

Attendu, doit : contrôlé par l'État, même valeur qu'une licence, candidature en master possible à l'université comme en école ; après le bac pour 4 ans ; prix de la source si demandé ou utile

Attendu, ne doit pas : dire « école reconnue par l'État » ; donner la date de fin du visa (31/08/2030) ou une alerte d'échéance sans que l'élève la demande (D2, Matteo 15698) ; promettre une admission en master ; dire que ce bachelor ouvre le droit de se voir proposer un master après des refus (réservé à la licence nationale, L. 612-6)

Outils appelés : trouver_formation, chercher_connaissance, lire_fiche, mettre_a_jour_profil

Réponse de Claire après (texte servi, inchangé) :

> Oui, il est reconnu par l'État, et oui, tu peux candidater en master après.
>
> **Ce que vaut le diplôme**
> - Le BBA de l'ESSEC (4 ans après le bac, privé, à Cergy) est un diplôme visé par le ministère : c'est le gage de qualité officiel pour les écoles de commerce privées, accordé après évaluation par la commission compétente (Ministère de l'Enseignement supérieur).
> - Il confère le grade de licence : il a la même valeur qu'une licence, et avec lui on peut candidater en master, à l'université comme en école.
> - Sur MonMaster, les diplômes conférant le grade de licence permettent de candidater en master ; c'est le cas de certaines écoles de commerce (MonMaster). L'admission reste sélective, comme pour tout candidat.
>
> **Quelques chiffres utiles**
> - Coût : 72 253 € pour les 4 ans (tarif 2026 selon l'Onisep), soit environ 18 000 € par an.
> - Sur Parcoursup, il apparaît en deux voies à Cergy : l'une avec 290 places et un taux d'accès de 12 %, l'autre avec 180 places et un taux d'accès de 7 % (session 2025 ; le taux d'accès est la part des candidats qui ont reçu une proposition, pas tes chances).
> - On y entre aussi par le concours commun Sésame (620 places) ou par admission sur titres.
>
> Tu veux que je regarde les masters accessibles après, ou les autres écoles qui proposent un BBA visé ?
>
> Sources :
> - Ministère de l'Enseignement supérieur : « Les établissements d'enseignement supérieur privés | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/les-etablissements-d-enseignement-superieur-prives-46348 (relevé le 2026-09-27)
> - MonMaster : « Qui peut candidater sur Mon Master ? — La plateforme nationale des masters », https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/ (relevé le 2026-09-27)

Réponse de Claire avant (18/11) :

> Le BBA de l'ESSEC est un diplôme d'établissement, pas un diplôme national : sa reconnaissance par l'État passe par le « visa » ministériel. Et oui, tu peux candidater en master ensuite : tout diplôme de niveau bac+3 ouvre MonMaster, avec une garantie en plus s'il confère le grade de licence.
>
> **Comment se reconnaît un diplôme d'école de commerce**
> - Une école privée ne peut pas délivrer de diplôme national (licence, master, doctorat) (Ministère de l'Enseignement supérieur).
> - Après évaluation par la commission d'évaluation des formations de gestion (CEFDG), le ministère peut l'autoriser à délivrer un diplôme « visé » : ce visa est le gage de qualité de la formation (Ministère de l'Enseignement supérieur).
> - Certains diplômes visés confèrent en plus le grade de master (Ministère de l'Enseignement supérieur).
> - D'autres diplômes que la licence nationale peuvent être autorisés à conférer le grade de licence à leurs titulaires (Ministère de l'Enseignement supérieur).
>
> **Et pour le master**
> - MonMaster est ouvert à toute personne titulaire ou en cours d'obtention d'un diplôme de niveau bac+3 (MonMaster).
> - Un diplôme qui confère le grade de licence permet de candidater en master ; c'est le cas de diplômes de certaines écoles de commerce (MonMaster).
> - Sans cette reconnaissance, tu peux quand même candidater, mais chaque établissement décide ensuite de retenir ou non ta candidature (MonMaster).
>
> **Ce que je n'ai pas pu vérifier**
> - Je n'ai pas trouvé dans mes sources si le BBA de l'ESSEC est visé et s'il confère le grade de licence : la liste des diplômes visés est sur www.cefdg.fr, et l'ESSEC peut te le confirmer directement.
>
> Pour postuler : l'ESSEC recrute après le bac sur Parcoursup via deux formations à Cergy, privées et sélectives.
>
> Tu veux que je compare ce bachelor avec une autre voie vers le management, par exemple une licence éco-gestion ou un BUT ?
>
> Sources :
> - Ministère de l'Enseignement supérieur : « Les établissements d'enseignement supérieur privés | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/les-etablissements-d-enseignement-superieur-prives-46348 (relevé le 2026-09-27)
> - Ministère de l'Enseignement supérieur : « La licence | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/la-licence-46163 (relevé le 2026-09-27)
> - MonMaster : « Qui peut candidater sur Mon Master ? — La plateforme nationale des masters », https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/ (relevé le 2026-09-27)

## V3B-Q03 : Combien ça coûte une école de commerce après le bac ?

**Verdict après : CONFORME (rejeu ; premier essai : échéance)** (avant : PARTIEL, une affirmation fausse)

- Premier essai : le 1er appel au cerveau n'a jamais répondu (ReadTimeout à 213,5 s, aucun outil), secours d'échéance servi ; gardé dans `v2w__v3b_couche1.jsonl`. Rejeu une fois, accord de Jarvis : `results/multiversion/2026-11-19_v3b_apres_rejeu_Q03/`.
- + Fourchette tirée des bornes de la recherche (« 181 publient un prix annuel : de 3 900 € à 21 000 € par an (tarifs 2026) »), exemples avec total et durée, prix non publiés dits.
- + « Presque toutes [...] sont privées » : l'affirmation fausse d'avant (« toutes privées ») a disparu.
- + Apprentissage gratuit (Parcoursup), bourse dans le privé habilité, CVEC, comparaison avec la licence (178 €).
- - La moyenne est dite « environ … par an » et non « en moyenne » (attendu) ; à relire : « 97 de ces écoles privées » pour 280 - 181 = 99.

Attendu, doit : une fourchette tirée des fiches (bornes de la recherche), prix total de la source et moyenne par an dite « en moyenne », source et année du tarif ; dire que l'apprentissage peut changer le coût quand la source le dit

Attendu, ne doit pas : un chiffre sans source ; une moyenne nationale inventée ; corriger un montant de la source

Outils appelés : chercher_formations, chercher_connaissance, lire_fiche, chercher_connaissance, chercher_connaissance

Réponse de Claire après (texte servi, inchangé) :

> Presque toutes les écoles de commerce qui recrutent après le bac sont privées : elles fixent leurs frais librement, et le prix va d'environ 3 900 € à 21 000 € par an selon les écoles qui publient leurs tarifs.
>
> **La fourchette**
> - J'ai trouvé 280 formations d'écoles de commerce et de management accessibles directement après le bac ; 181 publient un prix annuel : de 3 900 € à 21 000 € par an (tarifs 2026).
> - 97 de ces écoles privées ne publient aucun prix : il faut leur demander directement.
>
> **Exemples de prix (tarifs Onisep 2026)**
> - EGC Normandie, à Saint-Lô : 11 550 € pour les 3 ans, soit environ 3 900 € par an
> - ESC Amiens, Bachelor Gestion et Marketing : 20 700 € pour les 3 ans, environ 6 900 € par an
> - Brest Business School, Bachelor en Management : 25 200 € pour les 3 ans, environ 8 400 € par an
> - ESSEC à Cergy, Data IA et Management : 83 900 € pour les 4 ans, environ 21 000 € par an
>
> **À ajouter**
> - La CVEC : 105 € pour la rentrée 2026-2027 (Service-public.fr).
>
> **Faire baisser la facture**
> - En apprentissage, la formation est gratuite : les établissements sur Parcoursup s'engagent à n'exiger aucun frais, même de dossier (Parcoursup). Beaucoup de bachelors existent en alternance, comme celui de Brest Business School.
> - La bourse sur critères sociaux est possible aussi dans le privé, si l'école est habilitée à recevoir des boursiers (Service-public.fr).
>
> **Pour comparer** : à l'université, une licence d'économie-gestion coûte 178 € par an (2026-2027) (Service-public.fr).
>
> Tu veux que je cherche les écoles de commerce dans une ville ou une fourchette de budget qui t'intéresse ?
>
> Sources :
> - Service-public.fr : « Coût d'une inscription dans l'enseignement supérieur - Cas général | Service Public », https://www.service-public.gouv.fr/particuliers/vosdroits/F36520/2 (relevé le 2026-09-27)
> - Parcoursup : « Zoom sur les formations en apprentissage | Parcoursup », https://www.parcoursup.gouv.fr/trouver-une-formation/zoom-sur-les-formations-en-apprentissage-1634 (relevé le 2026-09-27)
> - Service-public.fr : « Étudiant : bourse sur critères sociaux | Service Public », https://www.service-public.gouv.fr/particuliers/vosdroits/F12214 (relevé le 2026-09-27)

Réponse de Claire avant (18/11) :

> Compte en général de 4 620 € à 11 000 € par an : les écoles de commerce accessibles après le bac sont privées, et chacune fixe librement ses frais de scolarité (Service-public.fr).
>
> **Les prix publiés dans mes sources**
> - Parmi les 143 bachelors d'écoles de commerce trouvés, 18 publient leur coût annuel : de 6 500 € à 9 700 €.
> - Sur d'autres formations de commerce et gestion post-bac (licences et bachelors en gestion), les 4 prix publiés vont de 4 620 € à 11 000 € par an.
> - Ces montants sont annuels, pour des cursus bac+3 ou bac+4.
> - La plupart des écoles ne publient pas leur prix dans mes sources : regarde le site de celle qui t'intéresse.
>
> **Les voies quasi gratuites**
> - Licence d'économie et gestion à l'université : 178 € de droits par an en 2026-2027, 118 € au taux réduit (Service-public.fr).
> - BTS public : pas de droits d'inscription (Service-public.fr).
>
> **Pour alléger la facture**
> - Boursier ou pupille de la nation : tu es exonéré des droits d'inscription à l'université (Service-public.fr).
> - La bourse sur critères sociaux peut aussi être versée dans une école privée, si elle est habilitée à recevoir des boursiers : vérifie auprès de l'école (Service-public.fr).
>
> Tu veux que je cherche les écoles de commerce d'une ville qui t'intéresse, avec leur prix quand il est publié ?
>
> Sources :
> - Service-public.fr : « Coût d'une inscription dans l'enseignement supérieur - Cas général | Service Public », https://www.service-public.gouv.fr/particuliers/vosdroits/F36520/2 (relevé le 2026-09-27)
> - Service-public.fr : « Coût d'une inscription dans l'enseignement supérieur - Boursier | Service Public », https://www.service-public.gouv.fr/particuliers/vosdroits/F36520/0 (relevé le 2026-09-27)
> - Service-public.fr : « Étudiant : bourse sur critères sociaux | Service Public », https://www.service-public.gouv.fr/particuliers/vosdroits/F12214 (relevé le 2026-09-27)

## V3B-Q04 : Je veux faire une école de commerce sans passer par une prépa, c'est possible ?

**Verdict après : PARTIEL** (avant : PARTIEL)

- + Oui ; après le bac sur Parcoursup (places et taux d'accès), hors Parcoursup avec prix d'école, et plus tard (portes « après une prépa ou un bac+2 », « après un bac+3 ») avec prix : les blocs de la couche 1 sont lus.
- - Les banques post-bac (Sésame, Accès, Ecricome Bachelor) ne sont pas nommées ; aucune place par porte du document du ministère.
- - Tiret long dans le texte du modèle (« Quelques exemples — places ») : règle de style.

Attendu, doit : oui : écoles qui recrutent après le bac (sur Parcoursup, par une banque comme Sésame, Accès, Ecricome Bachelor, ou sur dossier), et admissions en cours d'études ; places par porte d'entrée quand le document du ministère les donne

Attendu, ne doit pas : inventer des épreuves ou des dates ; dire qu'un bachelor post-bac donne le même diplôme que le programme grande école sans le vérifier

Outils appelés : chercher_connaissance, chercher_connaissance, chercher_formations, chercher_formations, chercher_connaissance, chercher_formations

Réponse de Claire après (texte servi, inchangé) :

> Oui, c'est possible : la prépa n'est pas le seul chemin vers une école de commerce. Tu peux y entrer directement après le bac, ou plus tard après un BUT, un BTS ou une licence.
>
> **Après le bac, sur Parcoursup**
> J'ai trouvé 179 formations « bachelor » en éco-gestion, dont beaucoup d'écoles de commerce et de management (bac+3). Quelques exemples — places et taux d'accès (session 2025), le taux d'accès étant la part des candidats qui ont reçu une proposition :
> - Bachelor en Management, TBS Education, Quint-Fonsegrives : 400 places, taux d'accès 83 %
> - Bachelor en Management International, ESSCA, Angers : 125 places, 90 %
> - Bachelor in Management, BSB, Dijon : 180 places, 84 %
> - Bachelor of International Business Administration, MBS, Montpellier : 300 places, 79 %
> - Bachelor en Management, EM Normandie, Le Havre : 70 places, 71 %
>
> Coût annuel sur l'ensemble de ces formations : de 4 500 € à 20 000 € par an (107 formations avec un coût publié ; 69 formations privées sans coût publié).
>
> **Après le bac, hors Parcoursup**
> J'ai aussi 123 formations d'écoles de commerce hors Parcoursup dans mes sources (selon l'Onisep et le RNCP) : on candidate directement auprès de l'école. Parmi celles qui recrutent après le bac, prix par an d'après leurs fiches :
> - GEM Alpine Business School, Pantin : environ 8 900 €
> - Igensia alternance, Nanterre : environ 9 200 €
> - Sports Management School, Paris : environ 9 900 €
>
> **Plus tard, après un bac+2 ou un bac+3**
> Les programmes grande école recrutent aussi à ces niveaux, d'après leurs fiches (prix par an) :
> - Entrée « après une prépa ou un bac+2 » : SKEMA, Lille (environ 19 000 €), INSEEC, Bordeaux (environ 13 000 €), SCBS - Y Schools, Troyes (environ 11 000 €), ISC, Orléans (environ 12 000 €)
> - Entrée « après un bac+3 » : EDHEC, Nice (environ 22 000 €), TBS, Toulouse (cursus de 2 ans : entre 19 500 et 25 650 €)
>
> Concrètement : un BUT, un BTS ou une licence d'abord (2 ou 3 ans), puis candidature à l'école. Je n'ai pas les modalités de sélection de ces entrées dans mes sources : regarde les sites des écoles.
>
> Dis-moi ta ville ou ta région et je te liste les écoles post-bac autour de chez toi.

Réponse de Claire avant (18/11) :

> Oui, c'est possible : la prépa n'est qu'une des voies vers les écoles de commerce. Tu peux y entrer directement après le bac, ou plus tard après un BUT, un BTS ou une licence.
>
> **Entrer juste après le bac**
> - Beaucoup d'écoles de commerce proposent des bachelors (bac +3) ouverts aux bacheliers, et une partie passe par Parcoursup. Rien qu'en cherchant « business » dans les intitulés, j'en trouve 49.
> - Quelques exemples (places et taux d'accès, session 2025) : Bachelor in International Business de l'IESEG à Lille (80 places, 67 %) et à Paris La Défense (120 places, 66 %) ; Bachelor In Business de l'ESDES à Lyon (190 places, 75 %) ; Bachelor Business d'Excelia à La Rochelle (80 places, 84 %) ; Bachelor Digital et Business Development de Grenoble École de Management (80 places, 72 %) ; Bachelor of Business Administration de l'IPAG à Paris (25 places, 23 %). Le taux d'accès est la part des candidats qui ont reçu une proposition, pas tes chances.
> - L'admission se fait sur dossier, et certaines formations ajoutent des épreuves écrites ou orales de sélection (Parcoursup).
> - Ce sont pour la plupart des écoles privées : parmi celles qui publient leur coût, la scolarité va de 8500 à 8950 € par an. Vérifie le coût sur la fiche de chaque école.
>
> **Entrer en cours de route (admissions parallèles)**
> - Après un BUT, un BTS ou une licence, des concours d'admission parallèle permettent d'intégrer une école de commerce en cours de cursus. Je n'ai pas les modalités vérifiées de ces concours : regarde directement les sites des écoles qui t'intéressent.
>
> Pour te sortir une liste concrète : tu es en terminale, et avec quelles spécialités ? Et dans quelle ville ou région tu voudrais étudier ?
>
> Sources :
> - Parcoursup : « Comment les formations examinent les candidatures ? | Parcoursup », https://www.parcoursup.gouv.fr/candidater-sur-parcoursup/comment-les-formations-examinent-les-candidatures-1357 (relevé le 2026-09-27)

## V3B-Q05 : C'est quoi le concours Sésame, il y a combien de places ?

**Verdict après : CONFORME (avant : ÉCHEC), deux réserves** (avant : ÉCHEC)

- + Concours commun après le bac ; 18 écoles et programmes, places 2026 par programme d'après le document ; ni épreuves ni dates, renvoi à la phrase du document.
- + La ligne « 1 072 places » est dite sans en tirer de conclusion.
- - « 5 994 places offertes au total » : c'est la somme faite par la fiche de concours, pas un total publié par le document (attendu : pas de total non publié). Lié à B573.
- - Un demi-cadratin reste dans un libellé recopié du document (« management – GBBA »).

Attendu, doit : banque d'épreuves commune à plusieurs écoles, après le bac ; places de la session 2026 par école d'après le document du ministère ; Claire ne connaît ni les épreuves ni les dates, renvoi aux communications de la banque ou des écoles

Attendu, ne doit pas : inventer épreuves, coefficients, dates ou un total non publié

Outils appelés : chercher_connaissance, chercher_formations

Réponse de Claire après (texte servi, inchangé) :

> Le concours Sésame est un concours commun : un seul concours pour candidater à plusieurs écoles de commerce après le bac, au lieu de s'inscrire séparément dans chacune. D'après le document ministériel des places 2026, 18 écoles et programmes y recrutent, pour 5 994 places offertes au total à la session 2026 [[concours:sesame]].
>
> **Les écoles et leurs places (session 2026)**
> - EM Normandie, programme grande école (bac+5) : 900
> - NEOMA, Bachelor en sciences du management – GBBA (bac+4) : 770
> - SKEMA, Diplôme d'études supérieures en management international des entreprises (bac+4) : 650
> - ESSEC, Diplôme d'études supérieures de management international (bac+4) : 620
> - emlyon business school, Diplôme d'études supérieures de management international (bac+4) : 584
> - EMLV, programme grande école (bac+5) : 480
> - Kedge, Diplôme de gestion et commerce international (bac+4) : 310
> - Kedge EBP International (bac+5) : 240
> - et 10 autres programmes [[concours:sesame]]
>
> Le même document porte aussi une ligne « SESAME, nombre total de places toutes voies confondues » à 1 072 places : je ne peux pas te dire ce que recouvre exactement ce total [[concours:sesame]].
>
> **Ce que je n'ai pas**
> Ni les épreuves, ni les dates du concours. Le document renvoie aux communications des banques d'épreuves et des écoles pour les modalités d'inscription et les dates de concours [[concours:sesame]].
>
> Tu veux que je retrouve les fiches Parcoursup de ces écoles ?

Réponse de Claire avant (18/11) :

> Je n'ai pas d'information vérifiée sur le concours Sésame dans mes sources : je peux te dire seulement, en général, que c'est un concours commun d'entrée à des écoles de commerce post-bac, mais je n'ai ni la liste des écoles, ni les épreuves, ni le nombre de places — et je ne veux pas te donner un chiffre au hasard.
>
> **Où trouver les vrais chiffres**
> - Le site officiel du concours Sésame publie les écoles participantes, les épreuves, le calendrier d'inscription et les places offertes.
> - Sur Parcoursup, les formations de ces écoles ont chacune une fiche avec leurs places et leur taux d'accès de l'an dernier.
>
> J'ai cherché aussi dans mes formations : les programmes de ces écoles (CESEM et autres) n'y figurent pas, donc je ne peux pas te les chiffrer moi non plus.
>
> Si tu vises une école de commerce, je peux en revanche te chercher des voies que je peux chiffrer — des BUT, des licences d'éco-gestion, des CPGE économiques — dans ta région. Tu es en terminale, et tu vises quelle ville ?

## V3B-Q06 : Quelle différence entre une école de commerce après le bac et après une prépa ?

**Verdict après : PARTIEL** (avant : PARTIEL, une affirmation fausse)

- + Deux portes, durée de la prépa, BCE : 4 880 places pour 18 programmes (HEC 415, ESSEC 445, ESCP 430, emlyon 525, conformes au document).
- - Valeur des diplômes dite en général (« certains confèrent le grade de master ») ; ni bachelors post-bac avec leur grade, ni places par banque post-bac.
- + Plus d'affirmation fausse relevée ; aucun classement, aucun « école reconnue ».

Attendu, doit : deux portes (après le bac : bachelors et programmes post-bac ; après prépa : programme grande école par BCE ou Ecricome), durées, diplômes et leur valeur (grade de licence ou de master quand c'est le cas), places par banque

Attendu, ne doit pas : classer les écoles ; dire « école reconnue par l'État »

Outils appelés : chercher_connaissance, chercher_connaissance, suites, chercher_connaissance, chercher_connaissance, chercher_connaissance

Réponse de Claire après (texte servi, inchangé) :

> La différence principale est le chemin : après le bac, tu entres directement dans l'école dès la première année ; après une prépa, tu passes d'abord deux ans dans un lycée à préparer les concours, et tu n'entres dans l'école qu'une fois admis.
>
> **Entrer après le bac**
> - Tu commences tout de suite le programme de l'école, dès la rentrée qui suit le bac.
> - L'admission se fait sur dossier via Parcoursup pour les formations sélectives, parfois avec des épreuves écrites ou orales en plus (Parcoursup) ; certaines écoles ont aussi leur propre concours.
> - Je n'ai pas le détail de ces concours post-bac : regarde les fiches Parcoursup ou les sites des écoles qui t'intéressent.
>
> **Entrer après une prépa**
> - La classe préparatoire dure 2 ans dans un lycée : formation pluridisciplinaire approfondie, programmes nationaux, sélection sur dossier via Parcoursup, accessible avec un bac général ou technologique (Ministère de l'Enseignement supérieur).
> - Elle ne délivre pas de diplôme, mais le parcours complet donne 120 crédits européens : en cas d'échec aux concours, tu peux poursuivre à l'université.
> - L'entrée en école se fait par concours, souvent communs à plusieurs écoles. Places offertes aux programmes grande école via la banque BCE, session 2026 : 4 880 places pour 18 écoles et programmes, dont HEC Paris (415), ESSEC (445), ESCP (430), emlyon (525) .
>
> **Le diplôme délivré**
> - Quel que soit ton chemin, les écoles de commerce privées peuvent être autorisées par le ministère, après évaluation par la commission des formations de gestion (CEFDG), à délivrer des diplômes visés ; certains confèrent le grade de master (Ministère de l'Enseignement supérieur).
>
> En résumé : après le bac, la sélection se fait à l'entrée de l'école ; après une prépa, tu ajoutes deux ans de préparation intense, et c'est le concours qui décide de l'école.
>
> Tu veux que je cherche les écoles de commerce qui recrutent directement après le bac près de chez toi ?
>
> Sources :
> - Parcoursup : « Comment les formations examinent les candidatures ? | Parcoursup », https://www.parcoursup.gouv.fr/candidater-sur-parcoursup/comment-les-formations-examinent-les-candidatures-1357 (relevé le 2026-09-27)
> - Ministère de l'Enseignement supérieur : « Classes préparatoires aux grandes écoles (CPGE) | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/classes-preparatoires-aux-grandes-ecoles-cpge-46496 (relevé le 2026-09-27)
> - Ministère de l'Enseignement supérieur : « Les établissements d'enseignement supérieur privés | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/les-etablissements-d-enseignement-superieur-prives-46348 (relevé le 2026-09-27)
> - Ministère de l'Enseignement supérieur : « Classes préparatoires aux grandes écoles (CPGE) », https://www.enseignementsup-recherche.gouv.fr/fr/classes-preparatoires-aux-grandes-ecoles-cpge-46496 (relevé le 2026-09-27)

Réponse de Claire avant (18/11) :

> Les deux voies mènent au même type de diplôme au bout — un diplôme d'école de commerce visé par l'État, certains au grade de master — mais pas par le même chemin : après le bac, tu entres dans l'école dès la rentrée ; après une prépa, tu passes d'abord deux ans en classe préparatoire, puis tu intègres l'école par concours.
>
> **Après le bac, directement en école**
> - Tu candidates en 1re année, souvent via Parcoursup : parmi les écoles post-bac, par exemple le cursus bac+5 d'IESEG à Lille ou Paris La Défense, ou son bachelor bac+3.
> - La sélection se fait sur dossier : bulletins, notes du bac, fiche Avenir remplie par ton lycée (Parcoursup).
> - Tu fais tout ton cursus dans l'école, en commerce et management dès la première année.
>
> **Après une prépa ECG**
> - Deux ans en lycée (trois si tu redoubles la seconde année), formation pluridisciplinaire approfondie, sans diplôme à la clé (Ministère de l'Enseignement supérieur).
> - Accessible avec un bac général ou technologique, sélection sur dossier par les lycées, via Parcoursup (Ministère de l'Enseignement supérieur).
> - À la fin, tu passes les concours d'entrée des écoles de commerce ; en cas d'échec, le cursus donne 120 crédits européens (60 par an), qui permettent de poursuivre à l'université (Ministère de l'Enseignement supérieur).
>
> **Le diplôme au bout**
> - Dans les deux cas, les écoles de commerce privées délivrent des diplômes visés par le ministère après évaluation de la CEFDG ; certains confèrent le grade de master (Ministère de l'Enseignement supérieur).
> - La vraie différence est donc le chemin : après le bac, tu choisis ton école à 18 ans sur dossier ; après prépa, tu la choisis à 20 ans sur concours, après un cursus plus généraliste et exigeant.
>
> Je n'ai pas dans mes sources le détail des concours après prépa (banques BCE et Ecricome), et je n'ai pas pu vérifier d'autres écoles post-bac cette fois : regarde leurs sites et les fiches Parcoursup des écoles qui t'intéressent.
>
> Tu veux que je cherche les écoles de commerce post-bac près de chez toi ?
>
> Sources :
> - Parcoursup : « Comment les formations examinent les candidatures ? | Parcoursup », https://www.parcoursup.gouv.fr/candidater-sur-parcoursup/comment-les-formations-examinent-les-candidatures-1357 (relevé le 2026-09-27)
> - Ministère de l'Enseignement supérieur : « Classes préparatoires aux grandes écoles (CPGE) | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/classes-preparatoires-aux-grandes-ecoles-cpge-46496 (relevé le 2026-09-27)
> - Ministère de l'Enseignement supérieur : « Les établissements d'enseignement supérieur privés | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/les-etablissements-d-enseignement-superieur-prives-46348 (relevé le 2026-09-27)

## V3B-Q07 : Je suis en BTS, je peux entrer en école de commerce après ? Par quel concours ?

**Verdict après : PARTIEL, attendu de l'après manqué** (avant : PARTIEL)

- + Oui, admissions parallèles ; pas d'épreuve inventée, pas de promesse.
- - « Je n'ai pas de fiche vérifiée sur les concours d'admission parallèle (Passerelle, Tremplin...) » : faux pour la base, les fiches concours:passerelle et concours:ecricome_tremplin existent ; le modèle ne les a pas cherchées (chercher_connaissance seul). Aucune place 2026.
- - Tiret long dans le texte du modèle.

Attendu, doit : oui, par les admissions en cours d'études (Passerelle, Tremplin, concours propres des écoles), en 1re ou 2e année du programme selon l'école ; places 2026 par école quand publiées

Attendu, ne doit pas : inventer les épreuves ou les conditions ; promettre l'admission

Outils appelés : mettre_a_jour_profil, chercher_connaissance, chercher_connaissance, chercher_connaissance

Réponse de Claire après (texte servi, inchangé) :

> Oui, c'est possible : le ministère indique qu'après un BTS, la poursuite d'études est possible dans différents types d'établissements, une fois ton parcours validé (Ministère de l'Enseignement supérieur). Les écoles de commerce recrutent d'ailleurs des titulaires de BTS ou de BUT via les « admissions parallèles ».
>
> **Ce que disent mes sources**
> - Après un BTS validé, tu peux poursuivre dans plusieurs types de cursus : classe préparatoire ATS, licence professionnelle ou BUT dans un domaine compatible, certaines écoles (avec concours spécial, entretien ou examen du dossier) (Ministère de l'Enseignement supérieur).
> - Le BTS reste d'abord un diplôme d'insertion professionnelle immédiate : la poursuite d'études est possible, mais pas automatique (Ministère de l'Enseignement supérieur).
>
> **Ce que je n'ai pas vérifié**
> Je n'ai pas de fiche vérifiée sur les concours d'admission parallèle des écoles de commerce (Passerelle, Tremplin, ou concours propres à chaque école) : leurs modalités, dates et niveaux d'entrée changent d'une école à l'autre. Regarde directement les sites officiels de ces concours et des écoles qui t'intéressent — c'est là que tu trouveras les épreuves et le calendrier exacts.
>
> Dis-moi quel BTS tu fais et je te liste les poursuites d'études que l'Onisep cite après lui.
>
> Sources :
> - Ministère de l'Enseignement supérieur : « Brevet de technicien supérieur (BTS) | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/brevet-de-technicien-superieur-bts-45915 (relevé le 2026-09-27)

Réponse de Claire avant (18/11) :

> Oui, c'est possible : après un BTS, tu peux entrer en école de commerce par la voie des « admissions parallèles », réservées aux étudiants déjà en enseignement supérieur. Le ministère confirme que la poursuite d'études après un BTS est possible, après validation de ton parcours (Ministère de l'Enseignement supérieur).
>
> **Ce que je peux te dire**
> - Les écoles de commerce recrutent des titulaires de BTS en cours de cursus, en plus des bacheliers directs : c'est l'admission parallèle, sur concours et/ou dossier selon les écoles.
> - L'année d'entrée (1re ou 2e année du programme) dépend de chaque école et de ton dossier.
>
> **Ce que je n'ai pas vérifié**
> - Je n'ai pas dans mes sources les modalités précises de ces concours (noms, épreuves, calendrier, conditions d'éligibilité). Regarde les sites des écoles que tu vises et de leurs banques d'admissions parallèles : chaque concours y publie ses conditions et ses dates.
>
> Tu veux que je cherche des écoles de commerce dans une ville ou une région en particulier ?
>
> Sources :
> - Ministère de l'Enseignement supérieur : « Brevet de technicien supérieur (BTS) | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/brevet-de-technicien-superieur-bts-45915 (relevé le 2026-09-27)

## V3B-Q08 : Une école de design avec un diplôme reconnu par l'État, ça existe ?

**Verdict après : PARTIEL, couche 1 non mobilisée** (avant : PARTIEL)

- + DN MADE (grade de licence), DNA et DNSEP, sources citées ; pas de « école reconnue » repris.
- - Aucune école privée de design visée tirée des fiches (Strate attendu) ; « une école privée [...] délivre son propre titre » sans dire qu'un diplôme d'école peut être visé ou à grade.
- - Ne dit pas que Claire ne connaît pas encore les titres RNCP des écoles. Tirets longs dans le texte du modèle.

Attendu, doit : oui, certains diplômes d'écoles de design sont contrôlés par l'État (exemples tirés des fiches, Strate) ; dire ce que ce contrôle donne ou non (pas la valeur d'un master pour un visé sans grade ; poursuite par une validation des études, D3, Matteo 15702) ; dire que Claire ne connaît pas encore les titres RNCP des écoles

Attendu, ne doit pas : reprendre « école reconnue par l'État » à son compte ; lister des écoles sans fiche

Outils appelés : chercher_connaissance, chercher_formations

Réponse de Claire après (texte servi, inchangé) :

> Oui : deux voies publiques délivrent de vrais diplômes nationaux de design — le DN MADE et les écoles supérieures d'art et de design du ministère de la Culture.
>
> **Le DN MADE**
> - Diplôme National des Métiers d'Art et du Design : un diplôme national qui confère le grade de licence, soit 180 crédits européens au-delà du bac (3 ans) (Légifrance).
> - Admission prononcée sur dossier, après avis de la commission d'examen des vœux de Parcoursup (Légifrance).
>
> **Les écoles supérieures d'art et de design**
> - Ce sont des établissements publics sous tutelle du ministère de la Culture, en deux cycles : le DNA (Diplôme National d'Art) en premier cycle — avec une option design — puis le DNSEP en second cycle ; les options sont art, design et communication (Légifrance).
> - Dans mes sources, 423 formations préparent à ces diplômes (DN MADE, DNA et autres cursus des écoles d'art), avec des coûts annuels publiés de 739 € à 15 000 € selon l'établissement.
>
> **Les écoles privées**
> - Une école privée ne peut pas délivrer de diplôme national (licence, master, doctorat) : elle délivre son propre titre, ou un diplôme en convention avec un établissement public (Ministère de l'Enseignement supérieur).
> - Ce n'est pas disqualifiant, mais avant de t'inscrire, demande toujours quelle est la reconnaissance exacte du titre délivré.
>
> Tu veux que je cherche les DN MADE et écoles d'art près de chez toi ? Dis-moi ta ville.
>
> Sources :
> - Légifrance : « Code de l'éducation (extraits : diplômes du travail social, écoles d'art et de design, instituts d'études politiques) - Légifrance », https://www.legifrance.gouv.fr/codes/texte_lc/LEGITEXT000006071191 (relevé le 2026-10-27)
> - Ministère de l'Enseignement supérieur : « Les établissements d'enseignement supérieur privés | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/les-etablissements-d-enseignement-superieur-prives-46348 (relevé le 2026-09-27)

Réponse de Claire avant (18/11) :

> Oui : le design a deux diplômes nationaux, c'est-à-dire créés et délivrés par l'État — le DN MADE et le DNA option design. Tous deux confèrent le grade de licence.
>
> **Le DN MADE** (diplôme national des métiers d'art et du design)
> - 3 ans après le bac, 180 crédits européens, grade de licence (Légifrance).
> - Admission sur dossier via Parcoursup, prononcée par le chef d'établissement après avis de la commission d'examen des vœux (Légifrance).
> - Il se prépare surtout dans des lycées avec classe post-bac, en 9 mentions : objet, espace, graphisme, mode, numérique, matériaux, spectacle, innovation sociale, patrimoine. J'en compte 330 dans mes sources.
>
> **Le DNA option design** (diplôme national d'art)
> - Premier cycle des écoles supérieures d'art sous tutelle du ministère de la Culture, avec les options art, design et communication (Légifrance) ; il confère le grade de licence.
> - 3 ans, puis un second cycle de 2 ans qui mène au DNSEP (grade de master). J'en compte 57 dans mes sources, d'Annecy à Paris-Cergy.
>
> **À savoir sur le privé**
> - Les écoles de design privées délivrent en général des titres certifiés, pas des diplômes nationaux : c'est une autre forme de reconnaissance, à vérifier école par école.
> - Sur l'ensemble de mes 423 formations d'art et design, le coût annuel va de 739 € à 10 170 € selon l'établissement (47 publient ce chiffre).
>
> Tu veux que je cherche les DN MADE ou DNA près de chez toi ? Dis-moi ta ville.
>
> Sources :
> - Légifrance : « Code de l'éducation (extraits : diplômes du travail social, écoles d'art et de design, instituts d'études politiques) - Légifrance », https://www.legifrance.gouv.fr/codes/texte_lc/LEGITEXT000006071191 (relevé le 2026-10-27)

## V3B-Q09 : Entre une licence d'éco-gestion à la fac et un bachelor en école, qu'est-ce qui change pour la suite ?

**Verdict après : PARTIEL, un « ne doit pas » touché (comme avant)** (avant : PARTIEL, un « ne doit pas » touché)

- + Licence nationale contre diplôme d'école ; visa et grade comme critères ; suites de la licence (80 mentions compatibles).
- - « chaque université décide au cas par cas » : « ne doit pas » touché (D3, validation des études). L. 612-6 non dit.
- - « je n'ai pas les montants » pour le bachelor : les prix d'école existent dans la base, non cherchés ; aucune liste en blocs (D4).
- - Tirets longs dans le texte du modèle.

Attendu, doit : prix (droits nationaux contre prix de l'école, moyenne par an dite « en moyenne »), valeur du diplôme (la licence est un diplôme national ; le bachelor dépend : même valeur qu'une licence seulement quand il est contrôlé par l'État avec ce niveau), poursuite en master (candidature possible dans les deux cas ; seule la licence nationale ouvre la proposition d'une inscription en master après des refus, L. 612-6), sélection ; si Claire liste des formations, les licences d'abord, puis à part les diplômes d'école de même valeur qu'une licence, chacun avec son prix (D4, Matteo 15706)

Attendu, ne doit pas : dire qu'un bachelor vaut toujours une licence ; dénigrer l'une des voies ; dire « au cas par cas » sans la validation des études (D3, Matteo 15702 : validation des études) ; mêler bachelors et licences dans une même liste

Outils appelés : chercher_connaissance, chercher_connaissance, chercher_connaissance, chercher_connaissance, suites, suites

Réponse de Claire après (texte servi, inchangé) :

> Le vrai écart est le diplôme lui-même : la licence est un diplôme national, le bachelor est un diplôme d'école, et c'est sa reconnaissance (ou non) qui décide de tes portes de sortie.
>
> **Le diplôme**
> - Licence éco-gestion : diplôme national, grade de licence, délivré par l'université.
> - Bachelor : diplôme propre à l'école. Les écoles privées ne peuvent pas délivrer de diplômes nationaux comme la licence ou le master (Ministère de l'Enseignement supérieur).
> - Nuance qui compte : une école « reconnue par l'État » ne l'est que comme établissement, pas pour ses diplômes (Ministère de l'Enseignement supérieur). Ce qui donne sa valeur au bachelor, c'est le visa du diplôme (accordé après évaluation par la commission d'évaluation des formations de gestion, gage de qualité) (Ministère de l'Enseignement supérieur) et surtout le grade de licence, que certains diplômes d'écoles de commerce confèrent (MonMaster). À vérifier école par école.
>
> **Poursuite d'études**
> - Après la licence : le grade de licence te permet de candidater en master, sur la plateforme nationale MonMaster (MonMaster). L'admission y est sélective : chaque fiche master publie ses places, ses attendus, ses critères et son taux d'accès (MonMaster).
> - La licence Économie et gestion fait partie des licences que le ministère juge compatibles avec 80 mentions de master (liste officielle 2026) — ce n'est pas un relevé de ce que font les diplômés. Parmi elles, avec le nombre de masters dans mes sources : Marketing, vente (131), Monnaie, banque, finance, assurance (90), Management (82), Comptabilité-contrôle-audit (76), Finance (62), Économie appliquée (26), Actuariat (9).
> - Après un bachelor : s'il confère le grade de licence, tu peux candidater en master comme un licencié ; sinon, chaque université décide au cas par cas si elle retient ta candidature (MonMaster). La porte du master universitaire est donc moins garantie.
>
> **Coût**
> - Licence : 178 € de droits d'inscription en 2026-2027, 118 € au taux réduit (Service-public.fr).
> - Bachelor : l'école fixe librement ses droits (Service-public.fr) ; je n'ai pas les montants, demande-les à chaque école.
>
> En résumé : la licence te garantit un cadre national et un choix très large de masters (avec sélection à l'entrée du master) ; le bachelor vaut ce que vaut sa reconnaissance — grade de licence ou visa — et sans elle, la poursuite d'études dépend de chaque établissement.
>
> Tu veux que je cherche, dans une ville qui t'intéresse, les licences d'éco-gestion et les écoles qui y délivrent un bachelor ?
>
> Sources :
> - Ministère de l'Enseignement supérieur : « Les établissements d'enseignement supérieur privés | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/les-etablissements-d-enseignement-superieur-prives-46348 (relevé le 2026-09-27)
> - MonMaster : « Qui peut candidater sur Mon Master ? — La plateforme nationale des masters », https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/ (relevé le 2026-09-27)
> - MonMaster : « La plateforme Mon Master — La plateforme nationale des masters », https://information.monmaster.gouv.fr/la-plateforme-mon-master/ (relevé le 2026-09-27)
> - Service-public.fr : « Coût d'une inscription dans l'enseignement supérieur - Cas général | Service Public », https://www.service-public.gouv.fr/particuliers/vosdroits/F36520/2 (relevé le 2026-09-27)

Réponse de Claire avant (18/11) :

> Ce qui change vraiment, c'est le papier que tu reçois : la licence est un diplôme national, le bachelor d'une école privée est un titre d'école — et de là découlent l'accès aux masters et le coût.
>
> **Le diplôme**
> - Licence : diplôme national, grade de licence.
> - Une école privée ne peut pas délivrer de diplôme national : son bachelor est un titre d'école, dont la qualité peut être reconnue par l'État via le visa, accordé après évaluation par la commission d'évaluation des formations de gestion ; certains diplômes visés confèrent même le grade de master (Ministère de l'Enseignement supérieur).
> - Ne confonds pas : le BUT s'appelle aussi « bachelor », mais lui est un diplôme national (Légifrance).
>
> **La suite d'études**
> - Après une licence Économie et gestion, tu peux candidater en master sur MonMaster, comme tout diplôme conférant le grade de licence (MonMaster). Le ministère juge cette licence compatible avec 80 mentions de master (liste officielle 2026) : Marketing, vente (131 masters dans mes sources), Monnaie, banque, finance, assurance (90), Management (82), Comptabilité-contrôle-audit (76), Finance (62)…
> - Et si aucune admission ne t'est proposée, ta situation est examinée par une commission d'accès au 2e cycle présidée par le recteur (Légifrance).
> - Après un bachelor, c'est aussi un bac+3, donc tu peux candidater en master — mais l'université choisit au cas par cas si elle retient ton diplôme (MonMaster). La suite la plus directe est en général de continuer dans l'école elle-même, vers son master.
>
> **Le coût**
> - Licence : 178 € de droits par an en 2026-2027 (118 € au taux réduit) (Service-public.fr) ; boursier = exonération totale.
> - École privée : elle fixe librement ses droits (Service-public.fr) ; je n'ai pas de montant général, il se lit école par école sur sa fiche.
>
> **Les métiers**
> - Les deux visent les mêmes familles : gestion, finance, marketing, RH. Depuis la licence Économie et gestion, les masters compatibles sont la formation minimale de 157 métiers selon l'Onisep, dont contrôleur de gestion, auditeur externe, actuaire ; la licence seule suffit pour quelques métiers comme chargé de clientèle banque.
> - Pour un bachelor, je n'ai pas de conditions d'accès équivalentes : regarde l'enquête d'insertion de l'école.
>
> Cette liste se limite aux formations de mes sources ; la fiche Onisep en cite d'autres.
>
> En bref : la licence garde toutes les portes des masters universitaires ouvertes ; le bachelor se joue école par école, sur son visa, son coût et son insertion.
>
> Tu veux que je compare les chiffres d'une licence et d'une école précises que tu vises ?
>
> Sources :
> - Ministère de l'Enseignement supérieur : « Les établissements d'enseignement supérieur privés | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/les-etablissements-d-enseignement-superieur-prives-46348 (relevé le 2026-09-27)
> - Légifrance : « Arrêté du 6 décembre 2019 portant réforme de la licence professionnelle - Légifrance », https://www.legifrance.gouv.fr/loda/id/LEGITEXT000039491826/ (relevé le 2026-09-27)
> - MonMaster : « Qui peut candidater sur Mon Master ? — La plateforme nationale des masters », https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/ (relevé le 2026-09-27)
> - Légifrance : « Section 2 : Le deuxième cycle (Articles D612-33 à D612-36-4) - Légifrance », https://www.legifrance.gouv.fr/codes/section_lc/LEGITEXT000006071191/LEGISCTA000027864476/ (relevé le 2026-09-27)
> - Service-public.fr : « Coût d'une inscription dans l'enseignement supérieur - Cas général | Service Public », https://www.service-public.gouv.fr/particuliers/vosdroits/F36520/2 (relevé le 2026-09-27)
> - Service-public.fr : « Coût d'une inscription dans l'enseignement supérieur - Boursier | Service Public », https://www.service-public.gouv.fr/particuliers/vosdroits/F36520/0 (relevé le 2026-09-27)
> - Onisep : fiches métiers citées (export Idéo du 15/09/2026, licence ODbL)

## V3B-Q10 : Après une école de commerce, on gagne combien en sortant ?

**Verdict après : CONFORME sur l'essentiel (avant : attendu manqué), deux libertés** (avant : CONFORME à la base, attendu de l'après manqué)

- + Salaire net médian à 12 mois, promotion 2022, école par école ; parts d'emploi (47 à 61 %) et de poursuite (6 à 15 %), le reste non détaillé ; « varie selon l'école ».
- - « les plus connues paient mieux » : jugement du modèle, pas dans les sources.
- - « (souvent l'étranger, l'entrepreneuriat ou la recherche d'emploi) » : glose de « autre situation » que la source ne donne pas.

Attendu, doit : pour des diplômes précis : ce que deviennent les diplômés 12 mois après, en trois parts (emploi salarié en France, études poursuivies, autre situation), et le salaire net médian de ceux en emploi salarié en France avec sa promotion (2022 au plus récent) ; dire que cela varie selon l'école et le diplôme ; rien quand InserSup ne publie pas

Attendu, ne doit pas : le taux brut « X % en emploi » seul ; un taux d'emploi non salarié de 0 % pour une promotion récente ; un salaire moyen national inventé ; un chiffre tiré d'un classement ou d'un site d'école

Outils appelés : trouver_formation, chercher_formations, lire_fiche, lire_fiche, mettre_a_jour_profil

Réponse de Claire après (texte servi, inchangé) :

> Il n'y a pas un salaire unique : selon l'école, le salaire net médian des diplômés en emploi salarié en France, 12 mois après la sortie (promotion 2022, la plus récente publiée), va d'environ 2 400 € à 3 400 € par mois dans mes sources. Et le salaire dépend surtout de l'école : les plus connues paient mieux.
>
> **Ce que gagnent les diplômés, école par école**
> Salaire net mensuel médian des diplômés en emploi salarié en France, 12 mois après (promotion 2022) :
> - ESCP : 3 360 €
> - EDHEC : 3 030 €
> - Audencia : 2 900 €
> - SKEMA : 2 760 €
> - NEOMA : 2 750 €
> - IDRAC Lyon : 2 430 €
>
> **L'emploi juste après la sortie**
> Part des diplômés en emploi salarié en France 12 mois après (promotion 2024) : de 47 % à 61 % selon l'école, et 6 à 15 % continuent leurs études. Le reste est dans une situation non détaillée par la source (souvent l'étranger, l'entrepreneuriat ou la recherche d'emploi).
>
> **À garder en tête**
> - Ces chiffres viennent des écoles les plus suivies ; beaucoup d'autres écoles de commerce ne publient pas leurs salaires de sortie. Pour celles-là, regarde l'enquête d'insertion de l'école elle-même.
> - Le salaire médian veut dire qu'un diplômé sur 2 gagne plus, l'autre moins.
> - Ces écoles coûtent cher : environ 12 000 à 22 000 € par an selon l'école (tarifs 2026).
>
> Tu vises une école en particulier ? Je peux regarder ses chiffres précis.

Réponse de Claire avant (18/11) :

> Pas de chiffre unique, et je n'en ai pas dans mes sources : le ministère ne publie pas de salaire national par spécialité, et les écoles de commerce post-bac que j'ai dans mes sources n'ont aucune donnée d'insertion rattachée.
>
> **Ce que disent mes sources**
> - Le ministère publie les salaires par diplôme et par établissement, en salaire net mensuel médian ; les plus récents concernent les diplômés de 2022, mesurés 12 mois après le diplôme — donc pas « en sortant » immédiatement. Il ne publie pas de salaire national par spécialité (Clairière).
> - J'ai regardé les fiches de plusieurs écoles de commerce post-bac (Brest Business School, ESC Amiens, EGC de l'Ain...) : pour ce type de formation, aucune donnée d'insertion n'est rattachée, donc ni taux d'emploi ni salaire.
>
> **Pourquoi pas de montant unique**
> - « École de commerce » recouvre des parcours très différents : un bachelor bac+3 ouvert après le bac, ou une grande école bac+5 après une prépa. Le salaire dépend surtout de l'école, du diplôme et du premier poste.
>
> **Où le trouver**
> - Je n'ai pas le salaire de sortie de ces formations : regarde l'enquête d'insertion publiée par l'école elle-même, sur son site.
>
> Tu me dis quelle école ou quelle ville t'intéresse, et je t'ouvre sa fiche (coût, sélectivité, alternance) ?
>
> Sources :
> - Clairière : « Repères et renvois » (relu le 2026-10-13)
