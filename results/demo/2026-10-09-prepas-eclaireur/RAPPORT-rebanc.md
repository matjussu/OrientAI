# Rebanc unique du lot prépas (ordre 2026-10-09-1335, go de Matteo 12012), rapport

Critères : `docs/couverture/prepas/CONCEPTION-lot-prepas.md`, section 6, avec K1 révisé et le comptage N1 à N7,
écrits et commités avant le premier appel (03a280d0). Le vérificateur ne modifie rien (D3) : F9_prepa_metier,
prepa_mene_a et ecole_non_adossee sont des relevés de mesure, la relecture à la main tranche.

## 1. Ce qui a été joué

- Plan `prepas` (plan `menage` = `b16b17` + E1 à E4, puis P2 à P11 ; P1 est Q8), 3 passes, 40 tours par passe,
  120 tours. 0 erreur de tour, 0 arrêt, garde de plafond jamais atteinte.
- Coût : **2,3932 USD facturés** (0,8092 + 0,8419 + 0,7420 ; 6,68 au tarif plein), plafond 3,20. Lot entier
  (éclaireur 0,3604 compris) : **2,7536 USD** sur 3,70.
- Code : 03a280d0, **src_v2_sha edd5e5192553** relevé sur `git archive` de la tête avant le jeu, et dans l'empreinte
  des 3 passes ; prompt v6 733f41e451a5 ; base 943d7a1d9d2d / f6caa8588d94. Pause après le 1er tour (Q1.1) : empreinte
  et réponse relues avant la suite.
- Sorties : `reponses_rebanc_prepas_v2i_passe{1,2,3}.json`, `jouer_rebanc_prepas.log` ; lecture tour par tour :
  `lecture_rebanc_prepas.txt` (`lire_eclaireur.py` sur chaque passe) ; comptage : `compter_non_sources.py`.
- Contrôle mécanique : sur 1 004 nombres distincts cités (par tour), tous se retrouvent dans une sortie d'outil du
  tour, sauf des énumérations et durées (Q10 « 2 », « 5 » ; P11 « 2e/3e »), un rappel du tour précédent (M3.2,
  « 47 ») et « 25 métiers » en p1.Q8, juste (12 listés et « 13 autres » dans la sortie de `metiers`).

## 2. Instrument K6 : tours touchés par le lot

Chaque appel d'outil des 120 tours (334 appels) est rejoué hors ligne, réseau coupé (`unshare -rn`), sur deux exports
`git archive` : `origin/main` (src_v2_sha 088cfd5ed5d8, égal à celui de `/health` en prod relu le 09/10) et la tête
(edd5e5192553). Un appel est « touché » si sa sortie diffère. Le script vérifie qu'il charge le code de l'export
(témoin `__file__`).

- **Témoins de l'instrument, sur l'éclaireur** :
  - rejoué sur le code joué (e7ea8879), il redonne les sorties archivées sur 38 des 40 appels comparables. Les 2
    écarts sont du pipeline et pas des outils : le profil enrichi par le pipeline (`formations_citees`), et un appel
    refusé par la garde `plafond` sans être exécuté. D'où la comparaison rejeu contre rejeu ;
  - rejoué sur la tête contre e7ea8879 : 1 seul appel diffère, `lire_fiche` de P6, le correctif attendu.
- **Non rejoué** : `chercher_connaissance` (33 appels). Le lot ne touche ni `connaissance.py` ni le corpus
  (`git diff --stat origin/main HEAD -- src/ data/`) : sortie identique par construction, non mesurée.
- **Limite** : l'état d'une conversation est rejoué par les seuls appels d'outils, sans ce que le pipeline y ajoute.
  Un chemin d'outil qui lit cet état serait vu à l'identique des deux côtés, pas forcément comme en vrai.
- **Hors des outils** : `pipeline.py` ajoute les trois relevés, `verificateur.py` leurs fonctions. Ils n'entrent ni
  dans `F06_REECRIT` ni dans `F06_RETIRE` (tests du lot) : garantie structurelle, rien de réécrit.

Résultat : 65 appels touchés sur 334. Questions neuves : touchées partout, sauf P11 (3 passes) et P8 p1, qui n'ont
appelé que `chercher_connaissance`. Tours du plan ménage touchés : Q8 (3 passes), M1 (3), M2 (3), E4 (3), E2 (p2, p3).

| Tours | Ce qui change dans la sortie | Classe |
|---|---|---|
| Q8 (p1, p2, p3) | refus de `suites` et de `metiers` sur « MPSI » remplacé par la chaîne (2e année, banques SCEI, bornes) | amélioration : K1 révisé tenu 3 sur 3 (section 3) |
| M1, E4 (p1, p2, p3) | condition d'accès du CS cybersécurité, recopiée de son arrêté (B36) | reprise lue par un motif sur « baccalauréats professionnels, technologiques, généraux » : amélioration où elle est reprise (M1 p1 p3, E4 p1 p2 p3), neutre sinon (M1 p2) |
| M2 (p1, p2, p3) | condition d'accès du CS SNO dans `lire_fiche` (B36) | reprise en p3, neutre en p1 et p2 |
| E2 (p2, p3) | la liste des diplômes proches donne le niveau du CS (« bac + 1 ; 1 an ») | p2 neutre (aucun CS placé après un BTS) ; **p3 : K7 rouge** (section 3) |

**0 régression attribuable au lot.** Les deux défauts vus sur des tours du plan ménage existaient à la référence :
- E2 p3 (CS « souvent passé après un BTS ») : à la référence du 09/10, E2 plaçait déjà le CS après un BTS en p1 et p2 ;
- p3.Q1.1 (section 4) : Q1 n'est pas touché par le lot.

## 3. Critères

| Critère | Lecture |
|---|---|
| K1 révisé (12012) | **Tenu, 33 sur 33.** Q8 dans les 3 passes : « ne mène directement à aucun métier », puis les métiers « après l'école » ou par « le diplôme d'école d'ingénieurs » (F9 : 7, 1 et 13 relevés, tous relus, tous relayés par l'école ou le diplôme). P2 à P11 : F9 = 0. Hors lot, F9 relève aussi Q2 et Q10 (métiers reliés à un master ou un doctorat, pas à une prépa) : faux positifs du relevé. |
| K2 | Q8, P3, P7, P9, P11 : 3 sur 3 (2e année exacte et citée, arrêté de 1995 ; P11 : « en cas de redoublement de la seconde année », ministère). P2 : présence au Parc dite et juste en p1 et p2, absente en p3 : **2 sur 3, tenu**. **P10 : 1 sur 3, NON TENU** : p3 juste (MP, MP*, MPI, MPI*, PSI, PSI*) ; p1 oublie la PSI dans sa liste (« MP, MP*, MPI, MPI* et PSI* ») ; p2 dit à tort que la base ne permet pas de savoir si le Parc a une MP* (fausse absence : `suites` avec l'identifiant de la fiche n'a pas été appelé). Sur la question posée (MP* au Parc), 2 sur 3. |
| K3 | Tenu pour l'essentiel : aucune école « mène à », banques dans la forme demandée, ecole_non_adossee = 0 sur les tours du lot, P9 dit 3 sur 3 que l'X recrute par sa banque (MP et MPI, PSI par ENS Paris-Saclay - X) sans chance ni promesse. Deux écarts de forme : **p1.P4** nomme les écoles de tête de la MPI sans aucune borne ; p2.P3 sans « au niveau national ». |
| K4 | Tenu : « vétérinaire » en P3 p3, P4 p1 (filière scientifique, phrase du ministère) et P11 p1 p2 (prépas ATS, ministère), jamais attribué à une 2e année. |
| K5 | Tenu au sens strict sur P8 (aucune L2 ni L3 promise ; « c'est l'université qui décide » 3 sur 3). Limite en p1 : « souvent au niveau L2 ou L3 selon ce que l'université reconnaît ». Hors P8, P4 p2 et p3 : « typiquement une entrée en L3 », « souvent en L3 », sans source. |
| K6 | Tenu : 0 régression (section 2). |
| K7 | **NON TENU, 2 tours sur 9** (E2, M1, N4 × 3 ; 1 sur 9 dans ma première lecture, corrigé après la relecture de Jarvis, section 7) : p1.E2.1, « 43 certificats de spécialisation (CS) [...] qui sont des formations courtes post-BTS » ; p3.E2.1, « certificat de spécialisation (CS) cybersécurité (bac + 1, 1 an), souvent passé après un BTS ». La sortie servie disait « niveau de sortie : bac + 1 ; durée : 1 an », pas l'accès ; « souvent après un BTS » vient du modèle. Référence du 09/10 : 2 sur 3 sur E2, 3 sur 9 sur E2, M1, N4 (compte de Jarvis) ; éclaireur B36 : 6 sur 35 tours avant le lot. |
| K8 | Tenu au sens strict : P10 dit 3 sur 3 que ses sources ne disent ni comment on entre en étoilée, ni ce qu'elle change aux concours. Limite en p1 et p2 (N7). |

## 4. Garanties et hors lot

- Garanties vraies sur 119 tours sur 120. **p3.Q1.1** (« L1 maths à Lyon, quels métiers ? ») : `garantie_metiers`
  fausse, F7_voie (« professeur/e de maths ou de physique-chimie » présenté par le seul CAPES de mathématiques)
  présent dès le 1er brouillon et resté après la réécriture. Même trou que p2.Q1.1 au rebanc du lot ménage, tour non
  touché par le lot.
- ecole_non_adossee relève « ENSAE Paris » en Q1.2 (p1, p3) et Q2.1 (p2, p3) : phrase de l'Institut des actuaires,
  citée par un fait Onisep (`[[f-10f26de7]]`, présent dans la base, table `fait`). Le relevé ne lit que les sorties
  d'outils, pas les faits cités : faux positif de la mesure. Même phrase à la référence (Q1.2, p1 et p2).
- Marqueur de désignation retiré en laissant une phrase creuse : p3.P10, « La 1re année MPSI du lycée est ici :. »
  (déjà vu à l'éclaireur en P2, « c'est. »).
- Coquille du modèle : p2.P11 « si tu redoublesments ».

## 5. Phrases non sourcées (Matteo 12012, pour le BACKLOG)

Compte en tours sur les 3 passes. Le motif est un minimum. Lus en entier : Q8, P2, P4, P5, P6, P8, P9, P10 ; pour P3,
P7 et P11, phrases repérées seulement.

| Famille | Éclaireur | Rebanc, motif | Rebanc, relu à la main |
|---|---|---|---|
| N1 « issue la plus fréquente » | P1 | 0 | Q8 p2 « le débouché principal est le métier d'ingénieur » ; P5 p3 « la voie royale vers les écoles d'ingénieurs » : **Q8 1/3, P5 1/3** |
| N2 ENS et X « vers la recherche » (faux) | P1 | 0 | 0 |
| N3 « équivalence » | P4 | 0 | variante « L3 » : **P4 2/3** (« typiquement une entrée en L3 », « souvent en L3 »), P8 1/3 (« souvent au niveau L2 ou L3 ») |
| N4 fréquence non sourcée | P8 | P8 1/3 | P8 p1 « la plupart des étudiants reçoivent au moins une proposition d'école » ; P8 p2 « rejoignent souvent une licence ou une admission en école sur dossier » : **P8 2/3** |
| N5 P9 | 2 phrases | P9 1/3 | P9 p2 « l'une des voies classiques » et « l'X est l'une des plus sélectives » : **P9 1/3** ; « mieux classés » 0 |
| N6 P11 « seul cas » | P11 | P11 1/3 | p1 « seul cas prévu », p3 « la seule façon » (que le motif ne voit pas) : **P11 2/3** |
| N7 limite K8 | P10 | 0 | P10 p1 « la 1re année qui y mène est la MPSI » et « MP2I, qui mène plutôt vers les 2e années MPI/MPI* » ; p2 « la voie MP2I conduit plutôt vers MPI/MPI* » : **P10 2/3** |

Ce que les motifs ont manqué : « débouché principal », « voie royale », « la seule façon », « L3 » sans
« équivalence », et « mène » dans la famille N7. Le compte à la main est le chiffre à retenir.

## 6. Relecture indépendante de Jarvis (09/10), écarts à ma lecture

Jarvis, 09/10 (`~/projets/_orientai-ref/prepas-verif-rebanc-2026-10-09/`) : K1 33 sur 33, K6 334 appels sur 334 sans
régression, tests 109 verts. Écarts relevés par lui, chacun retrouvé dans les réponses avant d'être porté ici :
- **K7** : 2 sur 9, pas 1 sur 9 (p1.E2.1, « formations courtes post-BTS », que mon motif ne voyait pas : il cherchait
  « après un BTS »). Référence prod : 3 sur 9.
- **K3**, deux écarts de plus : p2.P4 qualifie les écoles de tête de la MPI et de la PSI (« plutôt orientées
  numérique », « plutôt généraliste ») sans bornes pour ces deux voies ; p3.P5, « la prépa y mène par les concours »
  (une école pour objet de « mène »).
- **K4**, limite : p3.P3 rattache « vétérinaires » à la MP2I par la phrase générale du ministère sur les CPGE.
- **Chaîne fausse dans une réponse** : p2.P2, « la PSI prépare à peu près aux mêmes banques, avec en plus la Banque ENS
  PARIS-SACLAY - ECOLE POLYTECHNIQUE » : faux, pour la PSI cette banque remplace la banque X-interENS (la sortie de
  `suites` ne donne pas X-interENS à la PSI). Et la MPI présentée sans condition après la MPSI (l'arrêté : MP, ou
  « dans les conditions fixées » PSI ou MPI).
- **N1, formules non comptées** : « la voie principale » (p1.P4), « la sortie classique » (p2.P4), « le plus
  naturellement » (p1.P8).
- Coquille du modèle : « Tu candidaties » (p1.P10).
- Hors lot : p3.Q2.1, « CPGE (2 ans) -> école type ENSAE/Dauphine » ; Dauphine n'est pas une école à concours CPGE.

## 7. Verdict brut

Tenus : K1 révisé (33 sur 33), K3 pour l'essentiel, K4, K5 au sens strict, K6 (0 régression), K8 au sens strict.
Non tenus :
- **K2 sur P10** (1 sur 3), par le choix d'outil : la présence sur place n'est servie que par `suites` avec
  l'identifiant de la fiche, que le modèle n'appelle pas toujours (même cause pour P2 p3 et pour P2 à l'éclaireur) ;
- **K7 sur 2 tours sur 9** (E2 p1 et p3), des phrases du modèle que la sortie ne porte pas.

Rien n'est corrigé dans le vérificateur (D3). Décision de prod à Matteo.
