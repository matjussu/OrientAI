# Ce dont Claire a besoin pour répondre : carte besoin, information, outil cible

Demande de Matteo 13851 (30/10), relayée par Jarvis : recadrer L3 par les besoins de Claire, pas par l'usage actuel des
outils. 30/10/2026, Claudette 2. **0 USD**, traces existantes seulement. Mesures (branche `feat/verificateur-chiffres`,
`docs/vitesse/lot3/mesures/`, commits 214162ff et 945f9061) : `besoins.py` et `besoins.txt` (information servie par
type de question, et ce qui l'a fournie), `besoins_cible.py` et `besoins_cible.txt` (ce qu'un outil cible aurait
évité), `audit_outils.txt` §4 (motifs du choix d'outil), `savoir.txt` et `declencheur_sante.txt`.

## En une minute

1. **Ce qui coûte du temps, c'est ce que les outils laissent décider au modèle**, pas le nombre d'appels. Les bornes de
   raisonnement par motif (elles se recouvrent) : thème de `chercher_connaissance` 567 s, « lire la fiche ou non » 567 s,
   champs du profil 567 s, rayon et distance 453 s, nom exact de la filière 283 s, sur 12 644 s.
2. **Les appels qui n'apportent rien à la réponse** font 1 028 s (8 %) et 2,19 USD (10 %), plus 340 s d'appels « profil
   seul ». Le plus gros paquet est la voie d'accès et les règles (type D : 350 s, 0,89 USD) : sections cherchées puis non
   citées, `suites` en erreur.
3. **L'information servie a une forme stable par besoin.** Pour une formation nommée (chances, comparaison, indicateur,
   école privée : 59 tours), ce sont toujours les mêmes champs : taux d'accès, places, candidats, admis par type de bac,
   insertion, coût. 80 % des chiffres servis venus d'une lecture de fiche tiennent dans ce bloc.
4. **Mais rendre ce bloc avec la recherche ne se paie pas en appels** : sur les k premiers résultats de toute recherche,
   le solde de coût est négatif (−1,16 à −5,00 USD, bloc réel de 1 714 caractères par fiche) pour 23 à 111 s
   gagnées. L'outil cible est donc un outil qui **résout** la formation nommée et rend le bloc **pour elle seule** :
   neutre en coût (0,31 USD de surcoût, 0,34 USD de lectures évitées). Le gain attendu est la délibération « lire ou
   non », pas l'appel : à mesurer à l'éclaireur, pas supposé.
5. **Le savoir de santé est déjà en base** : le rendre d'office (28 tours touchés, tous de santé, 0 faux positif) se fait
   dans le pipeline, sans toucher `outils.py`. C'est la seule marche de L3 qui peut partir avant la fusion de v2t.

## 1. Méthode

- **Types de question** : les 79 questions distinctes des 165 tours, classées à la main, un type principal par tour
  (`TYPES` de `besoins.py`).
- **Information servie** : les nombres de la réponse avec leurs porteurs (fiche et champ, `verification_finale.adosses`),
  les formations désignées, les sections citées, les métiers et les suites nommés.
- **Provenance** : le premier outil du tour qui a rendu cette information, rattaché à l'appel qui l'a demandé. Un appel
  de recherche est « utile » s'il a fourni au moins une information servie.
- **Limite** : une part de l'information n'a pas d'outil retrouvé dans le tour (de 2 à 37 % selon le type). Pour C et F,
  c'est surtout l'information d'un tour précédent de la conversation ; ailleurs, de l'information ajoutée par le code ou
  rattachée autrement (métiers, chaînes), que la trace ne relie pas à un appel.

## 2. La carte

| Besoin (tours, durée médiane) | Information servie (les plus fréquentes) | D'où elle vient aujourd'hui | Ce qui se perd | Outil cible |
|---|---|---|---|---|
| **A. Mes chances dans une formation nommée** (25, 62 s) | taux d'accès, places, candidats, admis par type de bac, part des bacs pro, insertion, salaire | lecture de fiche 57 % (dont détail 40 %), recherches 27 % | 7 appels sans apport (162 s) ; « lire ou non » | `trouver_formation` qui résout la formation nommée et rend le bloc pour elle seule, avec la ligne du bac de l'élève |
| **B. Comparer des formations nommées** (23, 85 s) | taux d'accès, places, candidats, admis par bac (pro, général, techno), métiers, insertion | lecture de fiche 54 %, `chercher_formations` 25 % | 10 appels sans apport (113 s), dont 3 erreurs de filière | le même bloc, pour 2 ou 3 formations résolues |
| **C. Trouver selon des critères** (27, 95 s) | taux d'accès, formations, places, admis par bac (pro, techno), insertion, parts d'acceptés | `chercher_formations` 49 %, lecture de fiche 35 % | 7 appels sans apport (72 s), dont 3 recherches vides ; choix du rayon (borne 453 s) | `chercher_formations` qui choisit le rayon (élargit jusqu'à assez de résultats, distance par ligne) et ajoute la part des admis du bac de l'élève |
| **D. Voie d'accès et règles** (33, 74 s) | formations, taux d'accès, sections de la réforme de santé, chaînes, part des bacs pro, coût | lecture de fiche 42 %, recherches 20 %, connaissance 11 %, `suites` 6 %, sans outil 20 % | **23 appels sans apport (350 s, 0,89 USD)** : 10 `chercher_connaissance` non cités, `suites` 6 fois sans apport et 5 en erreur ; thème (borne 567 s) | sections de santé rendues d'office ; `suites` qui résout les sigles ; `theme` retiré |
| **E. Coût** (9, 95 s) | coût total et annuel, sections frais et bourses | recherches 32 %, lecture de fiche en détail 23 %, connaissance 22 % | 7 appels sans apport (93 s), 1 seul appel utile en médiane | le coût dans les lignes de recherche quand la question parle de coût (le code le détecte déjà pour la lecture d'office M5) ; section des frais d'IFSI (B307) |
| **F. Débouchés, salaires** (11, 75 s) | métiers, salaire médian (43 valeurs venues d'une lecture de fiche), masters | `chercher_masters` 22 %, `metiers` 20 %, lecture de fiche 17 % | rien de mesurable (0 appel sans apport) | le salaire médian dans les lignes de `chercher_masters` quand la question le demande |
| **G. Orientation vague** (26, 62 s) | métiers, quelques formations (3,5 informations par tour) | recherches 24 %, `metiers` 13 % | **8 appels « profil seul » (220 s) et 8 sans apport (238 s)**, dont 10 `metiers` non servis | profil enregistré par le code (L3b) ; pas d'outil cible mesurable au-delà |
| **H. Comprendre un indicateur** (6, 75 s) | taux d'accès, places, candidats, admis par bac, boursiers | lecture de fiche 83 % | rien (0 appel sans apport) | rien : `lire_fiche` et ses définitions font le travail |
| **I. École privée** (5, 72 s) | taux d'accès, places, mentions, coût | lecture de fiche en détail 59 % | rien | le bloc de A, avec le coût |

## 3. Les écarts avec les outils actuels, chiffrés

| Écart | Besoins touchés | Mesure | Gain |
|---|---|---|---|
| Le modèle choisit un `theme` qui ne sert qu'à départager deux sections à score égal | D surtout | 20 tirages sur 150 du choix d'outil ; rempli 142 fois sur 149 | borne 567 s ; 0,13 USD de liste |
| Le modèle choisit un rayon, et le refait | C | 16 tirages | borne 453 s |
| Le modèle cherche le nom exact d'une filière, et relance après une erreur | B, C, D | 10 tirages ; 26 appels de relance ; « Maïeutique » proposé « Mécanique » | borne 283 s ; 48 s et 0,62 USD mesurés |
| Le modèle décide de lire une fiche dont il lui manque le bloc du besoin | A, B, H, I | 20 tirages ; 14 lectures strictement évitables | borne 567 s ; 56 s mesurés ; bloc complet sur la seule formation résolue : 0,31 USD de surcoût contre 0,34 USD de lectures évitées, **neutre en coût** |
| Le modèle reconstruit de mémoire des règles qui sont en base | D (santé) | 10 des 14 tirages au 1er appel | 46 s de raisonnement sur 502 s des tours de santé de la capture |
| Le profil est enregistré par un appel du modèle | G, A | 14 appels « profil seul » ; 20 tirages « champs du profil » | 340 s mesurés ; borne 567 s ; 1,33 USD |
| Trois outils ne servent presque à rien | tous (coût) | 0, 1 et 3 appels | 0,73 USD |

Écarté par la mesure : rendre le bloc avec les k premiers résultats de toute recherche (solde −1,16 à −5,00 USD,
`besoins_cible.txt` §4) ; la fusion de `chercher_masters` ne répond à aucun besoin mesuré (gain de liste seulement).

## 4. Limites

- 165 tours, un seul banc (vertical : informatique, santé, maths) ; les types sont classés à la main, un seul par tour.
- Les bornes de raisonnement viennent de 150 tirages sur 19 tours (capture du 29/10) et se recouvrent.
- La provenance prend le premier outil qui a rendu l'information ; une information rendue deux fois compte pour le
  premier.
- Un outil changé change ce que le modèle fait ensuite : seul un éclaireur mesure la délibération retirée.
