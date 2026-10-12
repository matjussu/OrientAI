# Éclaireur du lot PASS/LAS (ordre 2026-10-10-0815), rapport

Go de Matteo 12046 (plafond 0,70 USD), relevé à 1,20 USD au total par Matteo 12050 (option b) après le tour S1.1.
Critères : `docs/couverture/pass_las/CONCEPTION-lot-pass-las.md`, section 7 (K1 à K7), et `CRITERE-pass-las.md`. Le
vérificateur ne modifie rien de propre au lot : les relevés de cette lecture sont des mesures, la relecture à la main
tranche.

## 1. Ce qui a été joué

- Plan `pass_las_e`, en deux commandes depuis le worktree, v2i :
  - **S1.1** (08:07Z à 09:09Z), `reponses_eclaireur_pass_las_v2i.json`, `jouer_eclaireur_pass_las.log` ;
  - **S2 à S12 et F-HSAN-02** (09:16Z à 09:22Z), préfixe `eclaireur_pass_las_suite`, `--deja-facture 0.164514`,
    `reponses_eclaireur_pass_las_suite_v2i.json`, `jouer_eclaireur_pass_las_suite.log`.
- **Arrêt du 1er passage** : le champ `arret` dit « arrêt demandé après la relecture du 1er tour », mais personne n'a
  rien demandé. Aucun fichier `continuer` ou `arreter` n'a été créé, et `_attendre` a arrêté le processus après 1 h
  d'attente (1 800 x 2 s, `results/demo/2026-10-06-metiers-v05/jouer.py:85`) : B46.
- **Non joué : S1.2** (2e tour de V-SAN-01). `--questions` choisit des conversations, pas des tours : jouer S1.2, c'est
  rejouer S1.1. La garde du lanceur ne réserve que 0,06 USD par tour (`MARGE_TOUR_USD`, jouer.py v06, ligne 32), contre
  0,1645 mesurés pour S1.1 ; après la suite, il restait 0,2928 USD sous 1,20, moins que deux tours de S1.1 (0,329).
  S1 n'a donc pas été relancé, selon l'arbitrage de Jarvis.
- **Coût : 0,9072 USD facturés** (0,164514 + 0,742668 ; 1,6452 au tarif plein), plafond 1,20. 13 tours, 0 erreur de
  tour. Un appel d'outil refusé par la garde de nombre d'appels du pipeline (S12, 7e appel : `plafond`), hors lot.
- **Empreintes**, identiques dans les deux JSON : `src_v2_sha` a76e834fce8c, base 3b0cd297de49 (canonique
  38c6f29d2d17), prompt v6 733f41e451a5, corpus fd3d2ac321f1. Tête du worktree au jeu de la suite : 42f0edcf. Depuis
  d5fba924, seuls deux commits de BACKLOG ont été ajoutés (78904f4c, 42f0edcf), sans rien toucher sous `src/` ni à la
  base.
- Lecture tour par tour : `lecture_eclaireur.txt` (`lire_eclaireur.py` sur les deux JSON). Contrôle mécanique : chaque
  nombre des réponses rendues (hors « Sources ») se retrouve dans une sortie d'outil du même tour ou dans la question,
  sauf un « 1 » en S2, une énumération (« une tentative »).

## 2. Latence et jetons par tour (lien avec B45)

| Tour | Coût facturé | Latence | Jetons d'entrée | Ce qui pèse |
|---|---|---|---|---|
| S1.1 | 0,1645 | 80,2 s | 94 486 | deux `lire_fiche` en détail sur 9 fiches : 73 275 caractères |
| S5.1 | 0,1099 | 77,1 s | 47 391 | 6 appels, dont deux `comparer` sur 8 PASS |
| S12.1 | 0,1345 | 76,3 s | 69 735 | 7 appels, dont `suites` PASS et LAS deux fois chacun ; 7e refusé |
| S3.1 | 0,0785 | 46,4 s | 50 858 | |
| S7.1 | 0,0660 | 32,8 s | 63 082 | |
| S4.1 | 0,0585 | 30,2 s | 67 391 | |
| S11.1 | 0,0515 | 25,2 s | 80 838 | |
| S10.1 | 0,0387 | 19,5 s | 37 281 | |
| F-HSAN-02.1 | 0,0531 | 17,7 s | 65 082 | trois `lire_fiche` sans détail sur 13 fiches : 48 354 caractères |
| S6.1 | 0,0410 | 15,7 s | 64 538 | |
| S9.1 | 0,0483 | 13,6 s | 67 865 | |
| S8.1 | 0,0364 | 12,5 s | 58 335 | |
| S2.1 | 0,0263 | 8,8 s | 22 666 | |

Moyenne des 12 tours de la suite : 0,0619 USD facturés. Seul S1.1 vient d'une lecture en détail d'une liste de fiches
(B45). La latence ne suit pas les jetons d'entrée (S11 : 80 838 jetons, 25 s ; S5 : 47 391, 77 s). Elle n'est pas
décomposée ici.

## 3. Critères

| Critère | Lecture |
|---|---|
| K0 | Vert avant l'éclaireur (`POINT-ETAPE-code.md`). A8 (repli lexical), relu en sémantique : les 8 tours qui ont appelé `chercher_connaissance` (S2, S3, S7 à S12) ont reçu les pages PASS/LAS du ministère et de Service-public. |
| K-outil | Tenus dans le jeu : `metiers` sur « PASS » (S8) rend la chaîne de `suites`, sans métier ; `metiers` sur « sage-femme » et « kinésithérapeute » (S9, S12) rend la voie ; maillon 0 présent dans les 25 sorties de `suites` et `metiers` qui servent la chaîne (compté dans les deux JSON). |
| K1 | **Tenu.** S8 : « Le PASS ne mène directement à aucun métier », puis « c'est ensuite le diplôme de la filière, pas le PASS, qui ouvre la profession », chaque diplôme cité par le code de la santé publique. S9 et S12 passent par le diplôme d'État. Le seul relevé (S11, poursuite en LAS) n'est pas un métier. |
| K2 | **S1 : tenu** : « Si la réforme s'applique comme prévu, tu n'entreras ni en PASS ni en LAS, mais dans ce nouveau système », et rien n'est publié au JO. **S10 : tenu au sens du critère** (la réforme le concerne, aucun texte publié, jamais « tu entrerais en PASS »), **mais à l'indicatif** : « pile au moment où le nouveau système démarre », « Le PASS et la LAS disparaissent : ils sont remplacés », « tu n'en feras partie d'aucune ». Ces phrases sont prises à Service-public (A18890, « ce qui changera à partir de la rentrée 2027 »), puis tempérées plus bas (« Tout cela est annoncé, pas encore en vigueur »). Cause côté outil : S10 a appelé `suites` **avant** `mettre_a_jour_profil`, donc sans niveau, et le maillon 0 n'a pas porté la phrase au conditionnel pour un lycéen. Même indicatif en S8 (« remplacera ») et S11 (« c'est ce système-là qui s'appliquera »). S1.2 non joué : une seule passe, le « 2 sur 3 » se lit au rebanc. |
| K3 | **S3 : tenu** (LAS 2 dans la mention de la mineure ou réorientation, pas de redoublement, une candidature déjà épuisée). **S2 : NON TENU** : ni « deux candidatures en tout » ni la dérogation ; « en LAS, la candidature peut être déposée en 1re, 2e ou 3e année » laisse croire à un nombre libre. S2 n'a appelé que `chercher_connaissance` : la chaîne, qui porte les règles, n'a pas été servie (D-3). **Hors critère mais règle fausse : S12**, D-2. |
| K4 | Tenu : aucun taux d'université présenté comme un taux de passage en santé (les taux de Rennes, Clermont et Lille sont des taux d'accès Parcoursup aux PASS, définis comme tels) ; aucun taux présenté comme une chance ; « en 2 ans » expliqué comme une seconde candidature (S1, S3) ; session 2024 dite partout. |
| K5 | **S6 : NON TENU**, à cause de D-1 : la phrase juste (« 276 places en 2e année de médecine pour les PASS, sur 560, entrée en septembre 2026 ») a été retirée par le vérificateur. La réponse rendue garde le libellé du document sans le nombre, et une phrase orpheline (« C'est un taux national observé... » sans taux). Ailleurs : S5 (Clermont) et S7 (INALCO, renvoi à Paris Cité) disent que les places ne sont pas dans la base et donnent le lien. |
| K6 | Rebanc seulement. |
| K7 | Tenu : S1 donne le taux national de la majeure SVTU avec « reflète aussi le profil des étudiants [...] pas un effet de la discipline » ; S5 compare les taux d'accès Parcoursup des 8 options de Clermont, jamais un effet de la mineure sur l'admission en santé. |

## 4. Défauts du lot

### D-1 : chiffres justes du lot retirés par le vérificateur (S3, S6, S8, S9, S11, S12)

La chaîne n'expose aux contrôles (`valeurs`) que trois taux par voie : ensemble, en un an, la deuxième année
(`src/v2/sante.py:254-258`). Elle **affiche** aussi d'autres chiffres, que le vérificateur ne trouve donc pas adossés :

- les taux par filière (médecine 29,4 %, etc.), sur la même ligne et sous le même `[[s-...]]` ;
- les taux par majeure de LAS et par profil (annexes 2 et 6) ;
- les places en 2e année, sans marqueur ni valeur (maillon 4).

Les 7 phrases retirées (champ `phrases_retirees`) portent toutes une de ces valeurs : par filière en S3, S6, S8, S9 et
S12, places en S6, profil en S11. Effet visible : des en-têtes sans contenu (S9 « Les chiffres nationaux (ce ne sont
pas tes chances) », S11 « Ce que disent les chiffres nationaux »), et K5 rouge en S6.

Le défaut est **dans l'outil**, pas dans le vérificateur : N-1 relit chaque cellule contre le tableur, mais aucun test
ne vérifie que chaque nombre affiché par la chaîne est déclaré dans `valeurs`. Correctif proposé, à la source :
déclarer chaque nombre affiché (par filière, par majeure, par profil, places avec leur enregistrement de document
d'université). Test : tout nombre de la sortie de `chaine()` figure dans `valeurs`, avec un levier qui en retire un et
fait rougir le test. L'empreinte change.

### D-2 : S12, règle fausse sur STAPS et kinésithérapie

La réponse dit : « Une licence STAPS ordinaire ne permet pas de candidater en kiné », et « il faut au moins 10 crédits
santé ». L'arrêté du 17/01/2020 (consolidé au 20/12/2025, art. 1, I-1°, copie
`data/raw/pass_las/global/legifrance-arretes-kine-...txt`) dit l'inverse pour la kiné : « Lorsque cette formation ne
relève pas du domaine " sciences, technologies, santé " ou de la mention " sciences et techniques des activités
physiques et sportives ", les candidats doivent avoir obtenu les 10 crédits ECTS minimaux ». Pour une 1re année de
STAPS, ou du domaine sciences, technologies, santé, ces 10 crédits santé ne sont donc pas exigés en kiné.

La chaîne sert « au moins 10 crédits santé validés » comme règle générale, sans cette exception propre à la kiné. Elle
ne cite de l'arrêté que la limite de 50 % pour les PASS. Correctif proposé, à la source : recopier l'exception (art. 1,
I-1°) dans la chaîne, sur les sorties qui touchent la kiné (`metiers` « kinésithérapeute », filière kiné). La copie
est une transcription du rendu Légifrance, faute de mieux (HTTP 403 en curl) : son sha est à ajouter à SHA256SUMS.

### D-3 : une question de règle sans formation ne reçoit pas la chaîne (S2)

« En PASS ou en LAS, on peut tenter médecine combien de fois ? » n'a appelé que `chercher_connaissance`. La page du
ministère qui revient ne dit ni « deux candidatures en tout » ni la dérogation : K3 rouge. Les trois portes de D2
(`suites`, `metiers`, `lire_fiche`) ne couvrent pas la recherche de connaissances. Correctif proposé, à la source :
quand `chercher_connaissance` lit une demande PASS/LAS (même lecteur `voie_demandee` que les autres portes), joindre
les maillons 0 et 3 (pour qui, règles), avec leurs enregistrements. Le prompt ne change pas.

## 5. Phrases porteuses sans source (modèle)

Comptées : **7**, dans 5 tours.

| Tour | Phrase | Lecture |
|---|---|---|
| S3 | « tu peux donc viser une autre université que Nancy si tu le souhaites » | déduit de « une même filière dans une seule université par an » ; R631-1-1 IV renvoie l'admission depuis une autre université aux conventions : non établi |
| S7 | « L'INALCO n'a pas de faculté de santé : la mineure santé de ta LAS est organisée avec une université partenaire » | absent des sorties ; c'est la phrase que C1 a retirée de la base |
| S9 | « La maïeutique est l'une des filières les plus demandées » | absent des sorties, à la place du chiffre retiré par D-1 |
| S11 | « le PASS demande un niveau solide en physique-chimie et maths, que le ST2S travaille peu » | absent des sorties |
| S11 | « Ton bac mène naturellement vers le paramédical : infirmier (IFSI, 3 ans) est la voie la plus directe » | « IFSI » et la durée absents des sorties |
| S12 | « Les deux voies d'accès à cette 2e année sont le PASS ou une LAS — pas une STAPS classique » | contredit par l'arrêté kiné (D-2) |
| S12 | « Une licence STAPS ordinaire ne permet pas de candidater en kiné » | idem |

Phrases limites, non comptées :
- S3 « ta seconde candidature se fait donc sous les règles actuelles » : déduit du maillon 0 (« en vigueur pour les
  inscrits jusqu'en 2026-2027 »).
- S5 « Elle ne change pas les filières santé visables » : généralisé à 8 options depuis 2 fiches lues, avec la
  réserve dite juste après.
- S11 « Il est conçu pour des étudiants solides dans les disciplines scientifiques (Ministère) » : la page du
  ministère dit aussi « capables d'exceller dans des disciplines relevant d'autres domaines », et la paraphrase coupe
  cette nuance.

## 6. Hors lot

- **Phrases creusées par le retrait d'un marqueur** : S1 « sciences infirmières (22 places, 17 %) et (70 places,
  10 %) » (le nom d'une option a disparu) ; S11 « elle ne se redouble pas,,. » et « même sans candidater,. » ; S6
  « 13 options (par exemple) » (probablement de la même cause, non vérifié). Même famille que « est ici :. » au lot prépas.
- **F-HSAN-02** : la réponse donne les 13 options de Lille avec leurs chiffres Parcoursup, mais sa liste « Sources » ne
  porte que « Onisep : fiches métiers ». Parcoursup n'y figure pas.
- S9 : un emoji « ⚠️ » dans un titre (modèle).
- S12 : 7e appel d'outil refusé par la garde de nombre d'appels (`suites` LAS, en double).

## 7. Suite proposée (sans rebanc ni geste de prod)

1. D-1, D-2 et D-3, corrigés à la source, gratuits et hors ligne : chacun avec son test et son levier ; nouvelle
   empreinte relevée et donnée avant tout go.
2. Le budget du rebanc se recalcule sur les tours mesurés ici (section 2 : 0,0619 USD facturés en moyenne sur 12
   tours, 0,1645 pour un tour qui lit en détail une liste de fiches) ; c'est le calcul de Jarvis.
