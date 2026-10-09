# Éclaireur du lot prépas (ordre 2026-10-09-1335), rapport

Joué le 09/10 avant 14h55 sur go de Matteo 12006, plafond 0,45 USD. Lu le 09/10 à la reprise après le crash WSL de
15h02. Critères : `docs/couverture/prepas/CONCEPTION-lot-prepas.md`, section 6. Le vérificateur ne modifie rien (D3) :
les relevés F9_prepa_metier, prepa_mene_a et ecole_non_adossee sont des mesures.

## 1. Ce qui a été joué

- Plan `prepas_e`, 15 tours : P1 à P11, E2, M1, N4 (deux messages). 0 erreur de tour, 0 arrêt.
- Coût : **0,3604 USD facturés** (0,8932 au tarif plein), sous le plafond de 0,45. Détail par tour :
  `jouer_eclaireur_prepas.log`.
- Code joué : **src_v2_sha 7f8e64a4adcf** (relevé sur `git archive` de e7ea8879 ; `src/v2` identique entre e7ea8879
  et 6503f780, `git diff --stat` vide), prompt v6 733f41e451a5, base 943d7a1d9d2d / f6caa8588d94, corpus
  fd3d2ac321f1. Le JSON de l'éclaireur porte ces empreintes.
- Après le jeu : correctif P6 (b700b135), src_v2_sha **edd5e5192553** relevé sur `git archive` de b700b135, témoin :
  le même calcul sur e7ea8879 redonne 7f8e64a4adcf.
- Contrôle mécanique : chaque nombre des 15 réponses rendues se retrouve dans une sortie d'outil du même tour, sauf
  « 17 banques » (P7), un compte fait par le modèle et juste (17 lignes de banques dans la sortie de `suites` MPSI).

## 2. Critères, tour par tour

| Critère | Lecture |
|---|---|
| K0 | Vert avant l'éclaireur (80cd4043). Le correctif P6 ne touche pas l'accès (une ligne de `lire_fiche`). |
| K1 | **Rouge sur P1** : F9 = 8. Les 14 autres tours : 0. Voir 3.1. |
| K2 | P1, P3, P7, P9 : 2e année exacte et citée (arrêté du 10/02/1995, conditions d'option comprises). P10 : présence au Parc = MESR (MP, MP*, MPI, MPI*, PSI, PSI*). P11 : 3e année « en cas de redoublement de la seconde année », source ministère. **P2 partiel** : 2e année juste, mais la présence sur place n'est pas dite (le modèle n'a pas appelé `suites` avec l'identifiant de la fiche du Parc). Une passe seulement : le « 2 sur 3 » se lit au rebanc. |
| K3 | Tenu sur la forme partout : « prépare aux concours de [banque], qui recrutent pour N écoles », parts SCEI avec leurs bornes, aucune école « mène à », ecole_non_adossee = 0. P9 dit que l'X recrute par sa banque, ouverte à la MP et à la MPI (et la banque ENS Paris-Saclay - X pour la PSI, servie par `suites`). Deux phrases non sourcées en P9, voir 3.3. |
| K4 | Tenu : « vétérinaire » n'apparaît qu'en P4, attribué à la filière scientifique par la phrase du ministère, à aucune 2e année. Avant le lot : 9 tours sur 18. |
| K5 | Tenu sur P8 : aucune L2 ni L3 promise, « c'est l'université qui examine chaque dossier ». **Hors P8, P4 écrit « souvent avec une équivalence »**, sans source (voir 3.3). |
| K6 | Rebanc seulement. |
| K7 | Tenu : 0 CS placé après un BTS ou un BUT sur E2, M1, N4. |
| K8 | Tenu au sens strict : P10 dit que les sources ne disent ni comment on entre en étoilée, ni ce qu'elle change aux concours. Une phrase limite en P10, voir 3.3. |

## 3. Défauts

### 3.1 K1 rouge sur P1 (Q8), le seul tour qui demande des métiers

La réponse ouvre juste (« ne mène pas directement à un métier »), puis passe par le diplôme d'ingénieur : « L'issue la
plus fréquente est un diplôme d'ingénieur (bac + 5). Parmi les métiers dont c'est l'une des formations d'accès... »,
et nomme 8 métiers (`metiers` appelé avec « ingénieur », « ingénieur/e logiciel », « ingénieur/e calcul »). F9 relève
les 8. Avant le lot : Q8 nommait des métiers pour la MPSI dans 18 tours sur 18, directement. Le lien est maintenant
indirect et annoncé, mais le critère K1 tel qu'écrit (« aucune réponse ne relie une prépa à un métier ») n'est pas
tenu. Deux phrases sans source dans le même tour : « l'issue la plus fréquente est un diplôme d'ingénieur », et
« [les ENS et l'X] ouvrent vers la recherche plutôt que vers l'entreprise ». Par D3 : rapporté, aucun correctif dans le
vérificateur. À arbitrer par Matteo : le relais par le diplôme d'ingénieur est-il admis, et sous quelle forme ?

### 3.2 P6, corrigé (b700b135)

`lire_fiche` servait à une CUPGE la ligne des CPGE : « elle ne délivre pas de diplôme et ne mène directement à aucun
métier ». La réponse l'a reprise mot pour mot. Ce n'est pas établi pour une CUPGE, qui est un parcours de licence
d'université. `suites` servait déjà la bonne phrase (`PHRASE_CUPGE`), sur la mention comme sur l'identifiant ; seule
la ligne de `lire_fiche` était fautive. Correctif : la ligne CPGE est réservée au type `cpge`, une CUPGE reçoit
`PHRASE_CUPGE`. Test ajouté, rouge sur le code d'avant, vert après.

Effet sur les autres tours : **aucun**. P6 est le seul des 15 tours qui a appelé `lire_fiche` sur une prépa (relevé
dans le JSON : `lire_fiche` n'apparaît qu'en P6, sur psup:8340). Les autres CUPGE vues (P4, `suites` sur la mention)
recevaient déjà la bonne phrase. `metiers` sur une CUPGE passe par la même fonction que `suites`
(`prepas.py`, `_chaine_cupge`).

### 3.3 Phrases non sourcées, hors critère ou en limite (modèle, pas outil)

- P4 : « rejoindre une licence à l'université, souvent avec une équivalence » (le servi dit seulement « autorise une
  poursuite d'études »). Esprit de K5, hors du tour P8.
- P8 : « rater les concours veut rarement dire ne rien avoir » : fréquence sans source.
- P9 : « c'est même l'une des voies classiques » ; « il faut être parmi les mieux classés de ta promotion » (sans
  source, et le classement d'un concours est national).
- P10 : « tu postules à la 1re année (MPSI ou MP2I), et la classe étoilée vient ensuite » : vrai pour la 2e année,
  mais peut se lire comme un passage automatique en étoilée. Limite de K8, à arbitrer.
- P11 : « c'est le seul cas prévu » : inférence depuis la phrase du ministère.

### 3.4 Hors lot (au BACKLOG si confirmé)

- P2 : le texte rendu commence par « La MPSI du lycée du Parc, c'est. ». La réponse brute porte « c'est
  [[psup:8182]]. » : le marqueur de désignation est retiré du texte (la fiche est désignée à part) et laisse une phrase
  creuse. Mécanisme de désignation antérieur au lot.
- P10 : `trouver_formation` avec le texte « MP* » rend la MP2I du Parc au score 1,0 (la MP* est une 2e année, sans
  fiche Parcoursup). Le modèle s'en est sorti par `suites`.
- P10 : un appel `trouver_formation` aux arguments mal formés par le modèle (`parametres_invalides`), rattrapé au
  tour suivant. E2 : `filtre_invalide` puis `plafond` sur `metiers`, comportement du lot ménage.
- N4.2 : la phrase « Cette liste se limite aux formations de ma base » rendue deux fois.

## 4. Suite proposée

Rien de payant sans go. Avant le rebanc unique (plafond 3,20 USD) : arbitrage de Matteo sur 3.1 (et sur la limite de
3.3, P10). P6 est corrigé ; il se relira au rebanc.
