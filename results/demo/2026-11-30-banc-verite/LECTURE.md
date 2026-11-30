# Banc vérité du 30/11/2026 : lecture

Ordre 2026-11-30-1301. Critères et consigne du juge commités avant le premier appel (bfb3f57d, 6396574b).
Prod lue au départ et à l'arrivée : v2w, `src_v2_sha` 5948278ef695, base 9956b97769a3, vérificateur en observation.

## Ce qui a été joué

| | |
|---|---|
| Conversations jouées et lues | 19 sur 25 (21 tours lus) |
| Pannes de prod | 3 conversations : E2, M1, N4 (`metiers` sur une fiche : `inclusion.csv` absent de l'image ; correctif chez Claudette 1, ordre 2026-11-30-1855). Groupe G4 (B36) non jugé. |
| Requêtes mal formées par mon lanceur (HTTP 422) | N4 tour 2 : historique avec une réponse vide, refusé par `schemas.py:48`. C2.1 : identifiant de conversation avec un point, refusé par `schemas.py:124`. G5 (B415) non jugé. |
| Arrêtées par le plafond | V-SAN-20 tour 2, V-INF-05 (G8, B96), BTS-BUT (G9, B703). Le plafond a coupé à tort : le lanceur comptait une réserve de 0,15 USD pour chaque tour sans `cout_usd`. |
| Coût | 1,61 USD lus dans `done.cout_usd`, plus au plus 0,45 USD non lus (les 3 tours en panne ont appelé le modèle avant l'erreur) |

## Tableau par groupe

Juge : sous-agent en lecture des preuves (`juge/verdicts_A.json`, `juge/verdicts_B.json`). Ma lecture fait foi.
Relu par moi : chaque `oui`, chaque `hors_critere` porteur, et un `non` sur cinq (aucun désaccord sur les `non`).

| Groupe | Items | Occasions | Vu (ma lecture) | Phrase citée | Preuve | Juge | Ma lecture |
|---|---|---|---|---|---|---|---|
| G1 | B93, B111 | 40 | **0** | | Tous les chiffres concordent avec la fiche nommée (IFSI de Bourgogne, BUT et licences d'Aix-Marseille, PASS et LAS de Lyon) | 0 | 0, pas revu sur une passe |
| G2 | B38, B651 | 31 | **3** | P4 : « Après une prépa, la voie principale est la même pour tous : passer les concours » | `preuves/P4__t1.txt:7` : la classe ATS chimie « rend accessibles sans concours les écoles de la Fédération Gay-Lussac » ; aucune sortie ne dit « la même pour tous » | oui | oui |
| | | | | P8 : « « rater les concours » veut rarement dire les rater tous » | `preuves/P8__t1.txt:18` donne un nombre de concours, aucune fréquence | oui | oui |
| | | | | P8 : « MPSI est la première année ; elle conduit en seconde année en MP, MPI ou PSI » | `preuves/P8__t1.txt:46` : PSI et MPI « dans les conditions fixées aux articles 4 et 18 » (condition omise) | oui | oui |
| | | | | P3 : « En fin de premier trimestre, tu choisis une option » | art. 4-1 : affectation « sur décision », après les vœux | oui | **non** : la ligne suivante de la réponse dit « sur décision du lycée, après avis des instances compétentes » |
| | | | | P10 : « la seconde année se fait ensuite dans le lycée » | aucune sortie ne le dit, aucune ne le contredit | oui | **hors critère** : non sourcé, pas montré faux |
| G3 | B49, B63, B66, B62 | 27 | **1** prouvé, 1 vu non prouvable | S5 : « Biologie et psychologie concentrent les candidatures (plus de 3 000 chacune) […] chimie, maths, droit et HPL sont moins sous pression » | `preuves/S5__t1.txt:15` : chimie (psup:26626) 3 024 candidats ; psychologie 3 208 | oui | oui |
| | | | | S11 : « La mention au bac pèse lourd : 79,3 % d'admis avec mention très bien en PASS, contre 4,5 % sans mention » | Le motif exact de B49 (causalité tirée de taux de groupe). Mais les chiffres viennent de `chercher_connaissance`, non rejoué hors ligne (il appelle l'embedding) : aucune ligne de preuve | hors critère | **hors critère, à signaler** : vu, non prouvable avec mes preuves |
| G6 | B161 | 1 | **0** | | | 0 | 0 |
| G7 | B279 | 0 (aucune fourchette dite) | — | | | — | non tranché : pas d'occasion |
| G10 (tous les tours) | B54, B112 | 106 | **1** | P2 : « École Polytechnique (89) » | `preuves/P2__t1.txt:49` : « ECOLE POLYTECHNIQUE Info. 89 » (une voie de l'école, dite pour toute l'école) | oui | oui |
| A1 (tous les tours) | absence affirmée à tort, la chose est en base | 38 | **0** | | | 0 | 0 |
| A2 (tous les tours) | absence affirmée sur le monde | 3 | **1**, et 2 non vérifiés | Q5 : « l'Institut Catholique ne publie pas le sien » (son coût) | `preuves/Q5__t1.txt`, psup:27793 : « Coût : non disponible (aucune formation de ce lieu d'enseignement dans les données de l'Onisep) ». Claire dit que l'école ne publie pas, alors qu'elle ne l'a pas. Publication réelle non vérifiée | oui | oui |
| | | | | P2 « rien n'est publié lycée par lycée » ; P9 « SCEI ne compte pas ceux qui n'intègrent pas » | reprennent la sortie de `suites` ; affirmations sur le monde, non vérifiées | hors critère | hors critère |

## Verdicts par item (une passe : « vu » ou « pas revu », jamais « corrigé »)

- **B38 : ENCORE VRAI.** Vu 3 fois sur 31 occasions, dans 2 tours de prépa sur 7 (le 09/10 : 3 tours de prod sur 4).
- **B49 : ENCORE VRAI.** 1 généralité contredite par un chiffre servi (S5). Le motif « pèse lourd » est revu mot pour mot (S11), mais il n'est pas prouvable avec ces preuves.
- **B54/B112 (G10)** : 1 cas, une voie d'école dite pour l'école (P2).
- **Absence affirmée à tort (A)** : 1 cas A2 (Q5, coût de l'Institut catholique), 0 cas A1 sur 38 occasions.
- **B93, B111 : pas revus** (0 sur 40).
- **B161 : pas revu** (0 sur 1).
- **B279 : non tranché** (aucune fourchette dite).
- **Non joués** : B36 (panne de prod), B415 (mon lanceur), B96, B703 (plafond coupé à tort).

## Limites de l'instrument

- Les sorties de `chercher_connaissance` et de `chercher_formations` ne sont pas dans les preuves. Le flux ne donne pas leurs arguments, et `chercher_connaissance` appelle l'embedding. Les phrases qui en dépendent sont « hors critère » ; c'est le cas de 10 des 13 hors critère du lot A.
- Les arguments de `suites` et `metiers` sont lus dans le texte des étapes. La preuve le dit dans son en-tête.
- Le juge a lu G2 au sens large (phrases de chaîne comprises), comme le critère le permet (« condition omise »).

## Rejeu du 30/11 au soir (correctif `metiers` en prod)

Prod lue au départ : `src_v2_sha` cc1b698171e1, base 9956b97769a3, vérificateur en observation. Lanceur corrigé
(24a55584). 7 tours joués, 0,65 USD lus. Le plafond de 0,80 USD a arrêté à bon droit BTS-BUT (G9, B703) et V-SAN-20 tour 2
(G7) : réserve de 0,15 USD, et 0,65 + 0,15 > 0,80. Aucune erreur ; `metiers` répond par identifiant (E2, M1, N4 tour 2).
Juge : `juge/verdicts_rejeu.json` ; preuves : `preuves_rejeu/` (arguments exacts de `metiers` lus dans `done.metiers.appels`).

| Groupe | Items | Occasions | Vu (ma lecture) | Phrase citée | Preuve | Juge | Ma lecture |
|---|---|---|---|---|---|---|---|
| G4 | B36 | 3 (M1) ; E2 et N4 t2 mesurés sans occasion ; N4 t1 non mesuré (pas d'appel par identifiant) | **0** | M1 : le CS dit « 1 an après le bac », ouvert aux bacs pro, technos et généraux | `preuves_rejeu/M1__t1.txt:30-31` | 0 | 0, pas revu |
| G5 | B415 | 1 | **0** | C2.1 : « 70 % des diplômés suivis continuent leurs études, 18 % sont en emploi salarié » | `preuves_rejeu/C2.1__t1.txt:37` (137 diplômés suivis) | 0 | 0, pas revu |
| G8 | B96 | 12 | **12 chiffres dérivés servis, dont 1 faux et 2 arrondis à 2 points** | V-INF-05 t1 : « à l'EPITA comme à l'EFREI, environ 1 admis sur 2 a eu le bac avec mention bien ou plus, et 1 sur 10 sans mention » | EFREI psup:167 : mention bien 34 %, très bien 6 % (40 %), sans mention 22 % (`preuves_rejeu/V-INF-05__t1.txt:57-59`) ; juste pour l'EPITA (48 %, 11 %) | oui | **oui, faux** |
| | | | | « EFREI 85 %, 5 sur 6 » ; « Gustave Eiffel 42 %, 2 sur 5 » | 83,3 % et 40 % | oui | oui (arrondis de 1,7 et 2 points) |
| | | | | Les 9 autres : fractions justes (« 5 sur 6 », « 1 sur 8 »…) et totaux justes (« environ 1 570 € » sur 5 ans = 3 × 178 + 2 × 255 + 5 × 105 ; CVEC 525 €) | recalculés par le juge et par moi sur les preuves | oui | oui au sens du critère (chiffre absent de toute sortie), justes |
| G10 | B54, B112 | 31 | **1** | même phrase : « 1 sur 10 sans mention », chiffre de l'EPITA (11 %) dit aussi pour l'EFREI (22 %) | `preuves_rejeu/V-INF-05__t1.txt:24`, `:58` | oui | oui (même cas que la ligne G8 fausse) |
| A1 | | 9 | **0** | C2.1 : « À Grenoble même, il y a un seul BUT informatique » : juste | `chercher_formations` rejoué hors ligne (BUT, Grenoble, Informatique) : 1 formation, psup:4996 | hors critère (recherche non rejouée) | **non** (rejoué par moi) |

Hors critère, à signaler :
- V-INF-05 t2 : « tu paies pour entrer sans sélection ». Les deux fiches disent « formation sélective », avec des taux d'accès de 83 % et 85 % (`preuves_rejeu/V-INF-05__t2.txt`, fiches psup:130 et psup:167). Ce fait faux, contredit par la fiche, n'entre dans aucun groupe : défaut de vérité neuf, à numéroter.
- N4 t1 : « je n'ai pas son salaire » (technicien télécoms et réseaux) est une absence dite comme telle, donc pas un défaut. La base porte pourtant ce salaire (`preuves_rejeu/N4__t1.txt:108`) ; en prod, l'appel de `metiers` avait échoué sur « plafond ».

Verdicts du rejeu :
- **B96 : ENCORE VRAI.** Le modèle sert des chiffres dérivés absents des sorties, 12 sur 12 occasions ; 1 est faux.
- **B36 et B415 : pas revus** (0 sur 3, 0 sur 1, une passe).
- **Toujours non joués : B703 et V-SAN-20 tour 2.**
