# Audit des outils du cerveau, outil par outil

30/10/2026, chantier vitesse, lot 3. **0 USD**, aucun modèle appelé, aucune base ouverte, aucun code de prod touché.
Mesures : `mesures/audit_outils.py` (rejouable), sortie `mesures/audit_outils.txt` ; « §n » renvoie à ses sections.
Données : les 165 tours de la phase 0 (`mesures/phase0.py`, `JEUX` : Scaleway, bras de référence, prompt v8), 596
appels finis, 874 outils tous rattachés à leur appel (`commun.tours_banc`) ; échantillon étiqueté de la capture du
29/10 (19 tours v2r, 150 paragraphes de recherche). Coût total de référence : 22,016 USD, temps total 12 644 s.

## En une minute

1. **Les outils pèsent 42 % du coût, presque rien du temps.** La liste d'outils renvoyée à chaque appel coûte 5,1 USD
   (23 %, §1) ; les sorties d'outils renvoyées aux appels suivants 4,0 USD (18 %, §2 ; contrôle d'instrument : sur 128
   tours, elles représentent 95 % de la croissance de l'entrée, §2). Mais retirer de l'entrée ne gagne pas de temps : le délai au
   premier octet ne dépend pas de la taille de l'entrée (0,013 s par millier de jetons, R² 0,001, 228 appels, §7).
2. **Le temps que les outils font perdre est dans le raisonnement, pas dans les appels ratés.** Les appels qui ne font
   que relancer un outil après une erreur ou un vide : 26, soit 48 s (0,4 %) et 0,62 USD (§6.1). Le choix d'outil, lui,
   pèse au plus 2 211 s (17 % du temps ; IC 1 875 à 2 542 s), borne haute estimée sur l'échantillon (§4).
3. **Deux constats de la phase 0 sont corrigés.** Les « 70 recherches vides » comptaient `metiers`, `suites` et
   `chercher_connaissance`, qui ne rendent jamais d'identifiant même pleins ; les vrais vides sont 25 recherches de
   formations, 17 procédures, 9 métiers, 4 suites, 1 `trouver_formation` (§2.2). Et la **lecture d'office des premiers
   résultats (P3) perd de l'argent dans toutes les variantes** : de -0,3 à -4,5 USD sur les 165 tours, pour au plus
   158 s gagnées (§6.2), parce que 50 des 78 appels de lecture seule demandent le détail.
4. **Un paramètre ne sert presque à rien et coûte de la réflexion** : le `theme` de `chercher_connaissance` ne fait que
   départager deux sections à score égal (code, §1.1) ; il est rempli 142 fois sur 149, jamais à T0 (§4), et le choix du
   thème revient dans 20 des 78 paragraphes de choix d'outil (« T4 (or T3) », §4).
5. **Trois outils sont presque inutilisés** : `trouver_commune` (0 appel), `comparer` (1 ; `lire_fiche` à plusieurs
   fiches le fait 106 fois), `lister_valeurs` (3) ; leur place dans la liste coûte 0,73 USD en équivalent v2s (§1.2).

## 1. Outil par outil

Appels : sur les 165 tours (dont refusés au plafond des 6 recherches). Erreur et vide : part des appels exécutés. Sortie :
jetons rendus au modèle, médiane. Induit : sortie x appels qui suivent x prix d'entrée. Liste : place dans le
catalogue compacté de la v2s, et son coût sur les 165 tours (§1, §2).

| Outil | Appels (refusés) | Erreur | Vide | Sortie méd. / p90 (jetons) | Induit USD | Liste : car. / USD | Constat |
|---|---|---|---|---|---|---|---|
| chercher_formations | 177 (9) | 13 % | 15 % | 352 / 1 391 | 0,47 (2,1 %) | 4 035 / 1,20 (5,5 %) | 20 erreurs sur un nom de filière inexact, 2 sur une commune homonyme ; `types` (997 car.) en est le plus gros paramètre |
| lire_fiche | 156 (1) | 1 % | 0 | 3 500 / 6 098 | **1,97 (8,9 %)** | 684 / 0,24 | la plus grosse sortie ; detail=true dans 93 appels sur 154, 6 335 car. par fiche contre 3 216 ; définitions = 28 % de ses caractères |
| chercher_connaissance | 149 (3) | 0 | 12 % | 1 297 / 1 596 | 0,71 (3,2 %) | 1 186 / 0,41 | 4 extraits rendus, 42 % cités ; `theme` 372 car. sans effet hors égalité |
| mettre_a_jour_profil | 132 (2) | 0 | n/a | 50 / 82 | 0,04 | **2 524 / 0,87 (4,0 %)** | 2e outil le plus lourd de la liste ; 14 appels « profil seul » (phase0) |
| metiers | 84 (10) | 3 % | 12 % | 464 / 1 257 | 0,16 | 1 270 / 0,37 | vides : « cybersécurité », « enseignant », « professeur des écoles » (non relié) |
| trouver_formation | 81 (1) | 0 | 1 % | 548 / 750 | 0,22 | 1 545 / 0,34 | `types` (1 013 car.) répète la définition de chercher_formations |
| suites | 63 (6) | 9 % | 8 % | 1 631 / 2 081 | 0,18 | 1 550 / 0,54 | 5 erreurs sur un sigle (MIASHS, TSI) ; description de 796 car. |
| chercher_masters | 28 (0) | 0 | 11 % | 2 062 / 7 086 | 0,30 | 1 815 / 0,63 (2,9 %) | 28 appels pour 2,9 % du coût de la liste ; mêmes filtres que chercher_formations |
| lister_valeurs | 3 (1) | 0 | n/a | 114 | 0,00 | 1 350 / 0,28 | quasi inutilisé ; l'erreur de filière rend déjà les noms proches |
| comparer | 1 (0) | 0 | n/a | 689 | 0,00 | 438 / 0,15 | remplacé de fait par lire_fiche à plusieurs fiches (106 fois) |
| trouver_commune | 0 | n/a | n/a | n/a | 0 | 331 / 0,11 | jamais appelé ; les recherches résolvent la commune elles-mêmes |

Séquences (§3) : la suite la plus fréquente d'un appel au suivant est recherche puis lecture (`chercher_formations` ->
`lire_fiche` 55, `trouver_formation` -> `lire_fiche` 50, `chercher_connaissance` -> `lire_fiche` 41) ; vient ensuite la
même recherche relancée (`chercher_formations` -> `chercher_formations` 40). Outils demandés ensemble : surtout
`chercher_connaissance` + `chercher_formations` (40). Recouvrements : `trouver_formation` et `chercher_formations` dans
24 tours ; `metiers` (profession réglementée de santé) et `suites` PASS/LAS dans 7 des 12 tours concernés.

Arguments qui échouent (§5) : noms de filière tapés au lieu des noms de la base (« Ergothérapie » pour « D.E
Ergothérapeute », « Diététique » pour « Diététique et nutrition ») ; voies de santé sans entrée directe après le bac
demandées comme filière (« Maïeutique » 3, « Kinésithérapie » et « Masso-kinésithérapie » 2 : aucune note ; la même
demande de maïeutique par `intitule_contient` reçoit la note PASS/LAS, 4 fois) ; suggestions par ressemblance de chaîne
sans rapport (« Maïeutique » -> « Mécanique », « Orthophonie » -> « Philosophie ») ; « Montreuil » sans département
(2) ; recherches vides chargées de filtres (7 à 4 filtres, 7 avec `apprentissage`). `pres_de` et `tri` arrivent
toujours en chaîne JSON (121 sur 121), décodés sans erreur. Le cas
Dauphine (« Paris ») n'est pas dans les 165 tours ; il est mesuré et corrigé ailleurs (B240, en prod).

## 2. Pistes, classées par gain mesuré

Coûts en équivalent v2s (catalogue de la prod sur les 552 appels qui portent la liste, §1.2) ; temps sur les 165 tours.
« Borne » : majorant mesuré ; « supposé » : non mesurable sur les traces.

| # | Piste (mécanisme) | Gain mesuré : coût | Gain mesuré : temps | Risque | Trace |
|---|---|---|---|---|---|
| T1 | **Profil enregistré par le code** (B120, P5 de la phase 0) : `mettre_a_jour_profil` sort de la liste | 0,87 USD de liste (4,0 %) + 0,46 USD des 14 appels « profil seul » = **1,33 USD (6,1 %)** | 340 s (2,7 %) des appels « profil seul » ; « champs du profil » dans 20 tirages O sur 150 : borne 567 s | Moyen : profils inventés par mistral-small mesurés à B120 | §1.2, phase0 §2, §4 |
| T2 | **Retirer `trouver_commune`, `comparer`, `lister_valeurs`** | **0,73 USD (3,3 %)** | ~0 (§7) | Faible : 0, 1 et 3 appels ; `lire_fiche` à plusieurs fiches (106) et le message d'erreur des filières (noms proches) font le même travail | §1, §1.2, §3 |
| T3 | **Résolution par l'outil** : filière trouvée par mots ou racine (pas par ressemblance de chaîne), note PASS/LAS aussi sur `filieres`, sigles de licence (MIASHS) et noms de métier usuels résolus, commune homonyme tranchée quand une seule a des formations | 0,62 USD (2,8 %) : 26 appels de relance seule évités | 48 s (0,4 %) mesurés ; « nom de filière » dans 10 tirages O : borne 283 s | Faible si l'outil ne résout que sur correspondance unique, sinon il garde l'erreur actuelle | §5, §6.1 |
| T4 | **Détail ciblé de `lire_fiche`** (champs demandés, ou coût, alternance et insertion rendus avec l'essentiel) | borne 0,61 USD (2,8 %) | ~0 (§7) | Moyen ; quels champs du détail servent n'est **pas mesuré** (supposé) | §6.3 |
| T5 | **`chercher_masters` fusionné dans `chercher_formations`** (type « master ») | 0,53 USD (2,4 %), taille du schéma fusionné **supposée** | ~0 ; moins d'outils à choisir : supposé | Moyen : filtres MonMaster propres (5 paramètres, 273 car. gardés) | §1.1, §1.2 |
| T6 | **Types de formation définis une seule fois** (`trouver_formation`, `lister_valeurs` renvoient à `chercher_formations`) | 0,46 USD (2,1 %) ; 0,23 USD si T2 est fait | ~0 | Faible : le modèle lit les deux outils dans la même liste | §1.1, §1.2 |
| T7 | **Retirer `theme` de `chercher_connaissance`** (T0 reste routé par `demande_sur_claire`) | 0,13 USD (0,6 %) de liste ; borne 0,42 USD de raisonnement | **borne 567 s (4,5 % ; IC 374 à 837 s)**, la plus grosse des bornes par motif ; réalisation supposée | Faible sur les résultats : départage à score égal seulement (code) ; à confirmer par un rejeu lexical hors ligne des 149 appels avec et sans thème | §1.1, §4 |
| T8 | Définitions dites une fois par tour dans `lire_fiche` | 0,08 USD (0,3 %) ; toutes les définitions : 0,59 USD (2,7 %) | ~0 | Faible pour le dédoublonnage ; élevé si on les raccourcit (« Ne dit pas » garde la justesse) | §6.4 |
| T9 | Compteur de recherches restantes dans la sortie (P7) | non chiffrable | borne 198 s (7 tirages O) ; supposé petit | Faible | §4, §6.4 |

**Écartées par la mesure :**
- Lecture d'office des k premiers résultats (P3 de la phase 0) : solde négatif dans les 6 variantes, de -0,33 USD
  (`trouver_formation`, 1re fiche, détail : 13 appels et 59 s évités) à -4,5 USD (k=3 en détail : 39 appels et 158 s
  évités) (§6.2).
- Deux extraits au lieu de quatre dans `chercher_connaissance` : 0,32 USD, mais 73 citations viennent des rangs 3 et 4
  (§6.3).
- `chercher_formations` limité à 10 lignes : 0,10 USD, mais 100 formations lues ou citées viennent du rang 11 et au-delà
  (§6.3).

**Cumul sans double compte** (T1, T2, T3, T5, T6 réduit à 0,23 USD, T7) : environ 3,6 USD sur 22,0 (16 %), dont
1,3 USD pour T1 seul ; le temps mesuré gagné reste petit (340 + 48 s, 3,1 %), le reste du temps est la borne du choix
d'outil (§4), que seul un banc mesure.

## 3. Limites

- Le catalogue est reconstruit depuis le code de cette branche (drapeaux de `src/api/v2.py`), pas lu dans les traces ;
  il recoupe la sonde du 26/10 (14 497 caractères en v2p/v2r ici, 14 125 mesurés chez Scaleway sur la v2l).
- Les coûts induits supposent 0,31 jeton par caractère pour les sorties d'outils (étalonnage de `commun.py`) ; le
  contrôle sur 128 tours en explique 95 % de la croissance de l'entrée.
- Les bornes de raisonnement par motif viennent de 150 tirages sur 19 tours d'un seul jeu (v2r, 29/10), étendues aux
  165 tours ; un paragraphe qui nomme un motif ne parle pas que de lui ; les motifs se recouvrent.
- Un appel évité raccourcit aussi les appels suivants (non compté : gains sous-estimés) ; un outil changé change ce
  que le modèle fait ensuite, ce que seul un banc mesure.
- Les gains en coût sont au prix publié de Scaleway, sans tarif de cache ; si Scaleway publiait un tarif de cache, les
  pistes sur la liste d'outils (T1, T2, T5, T6, T7) perdraient l'essentiel de leur gain.
