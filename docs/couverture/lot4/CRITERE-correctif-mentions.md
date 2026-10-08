# Correctif 2 du rebanc du lot 4 : nommer une option ou un parcours du lot 4 dans l'outil `metiers` (critère, écrit avant le code)

Go de Matteo 11831, relayé par Jarvis le 08/10 ; hors ligne, aucun appel payant, ni PR ni prod avant le retour de
Jarvis. Le correctif 1 (limite de MET.51 au rendu) est refusé (« ce n'est pas du tout le bon fix ») : rien ne touche à la
limite NSI.

## Le défaut mesuré

Rebanc du 08/10, P2 N4.2 (`results/demo/2026-10-08-couverture-lot4-rebanc/reponses_rebanc_v2i_passe2.json`) : le
modèle appelle `metiers` avec une mention neuf fois (« BTS CIEL option B électronique et réseaux », « BTS CIEL »,
« BTS cybersécurité informatique et réseaux électronique option électronique et réseaux »...) ; chaque appel rend
« précise le niveau et la mention ». `_mention_demandee` ne connaît que « licence X », « master X » et un diplôme de
santé par son libellé exact : aucune option ni aucun parcours du lot 4. La réponse finale n'a donc aucun métier de
l'option B.

## La règle, écrite avant le code

Une demande désigne les options ou parcours du lot 4 (`correspondance_for_lot4.csv`) ainsi :
- **le diplôme** : le niveau (`BTS`, `BUT`) suivi du nom de la spécialité en entier (mêmes mots, mots vides retirés),
  ou de son sigle. Le sigle est dérivé, jamais tapé : initiales des mots pleins du nom (SIO, SD, RT ; « R&T » se lit
  RT), ou suite des majuscules du nom de la filière Parcoursup (« Cybersécurité, Informatique et réseaux, ELectronique »
  donne CIEL) ;
- **l'option ou le parcours**, facultatif, après « option » ou « parcours » : sa lettre seule (« option B »), ou ses
  mots en entier, avec ou sans la lettre (« option électronique et réseaux », « option B : électronique et réseaux ») ;
- **sans option ni parcours** : toutes les options ou tous les parcours du diplôme, chacun sous son nom ;
- **une option ou un parcours nommé mais inconnu, ou nommé en partie** (« option électronique et systèmes
  communicants », « BTS CIEL électronique ») : refus, avec la liste des options ou parcours du diplôme ; jamais de
  correspondance approchée.

## Critères

| # | Critère | Mesure attendue |
|---|---|---|
| K1 | P2 N4.1 et N4.2 rejoués au niveau de l'outil | les 9 appels `metiers` par mention de P2 N4, relus dans l'archive (aucun tapé) et rejoués sur la base `0174aadc8313` : chaque formulation complète de l'option B rend les 4 métiers lisibles de l'option B (domoticien/ne, technicien/ne d'essais, technicien/ne intégrateur/trice électronique, technicien/ne télécoms et réseaux) et aucun métier propre à l'option A ; « BTS CIEL » rend les deux options ; « BTS CIEL électronique » et l'option inconnue sont refusés avec la liste des options |
| K2 | Non-régression de l'outil hors lot, à l'octet | tous les appels `metiers` des archives des bancs du 07/10 soir et du 08/10 (par mention, par fiche, par métier), rejoués sur la même base avec le code d'avant (`git archive` de 749649d4) et le code corrigé : sorties identiques à l'octet, sauf les appels qui nomment une option, un parcours ou un diplôme du lot 4, comptés et nommés ; plus les 23 questions de `docs/couverture/lot4/mesures/rendus_lot4.py`, identiques à l'octet |
| K3 | Tests | `tests/test_couverture_lot4.py` : option B nommée par sa lettre et par ses mots ; diplôme seul ; refus d'une option partielle ou inconnue ; une mention de licence et un diplôme de santé inchangés |
| K4 | Levier | un levier `ORIENTIA_SABOTAGE_V2` qui fait ignorer l'option nommée (toutes les options rendues) : le test « option B seule » doit rougir sous lui |
| K5 | Suite complète | réseau coupé, verte (empreinte `src_v2_sha` à relever à nouveau, `src/v2` change) |

Le sens « métier vers diplômes » et le rendu ne changent pas ; la limite NSI (L5) n'est pas touchée.

## Résultat (08/10, après le code ; commit acef4a32, empreinte 87e8d08850af)

| # | Mesure | Verdict |
|---|---|---|
| K1 | `mesures/rejeu_k1_mentions.txt` : 17 appels N4 des 3 passes rejoués. Chaque formulation complète de l'option B (avec ou sans le mot « option », avec ou sans la lettre, par le sigle ou le nom entier) rend les 4 métiers de l'option B et aucun métier propre à l'option A ; « BTS CIEL » rend les deux options ; « BTS CIEL électronique » et « option électronique et systèmes communicants » sont refusés avec la liste ; un nom de spécialité incomplet (sans « électronique ») garde le refus générique | tenu |
| K2 | `mesures/rejeu_k2_appels_metiers.py` : 56 appels `metiers` distincts des archives des deux bancs, code d'avant (`git archive` de 749649d4) contre code corrigé, même base : 45 identiques à l'octet ; les 11 autres nomment tous un diplôme du lot 4 (CIEL, SIO, BUT Informatique) et étaient refusés avant. Les 23 questions de `rendus_lot4.py`, la recherche filtrée et la route des domaines : identiques à l'octet | tenu |
| K3 | `tests/test_couverture_lot4.py` : option B par sa lettre, par ses mots, sans le mot « option », par le nom entier ; diplôme seul (CIEL 2, SIO 2, BUT Informatique 4, BUT R&T 5) ; parcours nommé (VCOD) ; refus avec la liste ; licence et diplôme de santé inchangés | tenu |
| K4 | levier `lot4_option_ignoree` : le métier propre à l'option A revient sous lui (test rouge sur la garantie) | tenu |
| K5 | suite complète réseau coupé, `METIERS_BASE` posée : 4337 réussis, 0 échec, 53 ignorés (bruts absents, adhésion réseau) ; `src_v2_sha` 87e8d08850af relevé sur `git archive` de acef4a32 et inscrit (`src/api/v2.py`, `docs/prod/empreintes_attendues.json`) | tenu |

Défaut trouvé en codant : la normalisation habituelle (`insertion.norme_libelle`) coupe tout ce qui suit « parcours »,
et « BUT SD parcours visualisation » rendait les deux parcours ; la résolution du lot 4 normalise sans couper
(`correspondance_lot4.norme`), vu par le test du parcours nommé. Témoin d'image : `src.collect.graphe_metiers` et
`correspondance_lot4`, importés par l'outil, s'importent depuis une copie de `src/` seule, sans aucun fichier de données.

**Écart, écrit tel quel (relevé par Jarvis le 08/10)** : mon message du 08/10 disait « partielle ou inconnue : refus avec
la liste ». C'est vrai quand la spécialité est reconnue (nom en entier ou sigle) et que l'option est partielle ou
inconnue. Quand le NOM DE LA SPÉCIALITÉ lui-même est partiel (« BTS Cybersécurité, informatique et réseaux, option A :
informatique et réseaux », « BTS cybersécurité informatique et réseaux », sans « électronique », P1 et P2 N4.1), la
demande n'est pas reconnue comme du lot 4 et garde le refus générique (« ex. master Actuariat ou licence
Mathématiques »), sans la liste des options. Au backlog : B22.
