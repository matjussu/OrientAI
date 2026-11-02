# Le vérificateur en observation seule : conception

Ordre 2026-11-02-1515 (Jarvis), décision de Matteo 14020 et 14022 : « le vérificateur est juste inutile, on ferait mieux
de l'enlever », tranchée en **A** : il passe en **observation seule** en prod. Il n'agit plus (aucune réécriture, aucun
retrait de phrase), mais il note, tour par tour, ce qu'il aurait signalé. Exigence de forme de Matteo (14024) : un seul
point d'entrée pour l'interrupteur, la décision et les mesures citées, cette note, le BACKLOG à jour.

## 1. Pourquoi (mesures)

- Recette v2t du 30/10 (vertical et lot v2) : 28 réécritures, dont **23 pour rien** (360 s sur 460 s de réécriture),
  2 sur une absence non tranchée (35 s), 2 par la lecture d'office seule (57 s), 1 vraie prise (8 s : l'insertion de
  l'ancien BTS SN donnée pour le BTS CIEL). Source : `_orientai-ref/seance-moteur-2026-11-02/etude-architecture/
  sorties/bilan_v.json`, tours du dossier `2026-10-30_recette_v2t`, relu le 02/11.
- Bancs v2s, v2t, v2u (382 tours) : **97 réécritures, 72 pour rien** (1 212 s), **4 vrais défauts** arrêtés (122 s), 11
  absences non tranchées, 8 tours réécrits par la lecture d'office seule (201 s). Source :
  `_orientai-ref/seance-moteur-2026-11-02/ETUDE-architecture.md`, section 6, et `sorties/bilan_v.txt`.
- Ce qu'il laisse passer : la paire chiffre-formation (« 31 % » pour 23 % en v2s, un minimum de fourchette à 52 % pour
  59 % en v2t, prototype B, `PROTOTYPES.md`).

Ce qui sera servi sans lui, sur ces bancs : dans les 72 tours, le premier brouillon, aussi juste que la réponse servie,
environ 17 s plus tôt ; dans 4 tours sur 382, un défaut (un chiffre faux, deux chiffres d'un autre périmètre, une
citation cassée) ; dans 11 tours, une affirmation d'absence non tranchée. C'est le prix accepté par la décision A.

## 2. Inventaire : ce qui agit aujourd'hui sur le texte (code de `origin/main` 4a71b4aa, v2t)

Configuration de la prod (`src/api/v2.py`, `fabrique_mistral`) : `connaissance`, `conversation`, `fil`, `metiers`,
`sources_par_lien`, `routeur_v2j` et `lecture_office` sont tous vrais. La branche C5 de la v2h (`metiers` sans
`sources_par_lien`) n'est pas servie.

### 2.1 Ce qui déclenche la réécriture (un appel de plus au cerveau, `pipeline.py:735-742`)

Le brouillon est contrôlé (`_controler`), puis réécrit si l'un de ces relevés est non vide :

| Déclencheur | Contrôle | Réécriture aujourd'hui | En observation |
|---|---|---|---|
| Chiffres non adossés | `verifier` (étape 3) | oui (`REECRITURE`) | noté, pas de réécriture |
| Libellés mal nommés (« dis-le national ») | `mal_nommes` (CONTRAT-etape4 6.1) | oui | noté |
| Absences (« pas en alternance ») sur recherche incomplète | `absences` + `motif_incomplet` (6.2) | oui | noté |
| C1 : citation `[[id]]` qu'aucun outil n'a rendue | `citations_invalides` | oui (`message_citations_v06`) | noté ; au rendu, le marqueur inconnu est effacé (`rendre_citations_v06`), la phrase reste sans source |
| C2 : nombre hors de la section citée | `nombres_hors_section` | **non** (`C2_REECRIT = False`) | inchangé : noté comme avant |
| C3 : faits non cités | `faits_non_cites` | non (trace) | inchangé |
| C4 : master nommé sans `suites` | `suites_non_adossees` | oui (`message_suites`) | noté |
| F2 : métier qu'aucun outil n'a rendu | `metiers_non_adosses_v06` | oui (`F06_REECRIT`) | noté |
| F7 : voie étendue à une autre discipline | `voie_v06` | oui (`F06_REECRIT`) | noté |
| F3, F4, F6, F8, absence métier, mention inconnue | `_f06` | non (`F06_TRACE`) | inchangé |
| B34 : compte approché sans source (« plus de 50 lycées ») | `comptes_non_adosses` | oui (`message_comptes`) | noté |
| N3 : lecture d'office (fiche désignée jamais lue) | `_lecture_office` | oui, **même seule** : le code lit la fiche et la joint à la réécriture | **éteinte** : la fiche n'est pas lue, les ids qu'elle aurait lus sont notés (section 4) |

### 2.2 Ce qui retire une phrase (`_nettoyer`, `pipeline.py:783-836`)

Après la réécriture, sur le second brouillon :

| Retrait | Source | En observation |
|---|---|---|
| Phrase ou ligne de tableau portant un chiffre non adossé | `retirer_phrases` | aucune phrase retirée ; celles qui l'auraient été (calculées sur le brouillon servi) sont notées |
| Phrase portant un libellé mal nommé | `phrases_portant` | idem |
| Phrase portant une citation C1 invalide | `phrases_a_retirer_procedure` | idem |
| Phrase portant un master C4 non adossé | `phrases_a_retirer_suites` | idem |
| Phrase portant un compte B34 non adossé | `comptes_non_adosses` | idem |
| Phrase qui commente une phrase retirée | `phrases_dependantes` (v0.5) | idem |
| Réponse vidée par les retraits | `REPONSE_VIDE` | sans objet (rien n'est retiré) |
| Absences | `RETIRER_ABSENCE = False` : jamais retirées | inchangé |
| F06 | `F06_RETIRE = ()` : rien | inchangé |

Le même nettoyage sert le secours de l'échéance quand un brouillon existe (`_secours`, « l'échéance pendant la
réécriture »). En observation, il n'y a plus de réécriture, donc plus d'appel au cerveau après le premier brouillon :
ce cas ne peut plus se produire (une échéance tombe avant tout brouillon, et le secours « fiches » ou « vide » est
inchangé).

### 2.3 Ce qui n'est pas le vérificateur, et ne change pas

- Le secours à l'échéance (`_secours`, lot C), la garde de rendu (`src/api/garde_rendu.py`, B174), la désignation
  (`_designer`, lot B), l'aide du routeur (`placer_aide`), le rendu des citations et des sources
  (`rendre_citations_v06`, `_source_onisep`, `fusionner_sources`), la relance d'une réponse vide, le plafond de 6
  recherches.
- La vérification finale (`_fin`) : elle tourne comme avant sur le texte servi, et les garanties (`garantie_adosses`,
  `garantie_citations`, `garantie_suites`, `garantie_metiers`) disent maintenant ce qu'elles mesurent sur un texte non
  réécrit. Elles seront plus souvent fausses : c'est la mesure, pas une panne.
- La table R2 (`_substituer_r2`) : propre à la v2h, inactive en v2t.

## 3. Le mode et son point d'entrée

**Un interrupteur, lu à un seul endroit.** `ORIENTIA_VERIFICATEUR` vaut `actif` (défaut) ou `observation`. Il est lu
une fois, au démarrage du service, par `src/api/mode_verificateur.py` (`choix()`), appelé par `demarrer()` dans
`src/api/v2.py`. Le mode est passé au pipeline (`Pipeline(verificateur=...)`) ; `src/v2` ne lit aucune variable. Une
valeur inconnue ne coupe pas le service : le mode actif sert, et `anomalie` le dit.

**Une décision, à un seul endroit.** Dans `Pipeline._cerveau` (`src/v2/pipeline.py`) :

```
brouillon -> _controler (tous les contrôles, comme avant)
          -> _consignes (ce que les contrôles demandent à la réécriture, et leurs noms : les motifs)
          -> _a_lire_d_office (les fiches que la lecture d'office lirait ; ne lit rien)
          -> en observation : _observer  -> le brouillon est servi, ce qui aurait été fait est noté
          -> en actif : _lire_d_office, réécriture, _nettoyer (le code d'avant, déplacé sans changement)
```

Le reste du pipeline ne connaît pas le mode. Le refactor du mode actif (méthodes extraites de `_cerveau` et
`_nettoyer` : `_consignes`, `_a_lire_d_office`, `_lire_d_office`, `_phrases_a_retirer`) ne change aucun comportement :
les tests du pipeline passent sans retouche (section 6), et le témoin sur brouillons réels (section 6) reproduit en
actif, à l'octet, le texte servi par la recette v2t.

**Ce que note la trace** (`trace["verificateur"]`), dans les deux modes : `mode`, `motifs` (noms des contrôles qui
demandent la réécriture : `chiffres_non_adosses`, `libelles`, `absences`, `citations`, `suites`, `F2_metier`,
`F7_voie`, `comptes`, `C5`, `lecture_office`), `reecriture` (faite en actif ; qui aurait été demandée en observation).
En observation, en plus : `consigne` (le message qui serait parti au modèle), `lecture_office` (ids des fiches que le
code aurait lues), `phrases_a_retirer` (les phrases que le nettoyage retirerait **du texte servi** ; en actif, le
nettoyage porte sur le second brouillon, qui n'existe plus ici).

**Falsification** (règle 9) : le levier `observation_agit` (`ORIENTIA_SABOTAGE_V2`, jamais posé en prod : `demarrer`
refuse de démarrer s'il est posé) rétablit l'action du vérificateur dans le mode observation. Le test du mode
(`tests/test_verificateur_observation.py`, `_observation_tient`) et le témoin sur brouillons réels rougissent alors.

## 4. La lecture d'office (N3) en observation : éteinte

Aujourd'hui, une fiche désignée par le brouillon et jamais lue est lue par le code, puis jointe à une demande de
réécriture ; seule, elle déclenche la réécriture (audit N3 : 15 réécritures sur 117 la contiennent ; étude, section 6 :
8 tours sur 382 réécrits par elle seule, 201 s ; recette v2t : 2 tours, 57 s). Elle n'agit qu'à travers la réécriture :
la garder, c'est garder une réécriture, contre la décision A. **Éteinte en observation** (proposée au point d'étape,
accord de Jarvis du 02/11), les ids qu'elle aurait lus notés dans la trace et comptés dans le journal.

**Ce qu'on perd.** Sur ces tours, le texte servi n'a pas ce que seule la fiche en détail donne (coût, budget,
alternance, insertion) pour la formation désignée non lue. La fiche reste désignée, donc ouverte dans le panneau du front
avec ses données. C'était le motif du M5 (DIAGNOSTIC des fiches non trouvées, 13/10 : 3 tours sur 13 où des fiches
trouvées et désignées n'avaient jamais été lues). Le prototype A la rend sans objet (lecture avant la rédaction).

## 5. Ce que le journal enregistre

Une ligne par tour, sans la question ni la réponse (CONTRAT-interface-v2, section 6). Champ ajouté : `verificateur`
(`resume_verificateur`), `null` quand aucun brouillon n'a été contrôlé (court-circuit, échéance avant le brouillon) :

| Clé | Actif | Observation |
|---|---|---|
| `mode` | `actif` | `observation` |
| `reecriture` | réécriture faite | réécriture qui aurait été demandée |
| `motifs` | contrôles qui l'ont demandée | contrôles qui l'auraient demandée |
| `retraits` | phrases retirées | phrases qui l'auraient été, comptées sur le texte servi |
| `lecture_office` | fiches lues par le code | fiches qu'il aurait lues |
| `citation_invalide_servie` | citations `[[id]]` qu'aucun outil n'a rendues, restées dans le texte servi (relevé C1 de la vérification finale) | idem |

`citation_invalide_servie` est comptée à part à la demande de Jarvis (point d'étape du 02/11) : c'est la protection la
plus sérieuse que l'observation abandonne. Le rendu efface le marqueur inconnu ; la phrase part sans source.
`docs/verificateur/releve_journaux.py` agrège ces champs sur une sortie de `railway logs --json` (par mode : tours, tours
qui auraient été réécrits, phrases, fiches, citations invalides servies, motifs, latence médiane).

`/health` : bloc `v2.verificateur` (`mode`, `demande`, `anomalie`), ajouté après `cerveau` (l'ordre des clés que
cherchent les moniteurs externes est gardé). Le canary (`scripts/prod/canary_health.py`) accepte les deux modes de
`verificateurs_permis` (`docs/prod/empreintes_attendues.json`) et rougit sur un bloc absent, un mode hors liste ou une
anomalie.

## 5 bis. Ce que l'élève voit, et ce qui lit les garanties

Trouvé par Jarvis à la relecture de la PR #307. Aujourd'hui, le badge du site s'appuie sur une garantie : aucun chiffre non
adossé n'est servi. **En observation, cette garantie tombe et le badge reste affiché.**

**Le code.** `badgeVerifie` (OrientAI_Platform origin/main 40551f0, `src/lib/clairiere/reponse.ts:151`) rend « Vérifié sur
N fiches » dès que `verification.fiches` vaut au moins 1 ; `panneauVerifie` rend « N chiffres de cette réponse retrouvés dans
les données officielles ». `forme.verification` (`src/api/forme.py:204`) compte `chiffres_verifies` et `fiches` sur les
chiffres adossés et les fiches désignées. Rien ne lit `non_adosses` : un chiffre non adossé n'enlève rien au badge, et il
n'est compté nulle part à l'écran.

**La mesure** (`temoin/temoin_badge.py`, puis le vrai code du site, `temoin/badge.txt`), sur les 3 tours du témoin :

| Tour | Mode | `garantie_adosses` | Non adossé servi | `chiffres_verifies` | Badge |
|---|---|---|---|---|---|
| V-INF-16 | actif | vrai | aucun | 22 | Vérifié sur 10 fiches |
| V-INF-16 | observation | **faux** | **2 781 €** | 21 | **Vérifié sur 10 fiches** |
| V-INF-09 | actif | vrai | aucun | 2 | Vérifié sur 1 fiche |
| V-INF-09 | observation | vrai | aucun | 4 | Vérifié sur 1 fiche |
| V-INF-15 | actif | vrai | aucun | 23 | Vérifié sur 5 fiches |
| V-INF-15 | observation | vrai | aucun | 13 | Vérifié sur 5 fiches |

Lecture :
- « 21 chiffres retrouvés » reste exact : le compte ne porte que sur les chiffres adossés. Le 22e n'est simplement pas dit.
  C'est le badge qui promet plus que le compte.
- Le 2 781 € de V-INF-16 est **juste** : la fiche le publie, dans une phrase de la source (`de 1486 à 2781 euros par an`,
  sortie de `lire_fiche` de la recette). C'est une fausse alerte, que le mode actif faisait réécrire. Ce rejeu ne montre
  donc pas un chiffre FAUX sous le badge. Qu'un chiffre faux y serait aussi est établi par le code, pas par ce rejeu.
- Ordre de grandeur : 19 des 111 premiers brouillons contrôlés de la recette v2t (17 %) portaient au moins un chiffre non
  adossé, donc seraient servis sous ce badge. La plupart sont de fausses alertes (étude, section 6 : sur 131 chiffres
  signalés, 9 faux, et sur v2s, v2t, v2u, 4 tours sur 382 avec un vrai défaut).
- `verification.ouvrir` (`vf.absences` sur le texte servi) ouvre le panneau au départ quand une absence est affirmée :
  même code, sur le premier brouillon. V-INF-09 l'a dans les deux modes.

**Ce qui lit `garantie_adosses`, `garantie_citations`, `garanties` ou `verification_finale`** (`grep` sur `src`, `scripts`,
`.github`, et sur `src` du site, 02/11) :

| Lecteur | Ce qu'il en fait | En observation |
|---|---|---|
| Site, `src/` entier | aucune lecture de `garanties` ni de `garantie_*` | aucun effet visible |
| `done.garanties` (`src/api/v2.py`) | envoyé seulement avec l'en-tête de mesure `x-orientia-mesure-cout: 1`, jamais à un élève | gagne `verificateur` à côté, pour dire comment les lire |
| `forme.verification`, `clairiere.fiches_lues` | comptent les `adosses`, n'agissent pas | inchangé |
| Journal du tour | écrit les garanties | plus souvent fausses : c'est la mesure |
| Canary (`scripts/prod/canary_health.py`) | ne lit que `/health` | aucun effet |
| `scripts/prod/fumee_v2.py`, `verdict_tour` | **rougissait sur une garantie fausse** | **corrigé** : en observation, ce n'est plus un écart ; test `test_fumee_lit_les_garanties_selon_le_mode` |
| Témoins de prod, `verdict` du lanceur du 20/10 | **rougissait de même** | **corrigé dans le lanceur de la v2v** (`sans_garanties_en_observation`), les garanties restent écrites dans `tours.json` |
| `arret` des bancs | `V2.arret` s'arrête sur une garantie rouge, mais `V2I.arret`, hérité jusqu'à la v2v, ne le fait pas (`versions/v2i.py:51`) | aucun effet sur un banc v2v ; lu, non joué |
| `gate_g5.formations_chiffrees`, `export`, `artefacts` | lisent ou exigent la présence du champ | inchangé |

**Pas de changement du site dans cette PR** : la question du libellé est posée à Matteo par Jarvis.

## 6. Empreintes, version et recette

**Version v2v.** Le pipeline change, donc `src_v2_sha` change. Étiquette neuve plutôt que v2t (Jarvis, point d'étape du
02/11) : les bancs et les journaux comparent par version, et deux codes ne portent pas le même nom. v2v = v2t plus
l'interrupteur : base (2e86c1b31161 / 47892be34907), prompt v10 (8c50fd5d2442) et corpus (feb4fb4806ed) inchangés ;
`src_v2_sha` relevé sur `git archive` du commit de la PR (valeur dans `ATTENDU_V2V` et dans les empreintes attendues).
La v2t refuse de démarrer sur ce code (témoin `docs/verificateur/temoin/demarrage.txt`). Le mode ne change pas
l'étiquette : un même code, deux comportements, que `/health` et le journal distinguent.

**Ce qui est prouvé hors ligne, gratuitement** :
- suite de tests sans la base C, comme la CI, 02/11 sur le code final : **4 481 réussis, 843 sautés, 0 rouge**, dont le mode
  (`tests/test_verificateur_observation.py`) et l'interrupteur (`tests/api/test_mode_verificateur.py`), avec leurs
  falsifications ;
- 17 fichiers de tests qui passent par le pipeline et ne construisent pas de base, joués un par un avec la base v2t :
  **488 réussis, 2 sautés, 1 rouge** hors du lot (`test_preparation_du_juge_saute_les_bancs_sans_tache` :
  `data/processed/formations_etape_b2.json` manque à un worktree neuf, `juge.preparer` n'a aucun lien avec ce lot) ;
- témoin sur brouillons réels (`docs/verificateur/temoin/temoin_brouillons_reels.py`, sortie `sortie.json`) : 3 tours
  de la recette v2t (V-INF-16 chiffre non adossé, V-INF-09 absence, V-INF-15 lecture d'office seule), rejoués sans
  modèle sur la base v2t. En actif, le texte servi est celui de la recette, à l'octet. En observation : 2 appels au
  modèle au lieu de 3, aucune fiche lue par le code, le premier brouillon servi tel quel, aucune phrase retirée, les
  relevés du vérificateur égaux à ceux de la recette, notés dans la trace. Sous le levier `observation_agit`, le
  témoin rougit (code de sortie 1) ;
- témoin de démarrage, réseau coupé : v2v démarre en actif par défaut, en observation sur la variable, en actif avec
  anomalie sur une valeur inconnue ; la v2t est refusée.

**Rejeu payant ajouté par l'ordre 2026-11-02-1710** : les 15 tours passés à l'échéance, en observation et à 210 s, 3,0266 USD, lus côte à
côte (`results/demo/2026-11-02-v2v-rejeu-210/`). Il a trouvé un défaut de fond et une panne : voir `CONCEPTION-limite-tour.md`, section 6.

**Pourquoi pas de recette payante.** En observation, le texte servi est le premier brouillon : même prompt, mêmes
outils, même modèle, même code jusqu'au brouillon (le témoin le montre : relevés égaux sur la même entrée). Ces premiers
brouillons ont déjà été lus un par un sur 382 tours (étude, section 6) : 72 aussi justes que la réponse servie, 4 avec
un défaut, 11 avec une absence non tranchée. Une recette rejouerait ce qui est déjà mesuré. Ce qu'elle ajouterait : le
verdict du juge (D1a, D1b) sur des premiers brouillons. Estimation si Matteo le veut : le vertical et le lot v2 de la
recette v2t (120 tours) ont coûté 5,65 USD chez Mistral (`results/multiversion/2026-10-30_recette_v2t/budget.json`) ;
en observation, sans les réécritures, **environ 4,5 à 5,5 USD** (estimé, non mesuré : le poids exact des réécritures
dans le coût n'est pas relevé), plus le juge. Recommandation : ne pas la jouer ; lire les journaux de prod
(`releve_journaux.py`) après quelques jours.

**Témoins de prod** (payants, sur go) : 3 vraies questions après le déploiement, comme pour la v2t (0,36 USD le
30/10) ; plafond proposé 0,50 USD. Détail : `docs/verificateur/PROCEDURE-prod-v2v.md`.

## 7. Revenir en arrière

Sans code : `ORIENTIA_VERIFICATEUR=actif` (ou la variable retirée). Chez Railway, poser une variable déploie le dernier
commit de `main` (mesure du 28/09) : le même code, en mode actif, en un déploiement. Témoin : `/health`,
`v2.verificateur.mode` = `actif`. Retour complet à la v2t : revert du merge (la variable ne suffit pas : la v2t exige son
propre `src_v2_sha`). Procédure : `PROCEDURE-prod-v2v.md`, section 6.

## 8. Ce qui n'est pas établi

- **La suite entière avec la base n'a pas de résultat.** Lancée le 02/11 vers 15h25 sur 8,1 Go libres, elle n'a rendu
  aucune sortie : WSL a redémarré vers 15h40 (cause non établie, ce lancement en est la cause probable : ses tests de
  construction écrivent environ 11 Go). Non joués avec la base : `test_domaines`, `test_socle_debouches`, et les fichiers
  qui copient la base (`test_metiers`, `test_couverture_menage`) ; ils ne passent pas par ce qui change, ce qui n'est pas
  une mesure.
- Le temps gagné en prod : estimé par les bancs (environ 17 s par tour réécrit pour rien), pas mesuré sur la prod. Les
  journaux le diront (latence par mode).
- Les 11 absences non tranchées de l'étude : servies telles quelles, sans lecture qui dise si elles sont justes.
- Que la lecture d'office éteinte ne dégrade rien d'autre que les chiffres de la fiche non lue : supposé, non mesuré.
- Le comportement du mode observation dans la configuration v2h (métiers sans `sources_par_lien`) : refusé par
  construction (le pipeline lève `ValueError`), la v2h n'étant plus servie.
