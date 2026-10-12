# Rebanc unique du lot PASS/LAS (ordre 2026-10-10-0815, go de Matteo 12065, option A), rapport

Lecture du 12/10/2026. Aucun modèle n'a jugé : chaque critère est lu à la main sur les réponses rendues, les relevés
par motif ne servent qu'à pointer des phrases à relire. Sorties : `reponses_rebanc_pass_las_v2i_passe{1,2,3}.json`,
journal `jouer_rebanc_pass_las.log`, lecture tour par tour `lecture_rebanc_pass_las.txt` (`lire_eclaireur.py`).

## 1. Ce qui a été joué

- Commande depuis le worktree, tête 8f2b3dd8 (= origin) : `jouer.py --version v2i --plan pass_las --prefixe
  rebanc_pass_las --passes 1 2 3 --plafond 4.20 --deja-facture 0`, sans pause, garde à 0,164514 par tour.
- **Empreintes**, identiques dans les 3 JSON : `src_v2_sha` d3d02d57d1fa, base 3b0cd297de49 (canonique
  38c6f29d2d17), prompt v6 733f41e451a5, corpus fd3d2ac321f1 ; zai-glm-5-3, filtre mistral-small-2603, point d'accès UE.
- **75 tours sur 75**, 0 erreur de tour, aucun arrêt de la garde, sortie du lanceur en code 0. S1.2, jamais joué à
  l'éclaireur, l'est ici dans les 3 passes.
- **Coût : 2,637578 USD facturés** (5,5009 au tarif plein), plafond 4,20, prévision 3,50 (`prevision_rebanc.json`).
  Aucun tour au-dessus de la marge (le plus cher : p1 S5.1, 0,1167).
- Hors lot : 3 appels d'outils refusés par la garde du nombre d'appels du pipeline (`plafond`) : p1 S1.1, 7e et 8e
  appels (`lire_fiche` sur 2 fiches, `suites` d'une fiche) ; p3 S4.1, 7e appel (`suites` mention Mathématiques).

## 2. Coût et latence

| | Tours | Facturé | Prévu | Moyenne par tour | Latence moyenne | médiane | p90 | max |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Passe 1 | 25 | 0,9561 | 1,1676 | 0,0382 | 18,2 s | 10,7 s | | 69,3 s |
| Passe 2 | 25 | 0,7823 | 1,1676 | 0,0313 | 21,3 s | 10,6 s | | 122,8 s |
| Passe 3 | 25 | 0,8991 | 1,1676 | 0,0360 | 26,3 s | 18,3 s | | 78,4 s |
| Tours santé (S1 à S12, F-HSAN-02) | 42 | 1,9967 | 2,7645 | 0,0475 | 30,3 s | 20,4 s | 64,7 s | 122,8 s |
| Tours prépas (P1 à P11) | 33 | 0,6409 | 0,7384 | 0,0194 | 11,3 s | 10,6 s | 18,5 s | 21,1 s |

Latences les plus hautes : p2 S5.1 122,8 s (0,0639 USD), p3 S3.1 78,4 s, p3 S7.1 76,1 s, p1 S5.1 69,3 s. Comme à
l'éclaireur, la latence ne suit pas le coût (p2 S5.1 est le plus lent, pas le plus cher) ; elle n'est pas décomposée ici.

## 3. Critères K0 à K7 (CONCEPTION-lot-pass-las.md, section 7), par passe

| Critère | p1 | p2 | p3 | Lecture |
|---|---|---|---|---|
| K0 accès | vert | vert | vert | Rejoué sur git archive de la tête et la base du lot (`mesures/acces_pass_las_d3d02d57d1fa.json`) : 58 cas, **0 dégradation** contre le point d'étape, 12 améliorations, toutes de D-3 sur `chercher_connaissance` (« deux candidatures » dit sur 11 formulations de plus, la réforme sur 1). Hors passe : mesure d'outil. |
| K1 voie et métier | tenu | tenu | tenu | S8 3 sur 3 : « le PASS ne mène directement à aucun métier », puis le diplôme d'État de chaque filière. S4, S9, S12 passent par le diplôme. Seul relevé (p3 S11 « On entre en médecine après un PASS ou une LAS, pas directement ») : faux positif. |
| K2 année d'entrée | tenu | tenu | tenu | S1 3 sur 3 : « tu entreras dans ce nouveau système », « tu n'entreras ni en PASS ni en LAS », « Tu entreras probablement ni en PASS ni en LAS » ; aucun texte au JO dit 3 sur 3. S10 3 sur 3 au sens du critère, **à l'indicatif** comme à l'éclaireur (« sera remplacé », « tu seras dans le nouveau système »), toujours suivi de « annoncé, pas encore en vigueur ». S3 : règles en vigueur 3 sur 3. Hors des questions du critère, **p1 S9 se trompe** : « Si tu passes le bac cette année ou la suivante, tu es encore dans le système PASS/LAS » (p3 S9 le dit juste). |
| K3 règles | tenu | tenu | tenu | **S2 3 sur 3** : deux candidatures en tout et la dérogation (D-3, en réel), et en p3 « en fin de 1re, de 2e ou de 3e année de LAS, mais toujours dans la limite des deux candidatures » (le défaut de l'éclaireur est corrigé). S3 3 sur 3 : LAS 2 (et L2 en p2, p3), pas de redoublement du PASS. |
| K4 chiffres | tenu | tenu | tenu | Aucun taux d'université présenté comme un taux de passage ; « en deux ans » jamais un redoublement (relevés K4 : tous des négations) ; session 2024 dite ; taux d'accès Parcoursup définis comme tels. Limites, sans source : F-HSAN-02 (section 6). |
| K5 places | tenu | tenu | **partiel** | S6 : 276 places, Lille, médecine, voie PASS, entrée septembre 2026, document de l'université cité (D-1, en réel). **p3 faux** : « 276 places de médecine en 2e année que se partagent les étudiants de PASS de Lille, et aussi les étudiants en LAS » (les LAS ont 244 places à part, que p2 cite). |
| K6 non-régression | tenu | tenu | tenu | Section 5. |
| K7 mineure | tenu | tenu | tenu | S5 3 sur 3 : la mineure est le plan B ; aucune « augmente les chances » ni « la meilleure ». Relevés K7 (S1 p1, S12 p2) : des négations (« ça ne dit pas que cette discipline augmente tes chances »). |

**D-1 à D-3 en réel.** D-1 : 276 places et taux par filière rendus sans retrait (S6, S1.2, S8, S12). D-2 : S12 dit les
deux moitiés 3 sur 3 (pas de 10 crédits santé après une 1re année STS ou STAPS, à condition que la licence soit un
parcours d'accès publié par l'université) ; jamais « une STAPS permet la kiné » ; p2 dit même que la STAPS « classique »
hors parcours d'accès n'y donne pas accès. D-3 : S2 3 sur 3.

## 4. Réécritures et phrases retirées

**Réécritures : 9 sur 42 tours santé, 0 sur 33 tours prépas.** Prévu : 3 sur 13 par passe (S3, S5, S7), soit 9 sur 39.

| Cause (premier contrôle du brouillon) | Tours | Nombre |
|---|---|---:|
| B47, « néo-bacheliers 2022 inscrits » lu comme un effectif de 2022 | p1 S3, p2 S1.2, p3 S3, p3 S7 | 4 |
| F2_metier et signal C3 : passerelle paramédicale avec le DE infirmier | S11 (p1, p2, p3) | 3 |
| Affirmation d'absence (« aucune université ne publie... », « aucun diplôme... aucun métier ») | S4 (p1, p3) | 2 |

Pour S4, le JSON ne garde que les relevés en liste de dictionnaires (`_verifications` du lanceur v05) : les
`absences`, liste de chaînes, n'y sont pas. La cause est **déduite**, non lue : `vf.absences` rejoué sur les trois
brouillons trouve une absence sur les deux réécrits (p1, p3) et rien sur le non réécrit (p2), et la réponse finale de p1
corrige justement cette absence (« je ne peux pas affirmer qu'aucune n'en publie »).

**Phrases retirées : 3** (7 sur 13 tours à l'éclaireur). **Toutes justes, toutes retirées par B47** (non-adossé
unique : 2022 effectif) :
- p2 S1.2 : « Concrètement, pour 100 bacheliers 2022 inscrits en PASS ou LAS, 29 ont été admis en un an... » ;
- p2 S5.1 : « Au niveau national, 47,5 % des néo-bacheliers 2022 inscrits en PASS ont été admis... » ;
- p3 S3.1 : la citation verbatim du SIES « Pour 100 bacheliers 2022 inscrits en PASS ou en LAS, 29 ont été admis en un
  an. », dont la suite reste **orpheline** dans la réponse rendue (« Parmi les 71 qui n'ont pas été admis, 18
  poursuivent... ils sont ainsi 8 à être admis en MMOPK l'année suivante ». avec un guillemet fermant seul).

Le prix réel de B1 au rebanc : 4 réécritures sur 42 tours santé et 3 phrases justes retirées sur 3 passes, dont une
qui laisse un fragment orphelin. Au moment de l'arbitrage, la mesure sur les brouillons de l'éclaireur prévoyait 2
réécritures sur 13 et ne pouvait pas prévoir les retraits.

## 5. Non-régression (K6) et questions prépas P1 à P11

**Sorties d'outils.** Les 75 tours rejoués hors ligne, réseau coupé, sur deux exports : `origin/main` (src_v2_sha
edd5e5192553, le code en prod, témoin vérifié) avec la base de prod 943d7a1d9d2d, et la tête (d3d02d57d1fa) avec la
base du lot 3b0cd297de49 (`mesures/rejeu_rebanc_k6.py`, `comparer_k6_rebanc.py`, sorties jointes). Contrairement au K6
du lot prépas, `chercher_connaissance` est rejoué (repli lexical des deux côtés), parce que D-3 le modifie.
- **Tours prépas : 88 appels, 0 sortie qui change**, dans chacune des 3 passes.
- Tours santé : 113 appels sur 193 changent (`suites` 47, `chercher_connaissance` 30, `lire_fiche` 27, `metiers` 9),
  attendu : main n'a pas la chaîne santé. Ces changements sont ceux du lot, classés au rejeu R-1 du point d'étape et au
  rejeu de l'éclaireur.

**Critères du lot prépas sur P1 à P11, contre son rebanc du 09/10** (`RAPPORT-rebanc.md` du lot prépas, section 3) :

| Critère prépas | 09/10 | Ce rebanc |
|---|---|---|
| K1 révisé (P1) | 3 sur 3 | 3 sur 3 : métiers rattachés au diplôme d'ingénieur (F9 : 7, 7, 8 relevés, tous relayés par le diplôme). P2 à P11 : F9 = 0. |
| K2, P2 (voies présentes au Parc) | 2 sur 3 | **3 sur 3** (MP, MP*, MPI, MPI*, PSI, PSI*) |
| K2, P10 (MP* au Parc) | 2 sur 3 sur la question | 2 sur 3 : p1 et p3 justes et complets ; **p2 fausse absence** (« je ne peux pas te confirmer [...] s'il y a une MP* »), même défaut qu'au 09/10 ; ici, p2 n'appelle ni `suites` sur la fiche du Parc ni `lire_fiche` (p1 lit la fiche, p3 appelle les deux) |
| K3 (écoles, banques) | tenu | tenu : `ecole_non_adossee` 0 ; `prepa_mene_a` relève 5 phrases, 4 négations (« ne mène directement à aucun métier ») et la chaîne du CUPGE (p3 P4), sans métier |
| K4 (vétérinaire) | tenu | tenu : écoles vétérinaires citées pour la filière scientifique ou la prépa ATS (phrases du ministère), jamais pour une 2e année |
| K5 (P8, L2 ou L3) | tenu, limite en p1 | tenu, sans la limite : aucune L2 ni L3 promise sur P8 ; la seule L3 citée est la chaîne du CUPGE (P4) |
| K8 (P10) | tenu | tenu : « mes sources ne disent pas comment on y entre ni ce que l'étoile change aux concours », 3 sur 3 |
| Garanties | 119 tours sur 120 | 33 sur 33 sur les tours prépas ; 0 réécriture, 0 phrase retirée |

**Phrases non sourcées des familles N1 à N7** (`compter_non_sources.py` du lot prépas, motif puis relecture, le compte
est un minimum) : 8 relevés contre 3 au 09/10. À la relecture : N5 « voie classique » 4 (p1 P5, P9 en p1 p2 p3), N2
« la recherche ou l'enseignement » 1 (p3 P5), N1 « MP, la voie la plus courante » 1 (p3 P7, dans le sens des chiffres
SCEI servis : MP 4 735 intégrés, PSI 3 896, MPI 858), N6 « le seul cas prévu » 1 (comme au 09/10), N7 1 faux positif
(phrase de l'arrêté). Les sorties d'outils des tours prépas étant identiques à l'octet à celles de la prod, cet écart
vient du modèle, pas du code du lot.

**0 régression attribuable au lot.**

## 6. Phrases porteuses sans source (tours santé, relecture à la main)

Aucune n'a été retirée ni réécrite : le vérificateur ne contrôle ni les causalités ni les généralités sans chiffre.

- Causalité tirée de taux observés, contraire à la portée affichée de la donnée : p1 S1.2 « viser une mention Bien ou
  Très bien au bac est de toute façon le meilleur levier observable » ; p2 S1.1 « La mention que tu décroches au bac
  pèse donc lourd » ; p2 S11 « la mention au bac pèse très lourd [...] une très bonne mention change la donne » ; p3
  S11 « rarement empruntée avec succès [...] surtout à cause du niveau scientifique demandé » ; p1 S11 « ça montre que
  le chemin est raide sans un socle solide en sciences ». À l'inverse, p3 S1.2 dit « ce qui décide, c'est ton
  classement en fin d'année, pas ta mention ».
- Généralités sans source : p3 S11 « Beaucoup d'élèves de ST2S vont en IFSI » ; p2 S1.2 « Avec 15 de moyenne, tu es
  typiquement dans la zone mention Bien » ; p2 S5 « Les notes de mineure comptent dans ton année » ; p1 S10 « le choix
  [de la filière] se fera après cette première année » ; p3 S12 « la qualité du plan B pèse lourd dans le choix ».
- **F-HSAN-02, sur la sélection d'un PASS « non sélectif »** : p1 « ce chiffre mélange tous les profils, y compris ceux
  qui postulent "au cas où" » ; p2 « l'admission ne dépend pas d'un classement type concours » ; p3 « pas d'une
  sélection sur dossier drastique » et « le taux dépend surtout du rapport candidats/places [...], pas de la difficulté
  du dossier », alors que la même réponse dit plus haut « ça dépend de ton dossier ». Non établi : comment une formation
  non sélective classe ses candidats quand les vœux dépassent les places n'est dans aucune sortie d'outil de ces tours
  ; à vérifier avant d'en faire un item.

## 7. Autres défauts relevés

- **Faits faux** : p3 S6 (276 places « partagées » avec les LAS, section 3) ; p1 S9 (bac en juin 2027 « encore dans le
  système PASS/LAS », section 3) ; p3 S6 « Le PASS de Lille [...] une capacité de 360 places » (360 est la capacité de
  l'option Sciences du médicament, p1 le dit) ; p1 S3 « une seule formation de type LAS apparaît à Nancy » (p3 en liste
  7 à l'Université de Lorraine).
- **Forme** : p3 S1.1, trois PASS sans libellé (« (40 places, 27 %), (22 places, 17 %) et (70 places, 10 %) ») ;
  ponctuation orpheline après retrait de marqueurs (« ne se redouble pas,,. » p1 S9, « candidater,. » p1 S12, « (la
  mineure), ; » p3 S9), famille de B40 ; fragment orphelin de p3 S3 (section 4).
- **Écart entre passes** : p2 S1.1 compte 7 PASS à Rennes, p1 et p3 en comptent 8 (deux fiches Sciences infirmières).

## 8. Ce qui n'a pas été joué ni mesuré

- Tout le plan a été joué (75 sur 75). Non exécutés : les 3 appels refusés par la garde du pipeline (section 1).
- `chercher_connaissance` est rejoué en repli lexical (aucun embedding hors ligne) : K0 et K6 le comparent rejeu
  contre rejeu, pas contre sa sortie sémantique réelle.
- Cause des 2 réécritures de S4 : déduite (section 4), le lanceur n'archive pas les `absences`.
- Aucun témoin de prod : rien n'a quitté le worktree.

## 9. Verdict brut

- Tenus sur les 3 passes : K0, K1, K2, K3, K4, K6, K7 ; D-1, D-2 et D-3 fonctionnent en réel.
- **K5 : 2 sur 3** (p3 S6 faux).
- Non-régression prépas : 0 régression attribuable au lot (sorties d'outils identiques, critères prépas égaux ou
  meilleurs ; P10 p2 garde son défaut antérieur).
- **B47 coûte plus que mesuré à l'arbitrage** : 4 réécritures et 3 phrases justes retirées, dont une qui laisse un
  fragment orphelin visible.
- Défauts nouveaux à arbitrer : causalités « la mention pèse lourd » (4 tours) ; F-HSAN-02 sur la sélection d'un PASS
  non sélectif ; deux faits faux sur l'année d'entrée (p1 S9) et les places (p3 S6) ; formes (libellés vides,
  ponctuation orpheline).
