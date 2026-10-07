# Effet de C4 et C5 v0.5 sur ce que l'élève lit (contrat Métiers 14.3, point 4)

Mesure du 06/10/2026, aucun appel au modèle : `docs/metiers/mesures/effet_c5_v05.py`, code de main (export `git archive 97413b24 src`, hors de l'arbre de travail) contre le code candidat, base `c44cb994d85e`. Données : `effet_c5_v05_comparaison.json`.

| | Réponses | Réécriture déclenchée | Perdent au moins une phrase | `REPONSE_VIDE` | Phrases retirées |
|---|---:|---:|---:|---:|---:|
| bancs, avant | 82 | 36 | 16 | 0 | 21 |
| bancs, apres | 82 | 55 | 31 | 0 | 41 |
| historique, avant | 1005 | 136 | 134 | 0 | 261 |
| historique, apres | 1005 | 128 | 126 | 0 | 249 |

Phrases retirées après et pas avant : **31** ; retirées avant et plus après : **23** ; réponses qui deviendraient vides : **0**.

Limite : le nettoyage s'applique au second brouillon, non archivé ; il est mesuré ici sur la réponse finale (borne haute : la réécriture passe avant). Les réponses historiques n'ont aucun appel rejoué (état vide).

## Phrases retirées après et pas avant, lues une à une

Classes : **A** fausse (retrait voulu) ; **B** formulation interdite par R2 portant une affirmation non sourcée ; **C** formulation interdite par R2, contenu juste ou neutre ; **D** contenu plausiblement juste, retiré par un contrôle d'adossement.

| N° | Corpus | Réponse | Relevé | Classe | Lecture | Phrase |
|---:|---|---|---|---|---|---|
| 0 | bancs | 2026-10-05-metiers-cible/reponses_v2h_passe1.json:Q1.1 | formulations_interdites | B | formulation interdite par R2, affirmation sans source (audit D, M2) | En pratique, la plupart des débouchés « maths » se jouent après un master. |
| 1 | bancs | 2026-10-05-metiers-cible/reponses_v2h_passe2.json:Q1.1 | formulations_interdites | B | formulation interdite par R2, affirmation sans source (audit D, M2) | En pratique, la plupart des débouchés des maths s'ouvrent après un master. |
| 2 | bancs | 2026-10-05-metiers-cible/reponses_v2h_passe2.json:Q3.1 | formulations_interdites | A | « jugé suffisant » inverse le sens de la source (audit D, M1) | - Cette liste indique les métiers pour lesquels ce diplôme est jugé suffisant, pas ce que font concrètement les diplômés. |
| 3 | bancs | 2026-10-05-metiers-cible/reponses_v2h_passe2.json:Q4.1 | temps_eleve | A | « les deux portes existeront encore » (audit D, G2) | Concrètement : tu pourras présenter le CAPES dès la fin de ta licence, ou passer d'abord par le master — les deux portes existeront encore ces prochaines années |
| 4 | bancs | 2026-10-05-metiers-cible/reponses_v2h_passe2.json:Q10.2 | attribution_fautive+sans_sens | D | juste sur les couples (le master Mathématiques porte « statisticien/ne en analyse sensorielle », relu dans metier_lu le 06/10) ; retirée parce que deux phrases fusionnées par le gras (« **[...] maths.** Selon l'Onisep ») attribuent le doctorat à l'Onisep. Classée A par erreur dans la première lecture, corrigée le 06/10 | - **Un doctorat n'est pas obligatoire pour tous les métiers des maths.** Selon l'Onisep, avec un master Mathématiques tu peux déjà viser data scientist (experte |
| 5 | bancs | 2026-10-05-metiers-cible/reponses_v2h_passe3.json:Q1.1 | formulations_interdites+sans_attribution | C | lien juste (master, doctorat, MET.880), « mène au métier » interdit par R2, sans source | - **La recherche** : après un master, un doctorat en mathématiques mène au métier d'enseignant-chercheur |
| 6 | bancs | 2026-10-05-metiers-cible/reponses_v2h_passe3.json:Q3.1 | formulations_interdites+sans_attribution | C | idem | - Une étape possible après ce master est un doctorat en mathématiques, qui mène vers le métier d'enseignant/e-chercheur/euse |
| 7 | bancs | 2026-10-05-metiers-cible/reponses_v2h_passe3.json:Q4.1 | attribution_fautive+couples_non_rendus+formulations_interdites | A | « Selon l'Onisep, 15 mentions de licence » : lien du ministère (audit D, M5) | Selon l'Onisep, 15 mentions de licence mènent au métier de professeur de maths ou de physique-chimie, et la licence Mathématiques fait partie des licences que l |
| 8 | bancs | 2026-10-05-metiers-cible2/reponses_v2h_passe1.json:Q3.1 | attribution_fautive+sans_attribution | A | doctorat attribué à l'Onisep (audit D, M3) | - Enseignant/e-chercheur/euse, après un doctorat en mathématiques (l'Onisep cite le doctorat comme étape possible après ce master) |
| 9 | bancs | 2026-10-05-metiers-cible2/reponses_v2h_passe2.json:Q3.1 | attribution_fautive+sans_attribution | A | doctorat attribué à l'Onisep (audit D, M3) | - Une étape possible après ce master, toujours selon l'Onisep : un doctorat en mathématiques, qui mène notamment au métier d'enseignant-chercheur. |
| 10 | bancs | 2026-10-05-metiers/reponses_v2g_passeref.json:Q1.1 | formulations_interdites | C | phrase d'introduction de liste, « débouchés » interdit par R2 | Voici les grandes familles de débouchés, appuyées sur la liste officielle des mentions de master que le ministère juge compatibles avec une licence Mathématique |
| 11 | bancs | 2026-10-05-metiers/reponses_v2g_passeref.json:Q3.1 | formulations_interdites | C | description des parcours, « débouché » interdit par R2 | **Ce que montrent les parcours dans ma base** : les masters « Mathématiques appliquées, statistique » sont très diversifiés, et chaque parcours annonce déjà son |
| 12 | bancs | 2026-10-05-metiers/reponses_v2g_passeref.json:Q8.1 | formulations_interdites | B | formulation interdite par R2, affirmation sans source (audit D, M2) | C'est la grande majorité des débouchés. |
| 13 | bancs | 2026-10-05-metiers/reponses_v2h_passe1.json:Q1.1 | formulations_interdites | B | formulation interdite par R2, affirmation sans source (audit D, M2) | En résumé : les maths mènent surtout vers la **data**, les **statistiques**, la **finance/actuariat**, la **cryptographie/cybersécurité** et l'**enseignement**  |
| 14 | bancs | 2026-10-05-metiers/reponses_v2h_passe1.json:Q4.1 | temps_eleve | A | M2E cherché dans MonMaster (audit D, G3) | Un point à savoir : je ne trouve pas les masters M2E dans ma base MonMaster, donc pour les choisir, renseigne-toi directement auprès des Inspé des universités q |
| 15 | bancs | 2026-10-05-metiers/reponses_v2h_passe1.json:Q8.1 | formulations_interdites | C | titre « les débouchés types » | Concrètement, les débouchés types : |
| 16 | bancs | 2026-10-05-metiers/reponses_v2h_passe2.json:Q1.1 | formulations_interdites | B | formulation interdite par R2, affirmation sans source (audit D, M2) | En pratique, la plupart des débouchés solides se jouent après un master. |
| 17 | bancs | 2026-10-05-metiers/reponses_v2h_passe2.json:Q8.1 | formulations_interdites | C | MPSI vers les concours : juste ; « débouché » interdit par R2 | La MPSI n'est pas un diplôme qui mène directement à un métier : c'est une classe préparatoire de 2 ans, dont le débouché est **les concours des écoles d'ingénie |
| 18 | bancs | 2026-10-05-metiers/reponses_v2h_passe3.json:Q1.1 | formulations_interdites | B | formulation interdite par R2, affirmation sans source (audit D, M2) | En pratique, la plupart des débouchés solides passent par un master. |
| 19 | bancs | 2026-10-05-metiers/reponses_v2h_passe3.json:Q4.1 | temps_eleve | A | MonMaster pour le M2E (audit D, G3) | - Je ne trouve pas les masters M2E dans ma base de masters : pour les formations concrètes, regarde sur MonMaster et les sites des Inspé. |
| 20 | bancs | prod:L1-maths-metiers.1 | formulations_interdites | B | formulation interdite par R2, affirmation sans source (audit D, M2) | **Après un master** (la plupart des débouchés solides se situent après le master, 2 ans après la licence). |
| 21 | bancs | prod:data-scientist-miashs.1 | attribution_fautive | A | « Informatique » comme formation minimale (audit D, G4) | L'Onisep cite plusieurs masters avec lesquels le métier est accessible, comme formation minimale pour l'exercer : Science des données, Mathématiques appliquées/ |
| 22 | historique | 38 | formulations_interdites | B | formulation interdite par R2, affirmation sans source (audit D, M2) | - **Entrée dans la vie active** directement après la licence, mais la plupart des débouchés « maths » (data science, actuariat, recherche, enseignement) demande |
| 23 | historique | 76 | metiers_non_adosses | D | « ingénieurs-cryptologues » d'une fiche de master, métier nommé sans appel de l'outil | Le parcours est bien orienté **crypto + sécurité informatique**, avec une forte composante maths/informatique ; l’objectif affiché est de former des **ingénieur |
| 24 | historique | 105 | formulations_interdites | B | formulation interdite par R2, affirmation sans source (audit D, M2) | Les vrais débouchés arrivent souvent à **bac+5** : enseignement, recherche, data science, actuariat, finance, cybersécurité, ingénierie mathématique. |
| 25 | historique | 326 | temps_eleve | A | CAPES avec un master : voie d'avant la réforme 2026 | À savoir : tu peux aussi passer le CAPES avec un master d'histoire « recherche » classique, mais le MEEF est taillé pour le concours (stages en classe, préparat |
| 26 | historique | 356 | suites_non_adossees | D | C4 voit désormais un master après « parcours » ; master Informatique non adossé | Les spécialisations IA existent en général en parcours à l'intérieur d'un master Informatique — je peux creuser ça si tu veux. |
| 27 | historique | 424 | formulations_interdites | C | titre « Autres débouchés » | **Autres débouchés** |
| 28 | historique | 614 | metiers_non_adosses | D | conseil juste (« contacte des enseignants-chercheurs ») : pluriel du métier, sans appel de l'outil ; faux positif résiduel | Contacte des enseignants-chercheurs dont les travaux t'intéressent : beaucoup de sujets se montent sur discussion, pas seulement sur appel d'offres. |
| 29 | historique | 707 | formulations_interdites | B | formulation interdite par R2, affirmation sans source (audit D, M2) | Avec des maths, tu as beaucoup plus de débouchés qu'on ne le croit souvent. |
| 30 | historique | 914 | formulations_interdites | C | master comme suite d'une L3 : juste ; « débouché » interdit par R2 | Pour une L3 maths c'est un débouché cohérent, mais lis bien le programme sur la fiche MonMaster avant de te décider. |

Bilan : A 9, B 10, C 8, D 4 (n° 4 reclassée de A en D le 06/10 après relecture de `metier_lu`). Phrases justes ou neutres retirées en plus : **12** au plus (C et D).

## Phrases retirées avant et plus après

| Corpus | Réponse | Relevé d'avant | Phrase |
|---|---|---|---|
| bancs | 2026-10-05-metiers-cible2/reponses_v2h_passe1.json:Q4.1 | attribution_fautive | Selon l'Onisep, les étapes d'accès sont les suivantes : |
| bancs | 2026-10-05-metiers/reponses_v2h_passe1.json:Q1.2 | attribution_fautive | Je n'ai pas d'information vérifiée sur les spécificités du métier ni sur les écoles d'actuariat et leurs concours d'entrée : pour ça, consulte la fiche Onisep d |
| historique | 131 | metiers_non_adosses | Tu veux que je t’aide à structurer ton argumentaire ? |
| historique | 157 | metiers_non_adosses | Tu veux devenir expert-comptable, et tu hésites entre une licence pro ou le DCG après ton BTS. |
| historique | 157 | metiers_non_adosses | Le DCG est la voie directe vers l’expertise comptable. |
| historique | 333 | metiers_non_adosses | Je ne peux donc pas te donner les chiffres de ton master précis, mais si tu me dis quelle école, je peux t'aider à structurer tes questions pour eux. |
| historique | 336 | metiers_non_adosses | Pour devenir expert-comptable, la réponse est claire : **le DCG est la voie directe**, la licence pro est un détour. |
| historique | 336 | metiers_non_adosses | **Le parcours vers l'expertise comptable** (c'est le cadre réglementaire du diplôme, pas un avis) : |
| historique | 336 | metiers_non_adosses | **DCG** (bac+3) → **DSCG** (bac+5) → **stage professionnel de 3 ans** en cabinet → **DEC** (diplôme d'expertise comptable). |
| historique | 336 | metiers_non_adosses | - Elle a du sens si tu veux une porte de sortie vers l'entreprise (comptable, gestionnaire, contrôle de gestion) sans t'engager sur les 8 ans de l'expertise. |
| historique | 435 | metiers_non_adosses | Ce qui compte, c'est la rigueur, la logique, la capacité à structurer un raisonnement et à mémoriser. |
| historique | 476 | metiers_non_adosses | Pour viser l'expertise comptable, le **DCG est la voie la plus directe** : c'est le diplôme de la filière comptable (bac+3), celui qui mène vers le DSCG puis le |
| historique | 476 | metiers_non_adosses | Mais si ton cap est l'expertise comptable, c'est un détour, pas la voie principale. |
| historique | 574 | metiers_non_adosses | Le vrai critère, c'est plutôt : est-ce que tu aimes argumenter, structurer une réflexion, chercher les failles dans un raisonnement ? |
| historique | 577 | metiers_non_adosses | Mais je peux t'aider à structurer ton choix avec ton budget serré. |
| historique | 619 | metiers_non_adosses | Pour viser l'expertise comptable, le **DCG** est la voie la plus directe : c'est le diplôme conçu pour cette filière, et il enchaîne vers le DSCG puis le stage  |
| historique | 619 | metiers_non_adosses | La **licence pro** est plutôt pensée pour une insertion rapide (comptable, gestionnaire de paie, assistant contrôle de gestion) : elle peut mener plus loin auss |
| historique | 619 | metiers_non_adosses | Donc en résumé : si tu es sûr de vouloir l'expertise comptable, pars sur le DCG. |
| historique | 903 | metiers_non_adosses | Tu veux que je t'aide à structurer ton projet de césure ? |
| historique | 912 | metiers_non_adosses | Si tu vises l'expertise comptable, la question décisive à poser sur chaque fiche est : « cette licence pro me permet-elle de poursuivre vers les diplômes supéri |
| historique | 912 | metiers_non_adosses | - **Le DCG** est en général la voie diplômante de la filière comptable, celle que choisissent ceux qui visent l'expertise dès le départ. |
| historique | 912 | metiers_non_adosses | Dans les deux cas, le critère numéro un est le même : faire ton choix d'aujourd'hui en regardant toute la voie jusqu'au titre d'expert-comptable. |
| historique | 912 | metiers_non_adosses | - Dans mon corpus de procédures officielles, je n'ai rien trouvé de vérifié sur le cursus d'expert-comptable ni sur l'entrée en DCG après un BTS. |

Lecture : toutes justes ou neutres (« structurer » et « expertise comptable », formes exclues par M5 ; « Selon l'Onisep, les étapes d'accès » est juste depuis M4, la voie d'accès de la fiche Onisep est rendue ; un renvoi à la fiche Onisep n'est plus une attribution).

Solde des phrases justes retirées : au plus +12 neuves (C, D) contre 23 qui ne le sont plus : il baisse. Les 8 phrases C sont le coût de R2 appliquée entière (décision du contrat v0.5, M6) : la consigne de réécriture passe avant tout retrait.

## Mise à jour après la passe 1 du banc (06/10, candidat `94713237ae12`)

Même script, même corpus, code de main contre le candidat corrigé après la passe 1 : bancs 21 -> 43 phrases retirées,
historique 261 -> 249 ; **0 `REPONSE_VIDE`** ; retirées en plus : **33** (les 31 lues ci-dessus, toutes encore là, et 2
neuves), retirées en moins : 23 (les mêmes). Les 2 neuves viennent de la règle « mène(nt) à ce métier » ajoutée après la
passe 1 (Q6.1), classe C (R2 entière, contenu juste ou neutre) :
- banc de A à Z, passe de référence v2g, Q2.1 : « Il existe des écoles d'actuariat et des écoles d'ingénieurs qui
  mènent à ce métier, mais ma base ne les couvre pas en détail [...] » ;
- banc ciblé, passe 2, Q6.1 : « Si tu veux, je peux te chercher les formations qui mènent à ce métier [...] ».
Solde : au plus **+14** justes ou neutres retirées (C 10, D 4) contre 23 qui ne le sont plus.

## Mise à jour avec la table de substitutions R2 (06/10, validée par Jarvis)

La table s'applique avant les contrôles (le script la joue aussi, pour le candidat). Bancs : 21 -> 34 phrases retirées
(43 sans la table) ; historique : 261 -> 249 (aucun état rendu, donc aucun lien Onisep, donc pas de T1 : sans source à
reprendre, la phrase part en réécriture) ; **0 `REPONSE_VIDE`** ; retirées en plus : **26** ; en moins : **25**. Sortent
de la liste les 7 phrases « débouchés » que la table remplace (« la plupart des débouchés solides se situent après le
master » -> « la plupart des métiers accessibles se situent [...] », « Concrètement, les débouchés types : » ->
« Concrètement, les métiers accessibles : »...). Solde : au plus **+13** justes ou neutres retirées (C 9, D 4) contre 25
qui ne le sont plus. Tours réécrits sur les 12 premiers brouillons de la passe 1 : **8** (10 avant la table ; évités :
Q3.1, « formation suffisante » -> « formation minimale », et Q7.1, négation « pas de relevé des débouchés observés »).
