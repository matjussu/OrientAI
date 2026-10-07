# Correctif hors ligne de la v0.6 : rejeu du banc du 07/10 (ordre 2026-10-07-1423), 07/10/2026

Critères écrits avant le code : contrat v0.6, section 8.8 (commit 196fc035, validés par Jarvis le 07/10). Aucun appel
payant : tout est joué réseau coupé (`unshare -rn`), base `c44cb994d85e`, code final `src_v2_sha 7f241fce98a1`, prompt v6 `733f41e451a5`.

Scripts et sorties (dans ce dossier) :
- `rejeu_banc_0710.py` → `rejeu_banc_0710.json` : les 3 passes du banc du 07/10, 44 brouillons archivés (36 premiers,
  8 réécrits), chacun passé par `Pipeline._controler` de la v2i (le même appel que le cerveau servi) ;
- `rejeu_v06.py` → `rejeu_v06.json` : le rejeu 8.1 du 06/10 (banc final, bancs du 05/10, 1 005 réponses historiques),
  rejoué sur le code final.

## 1. Témoin d'identité (critère 1)

| | Appels rejoués | Texte identique à l'archive | Écart rattaché à un point de l'ordre | Écart sans cause |
|---|---:|---:|---:|---:|
| Code de départ (25e9f408) | 91 | 91 | 0 | 0 |
| Code final | 91 | 64 | 27 (points 5 et 5bis) | **0** |

Les 27 écarts sont des sorties `metiers` qui, une fois retirés les seuls ajouts des points 5 et 5bis (nombre de la fiche,
nombre de l'arrêté, tête de liste), redeviennent identiques à l'archive (`ramene_a_l_archive`). Témoin du rejeu : sur le
code de départ, les réécritures qu'il déclenche sont celles du banc, tour par tour (3, 1, 4 ; 0 écart sur les 36 tours,
mêmes contrôles que `f06_declenche` et `c4_declenche` archivés).

Rejeu 8.1 sur le code final : `rejeu_v06.json` est **identique à l'octet** à celui du 06/10, historique compris (C4 :
106 relevés avant, 106 après ; aucun relevé perdu ni ajouté).

## 2. Réécritures par passe (critère 2)

| | P1 | P2 | P3 |
|---|---:|---:|---:|
| Banc du 07/10 (tours réécrits) | 3 | 1 | 4 |
| dont à tort (rapport du banc) | 2 | 1 | 4 |
| Rejeu, code final : réécritures déclenchées | 1 | 0 | 0 |
| dont à tort | **0** | **0** | **0** |

La seule restante est P1 Q1.1 (F1 : identifiants `c-` recopiés au lieu de `m-`), juste. Disparues : C4 x6 (masters des
voies d'accès Onisep, point 2), C4 x1 (catégorie « Finance et assurance », point 2), F3 (b) x1 (P3 Q1.1, point 3 : la
phrase cite, et « économie » n'est plus lu comme un master). P3 Q1.1 publie désormais `garantie_metiers=True` (critère 5).

## 3. Précision des contrôles et modes (point 4, règle 4.1 complétée en 8.8)

Unité : une phrase distincte relevée par tour. Corpus : rejeu 8.1 (banc final du 06/10, bancs du 05/10) et banc du
07/10, rejoués avec le code final. Lecture : la condition du contrôle vérifiée contre les sorties d'outil du tour (même
lecture que le rejeu 8.1).

| Contrôle | Banc final 06/10 | Bancs 05/10 | Banc 07/10 | Justes / n | Précision | Mode avant | Mode (8.8) |
|---|---|---|---|---:|---:|---|---|
| F1 identifiant | 0 | 0 | 1 (P1 Q1.1, juste) | 1/1 | | réécriture | réécriture (C1 étendu, hors règle 4.1) |
| F2 métier adossé | 1 (P2 Q8.1, à tort : condensé de deux fiches rendues) | 14 (13 de la passe de référence v2g, sans outil metiers ; v2h p1 Q8.1) | 0 | 14/15 | 93 % | réécriture | **réécriture**, pas de retrait (< 95 %) |
| F3 (a) couple cité | 0 | 0 | 1 (P1 Q2.1, à tort : 5 licences justes, un seul identifiant) | 0/1 (prototype : 0/5) | | trace | trace |
| F3 (b) couple sans citation | 0 | 1 (p3 Q4.1, juste) | 0 | 1/1 | | réécriture | **trace** (n < 5) |
| F4 niveau | 0 | 0 | 0 | 0/0 | | réécriture | **trace** (aucun relevé : jamais mesuré) |
| F6 sens | 0 | 3 (« jugé suffisant », « formation suffisante » x2, justes) | 0 | 3/3 | 100 % | réécriture, retrait | **trace** (n < 5) |
| F7 voie | 3 (P1, P2, P3 Q1.1, justes) | 2 (cible p1 Q1.1, prod L1, justes) | 0 | 5/5 | 100 % | réécriture, retrait | **réécriture**, pas de retrait (n < 10) |
| F8 temps | 0 | 4 (3 justes, 1 à tort) | 0 | 3/4 | 75 % | trace | trace |
| C4 suite | 0 | 0 | 0 (7 avant le correctif, toutes à tort) | | | réécriture | réécriture (G2, hors règle 4.1 dans le contrat) |
| Absence de métier | 0 | 2 (1 juste, 1 indéterminé) | 3 (à tort : salaire, voie CAPES, « mathématicien » que l'outil dit non relié) | 1/5 | | trace | trace |
| Mention inconnue | 1 (MEEF, juste) | 12 tours (à tort) | 15 (à tort : têtes de catégorie, établissements, étapes) | environ 1 % | | trace | trace |

F2, lecture à dire : 3 des 14 justes sont un renvoi (« regarde plutôt l'Onisep (fiche métier « statisticien ») », Q6.1 et Q10.2 de la
passe v2g) ou une négation (« je ne peux pas te dire quelle part devient ingénieur, data scientist », Q7.1) : le métier est bien nommé sans sortie d'outil,
mais la phrase n'affirme rien de faux. Lue « faute à corriger », la précision serait 11/15 (73 %), et F2 passerait en
trace. J'applique la lecture du rejeu 8.1 (condition contre les sorties d'outil), écrite avant ; l'autre est dite ici
pour que la décision soit prise en connaissance de cause. Rejeu 8.1 du 06/10 : il comptait F2 par tour (9/10) ; par
phrase, c'est 14/15.

**Conséquence à dire** : F6 (minimum présenté comme suffisant) et F4 (niveau), familles que le lot traite, ne déclenchent
plus de réécriture faute de relevés en nombre ; F7 ne fait plus retirer de phrase. Une faute de ces familles reste
tracée et serait publiée ; la notation du rebanc la lirait. La garantie publiée `garantie_metiers` ne porte plus que sur
F2 et F7 (les contrôles actifs).

## 4. Point 8 (C1) : retrait de F2 en dernier recours

F2 : 14/15, soit 93 %, sous les 95 % du retrait. **Non activé** : une faute F2 qui survit à la réécriture est publiée
avec `garantie_metiers=False`, comme au contrat 8.1. La prod v2h retirait le métier non adossé (main `pipeline.py:525`) :
cette protection reste perdue en v2i, et c'est dit ici.

## 5. Point 9 : F2 et les textes « de n'importe quel outil »

Mesure (sonde hors arbre, mêmes rejeux) : F2 avec les textes de tous les outils contre les textes de `metiers` seul.
Banc du 07/10 : 0 et 0 relevé ; banc final : 1 et 1 ; bancs du 05/10 : 16 et 16, mêmes métiers. **Aucun relevé réel ne
change.** Le code est gardé (tous les outils, même logique que C4 au point 2), et le contrat est aligné (section 4.2).

## 6. Points 5, 5bis et C3 : listes limitées

Base : elle ne porte pas le nombre de formations minimales d'une fiche (MET.861 : 2 formations jointes, aucun compte
dans `metier_lu`, `lien`, `noeud`) ni celui des licences compatibles d'un master (15 licences dans la base). Accord de
Jarvis (07/10) : `src/v2/metiers_fiches.json`, extrait par `src/collect/metiers_fiches.py` des mêmes sources vérifiées
que la base (export Onisep du 15/09/2026, sha `b4cf7f20c11a` ; annexe de l'arrêté, alias appliqués). 1 124 métiers, 394
masters ; MET.861 = 7 (test, et témoin d'une valeur faussée). Formulation de la sortie alignée sur l'exemple du prompt v6
(Matteo 11746) : « la fiche Onisep cite 7 formations minimales, dont 2 dans ma base ; liste limitée » ; « ... toutes
dans ma base ; liste complète » quand la base relie toute la fiche ; « sa fiche en cite 12 » par métier dans le sens
formation vers métier ; « l'arrêté cite 10 licences compatibles, dont 5 dans ma base ; liste limitée ».

C3, sur les 43 métiers à formation minimale de la base :
- 32 avec voie d'accès et 10 sans voie : la fiche cite plus de formations que la base n'en relie. Pour les 10 sans
  voie, l'outil disait « peut en citer » : c'était exact mais trop prudent ; le rendu « en cite d'autres » était vrai ;
- 1, MET.487 (responsable biométrie), avec voie : la fiche en cite 2, la base relie les 2. Le rendu « la fiche Onisep
  en cite d'autres » y était **faux**. Corrigé : `liste_limitee` faux, tête « les 2 que cite la fiche sont reliées
  ici ».

Licences compatibles : 214 masters sur 215 ont dans l'arrêté plus de licences que la base n'en relie (le 215e, MIASHS,
était un écart de graphie, réglé par l'alias). La sortie le dit par master (« l'arrêté en cite 10 ; liste limitée aux
licences de ma base »), sans phrase ajoutée par le code (la phrase de limite validée nomme la fiche Onisep, pas l'arrêté).

Taille des sorties `metiers` du banc : +10,9 % au total, au plus +19,8 % sur un appel (seuil du contrat 2.4 : 20 %).
Formes écartées par la mesure : le nombre aussi dans la liste des masters compatibles (+20,3 % au total, +70 % sur la
licence Mathématiques ; le champ `liste_limitee` reste posé) ; « la fiche Onisep cite N formations minimales » par
métier (+42,8 % sur un appel), puis « sa fiche Onisep en cite N » (+26,3 %).

## 7. B1 (point 1) : ce qui est mesuré

- `src_v2_sha` de `git archive origin/main` (97413b24) : `1bcaad534375` (recalculé le 07/10) ; de ce code : `7f241fce98a1`.
- Sur ce code, `ORIENTIA_V2_VERSION=v2h` exige `1bcaad534375` et refuse de démarrer (test
  `test_seule_la_v2i_demarre_sur_ce_code`, message nommant `1bcaad534375`).
- Défaut : v2i ; `docs/prod/empreintes_attendues.json` exige v2i et les empreintes de ce code (test
  `test_canary_exige_les_empreintes_de_la_version_par_defaut`).
- Merger ce code, c'est mettre la v0.6 en prod ; retour arrière : revert du merge, plus de repli par variable.

## 8. Tests (critère 6)

Suite complète, réseau coupé : 4 271 tests, 4 267 verts, 53 sautés, 4 rouges, les 4 tests de fumée, qui demandent la
boucle locale (5 verts sur 5 avec la boucle locale seule, toujours sans réseau). Chaque correctif a son témoin négatif
(le relevé à tort disparaît), son témoin positif et son levier : `c4_ignore_voies`, `c4_sans_garde_categorie`,
`limite_par_paragraphe`, `liste_complete` (existant). Témoins rejoués sur le code fautif (`git archive` de 196fc035,
hors arbre) : 6 témoins négatifs rouges, 7 tests verts sur les deux codes.

## 8 bis. F7 et la limite de voie au format du prompt v6 (retour de Jarvis, 07/10)

Le prompt v6 (l.51) réserve « seuls » et « uniquement » aux listes complètes et demande « parmi », le compte « dont N
dans ma base » ou « liste limitée ». F7 (et le rendu, qui omet la phrase de voie si la limite est dite) reconnaissait la
limite à « seul » et « uniquement » : une totalisation (« la seule voie : le CAPES section mathématiques... pour devenir
professeur/e de maths ou de physique-chimie ») passait pour une limite, et « parmi les voies reliées dans ma base » était
relevé. La limite se lit désormais à « reli », « ma base », « parmi », « limit » (`_RESTRICTION_VOIE`). Témoins : 3
phrases au format v6 non relevées, 2 totalisations relevées, le rendu ajoute la phrase de voie après une totalisation ;
rejoués sur e87d1719 (hors arbre) : 5 rouges, 1 vert sur les deux codes. Rejeux : banc du 07/10 et 8.1 identiques à
l'octet (les 5 vrais relevés F7 restent).

## 9. Limites

- Les brouillons ont été écrits par le modèle sous le code et le prompt du 07/10 : le rejeu dit ce que les contrôles
  corrigés auraient fait de ces textes, pas ce que le modèle écrira avec les nouvelles sorties d'outil (nombres de la
  fiche et de l'arrêté). Seul le rebanc le dira.
- La totalisation « actuaire » reste possible : la limite était déjà dans la sortie, le nombre (« la fiche en cite 7 »)
  s'y ajoute, sans garantie que le modèle le reprenne.
- Les fautes P2 Q7.1 (« seuls les deux ») et P1 Q5.1 (titre MIASHS) ne sont vues par aucun contrôle actif (point 13 :
  pas de micro-correctif du prompt).
