# Vague métiers (VM) : conception courte, avant toute construction

Ordre 2026-11-16-2350 (Jarvis), Claudette 1, rédigée dans la nuit du 16 au 17/11. Rien de construit, aucun appel
payant, rien en prod. Les chiffres viennent de `mesures/ecart.py` (lecture seule, rejouable), lancé sur la base servie
`2e86c1b31161` et le brut Onisep verrouillé du 15/09/2026 (`b4cf7f20c11a`, 1 124 fiches). Le détail métier par métier
est dans `mesures/ecart_detail.json`.

## 0. Ce que mesure l'écart, et ce qu'il corrige dans la carte v0

- La base a 707 nœuds métier, mais **seuls 561 ont un lien validé** et sont donc lus par Claire (vue `metier_lu`).
  Pour les 146 autres, aucun lien n'est validé : 342 liens ont été rejetés par Matteo (niveau du métier inférieur au
  diplôme), et 59 sont encore `propose` (17 diplômes, dont 4 lignes de `correspondance_for_lot4.csv`).
- Les **417 métiers absents** de la base se rangent ainsi (aucun n'a de formation minimale déjà reliée à un diplôme de
  la base) :

| Cause | Métiers | Exemples |
|---|---|---|
| L'Onisep ne cite aucune formation minimale | 134 | |
| Formation minimale hors du supérieur (CAP, bac pro) | 148 | |
| Formation du supérieur, mais sans clé fermée vers la base | 134 | médecine et pharmacie (17), concours de la fonction publique (15), écoles d'ingénieurs (14), écoles spécialisées (20), options de BTS (10), licences pro (5), STAPS et DEJEPS (environ 10) |
| Joignable par libellé exact à un diplôme existant | 1 | MET.713 |

- Le chiffre de 782 de la carte compte un métier dès qu'une action Onisep de sa formation se trouve, par UAI et par
  famille, dans un établissement de la base. Ce n'est pas une clé fermée (règle R1 du contrat métiers), et il recouvre
  les 146 métiers déjà en base sans lien validé. **Le gain réel en « je veux devenir X » relié à une formation est
  donc petit (quelques dizaines de métiers). Le gain large est ailleurs : savoir parler des 1 124 métiers, et des
  salaires.**
- Salaires : 889 fiches ont une section « Salaire du débutant », toujours en un seul paragraphe. Dans 804 d'entre
  elles, le texte contient un montant en euros, et 85 n'en contiennent pas (« Variable en fonction du lieu
  d'exercice »). 235 fiches n'ont pas de section. Longueur médiane : 38 caractères, maximum : 497 (MET.86 et MET.755
  citent une convention collective). 34 textes contiennent un retour à la ligne (MET.420 : trois fourchettes selon le
  type de restaurant).

## 1. Ce que VM livre pour le train 1

**L1. Salaire du débutant « selon l'Onisep » (répond à Q30).** C'est un fait par métier : l'indicateur
`salaire_debutant_onisep` (famille `contexte`), avec `valeur_texte` égale au paragraphe exact de la fiche (espaces
normalisés, retours à la ligne gardés), `statistique='texte'`, la source `onisep_ideo_fiches_metiers` et la date du brut.
Aucun `valeur_num`, aucun chiffre calculé, aucune moyenne. Le qualificatif fait partie du texte et ne se détache jamais
(« dans la fonction publique », « en tant que webmaster »). Les 889 fiches qui ont une section, rien pour les autres :
l'outil garde alors sa phrase « pas de chiffre ».

**L2. Les 1 124 métiers lisibles par leur nom.** On ajoute 417 nœuds métier, avec les faits déjà prévus par le contrat
(niveau d'accès, voie d'accès) plus le salaire. On ajoute aussi un fait texte `formations_min_citees_onisep` : les
libellés exacts des formations minimales de la fiche, chacune marquée comme présente ou absente des sources de Clairière.
**Aucun lien `accessible_avec` n'est créé par ce lot.** Claire peut alors répondre « je veux devenir boulanger » par
« selon l'Onisep, la formation minimale est un CAP, hors du supérieur ; ce n'est pas dans mes sources », au lieu de
« métier inconnu ».

**L3. Les nouvelles correspondances, formation Onisep vers diplôme de la base, pour le « devenir X » relié.** On passe
par le mécanisme existant : lignes de `correspondance_for_lot4.csv`, alias relus, mode `diplome` ou `options`. Elles
portent sur les métiers du tableau ci-dessus dont le diplôme existe en base sous un autre libellé : options de BTS,
licences pro, STAPS, DEJEPS, MET.713. Chaque ligne naît `propose` (règle R4). Je les relis une par une, puis je les
groupe pour Matteo comme aux lots du 27/10 (« ok pour tes recos »). Je mesure le nombre de lignes et de métiers gagnés
avant de te l'envoyer ; estimation : 20 à 30 métiers (supposé, à mesurer).

**L4. Les 59 liens `propose` déjà en base.** Ils entrent dans le même paquet de relecture, puisque ce sont les mêmes
lignes à valider.

## 2. Ce que VM ne fait pas, et pourquoi

- **Aucun lien métier vers une formation précise par ROME, RNCP ou UAI.** Mesure : sur 413 codes ROME v3, 109 sont
  partagés par au moins 3 métiers, jusqu'à 38 (H1206). Ce n'est pas une clé au grain du métier. Les liens `rncp_vise`
  (617, `propose`) restent lus par la seule page de revue. Le rapprochement par UAI et famille n'identifie pas une
  formation. La formation précise s'atteint déjà par le diplôme : le lien `releve_de` passe par des codes exacts, et
  l'outil rend déjà « N formations de cette mention dans ma base ». Pour lister ces formations, Claire appelle
  `chercher_formations`. Le test d'accès vérifie que cet enchaînement fonctionne.
- **Médecine, pharmacie, maïeutique (17 métiers)** : leur voie est PASS ou LAS, puis les études, puis le diplôme
  d'État. C'est une chaîne d'étapes sourcées, comme pour le professorat (contrat, section 5), avec un texte officiel à
  lire en entier. Hors train 1, au backlog (B447).
- **Concours de la fonction publique et écoles** : ils sont couverts par L2 (formation citée, absente des sources),
  sans lien.
- **Avenir DARES** : la licence n'est pas établie. La seule trace est une docstring de `src/collect/dares_metiers_2030.py`
  qui annonce « Etalab 2.0 », sans relevé. Aucun brut DARES n'est verrouillé dans `data/raw` (un JSON traité seulement,
  `data/processed/dares_metiers_2030.json`, règle R6). Le grain est la famille professionnelle (FAP), pas le métier.
  Traité à part, au backlog (B448), sans rien bloquer.
- **Brut Onisep du 06/11 (1 138 fiches)** : il n'est pas en local. Je reste sur le brut verrouillé du 15/09, auquel
  renvoient toutes les lignes déjà relues. L'écart avec le 06/11 (14 fiches, salaires modifiés) se mesure à part
  (B449) ; à rejouer avec le catalogue 2027.

## 3. Garde-fous contre l'erreur (chacun avec son levier `ORIENTIA_SABOTAGE_SOCLE`, rougi avant d'être déclaré vert)

| Contrôle bloquant | Ce qu'il exige | Leviers |
|---|---|---|
| T-METIER-SALAIRE-EXACT | Chaque fait de salaire est **égal** (pas seulement contenu) au paragraphe de sa fiche dans le brut verrouillé | `salaire_chiffre_altere` (un chiffre changé), `salaire_autre_fiche` (texte d'une fiche voisine), `salaire_coupe` (qualificatif perdu) |
| T-METIER-SALAIRE-COMPTE | Le nombre de faits de salaire est égal au nombre de fiches qui ont une section (889 sur ce brut) ; une preuve sur zéro élément échoue | `salaire_perdu` |
| T-METIER-SANS-CALCUL | Aucun `valeur_num` et aucune autre statistique que `texte` sur un fait de salaire ou de formation citée | `salaire_numerique` |
| T-METIER-INDICATEURS | La liste fermée des indicateurs d'un nœud métier (remplace T-METIER-SANS-SALAIRE, R3 levée par l'ordre pour ce seul texte attribué) | `metier_salaire` repris : un indicateur de salaire hors liste |
| T-METIER-CITEES | Chaque formation citée est une formation minimale de la fiche ; la marque « présente » n'est posée que si la FOR est sur un diplôme de la base | `citee_inventee`, `citee_presente_a_tort` |
| T-METIER-RELU (existant) | Aucun lien neuf sans ligne relue | `metier_sans_relecture` (existant) |
| Témoin « ajouts seuls » | Comparaison table par table : base VM contre base V2 (`cd12b036`), puis base VM contre base servie. Aucune ligne existante modifiée ni retirée | rejoué sur une base sabotée par `salaire_ecrase_niveau`, qui doit rougir |

## 4. Moteur (annoncé : `src_v2_sha` change, s'ajoute à la v2x de Claudette 2, déploiement avec le train 1 seulement)

- `metiers` : rend le salaire sous la forme « Selon l'Onisep (fiche métier, données du 15/09/2026), salaire du débutant :
  « ... » », avec le lien de la fiche. Il garde sa phrase « pas de chiffre » quand la fiche n'en a pas.
- La table des noms couvre tous les nœuds métier, pas seulement ceux qui ont un lien validé (aujourd'hui elle lit
  `metier_lu`). Les 417 nouveaux métiers sont donc trouvés par leur nom, et l'outil rend leurs formations citées avec la
  mention présente ou absente.
- Contrôle C5 du vérificateur : un montant en euros dans la portée d'un métier doit figurer dans le texte de salaire que
  l'outil a rendu pour ce métier, et « Onisep » doit être cité. Sinon, la phrase est réécrite puis retirée, comme pour
  l'attribution aujourd'hui. Levier `c5_salaire_aveugle`.
- Aucune retouche de prompt : c'est la donnée et le mécanisme qui portent la formulation.

## 5. Ordre de travail et preuves avant la construction en grand

1. **Échantillon relu à la main (graine 20261117)** : 40 textes de salaire tirés au hasard, stratifiés (avec montant,
   sans montant, avec retour à la ligne, longs), comparés au brut. 10 d'entre eux sont aussi comparés à la page
   onisep.fr en ligne, pour mesurer la dérive depuis le 15/09. Le même tirage couvre les formations citées de 20
   nouveaux métiers. Tout est écrit dans `docs/metiers/vm/relecture/`.
2. **Test d'accès, gratuit, avant le code du moteur** : tableau de 30 métiers (15 nouveaux, 15 existants) croisés avec
   cinq formulations (nom complet, synonyme, « combien gagne un X », « c'est quoi X », « je veux devenir X ») sur l'outil
   `metiers`, et l'enchaînement vers `chercher_formations` pour les métiers reliés. Une case rouge bloque.
3. Construction dans mon worktree (voir 7), contrôles, leviers, témoin, suite complète du moteur.
4. Éclaireur : 5 questions (Q29, Q30 et 3 neuves), environ 0,75 USD, plafond de 1 USD (plan, section 4). **Annoncé, sur
   ton go.**
5. Famille « métiers » dans la page de revue des 20 fiches du train (plan, section 2 bis).

## 6. Choix produit (à toi de voir s'ils montent à Matteo)

- **C1. Formulation du salaire** : la citation exacte entre guillemets, « selon l'Onisep », avec la date des données,
  même pour les textes sans montant (« Variable... »). Reco : oui.
- **C2. Métiers sans formation dans nos sources** : Claire dit ce que l'Onisep cite (CAP, concours, école) et précise
  que ce n'est pas dans ses sources. Reco : oui. C'est ce qui évite le « métier inconnu » sur un métier dont l'Onisep a
  une fiche.
- **C3. Avenir du métier (Q29) sans la DARES** : chaque fiche a une section « Intégrer le marché du travail » (sous-titre
  et paragraphe, par exemple « De forts besoins »). On pourrait la rendre au même titre que le salaire : citation exacte,
  « selon l'Onisep », non datée par la source. Reco : oui, sous le même contrôle d'exactitude, si Matteo accepte un texte
  qualitatif non daté. Sinon, Q29 reste refusée jusqu'à la DARES. Longueur et forme à mesurer avant.

## 7. Git, verrou, disque

- **Annonce (règle 14)** : je compte créer le worktree `~/projets/OrientIA-wt-metiers`, branche `feat/vague-metiers`
  partie de `cd12b036`. Je ne touche jamais à la branche de Claudette 2, je fais des commits étroits, et j'annonce tout
  rebase si la branche V2 avance.
- Verrou `/tmp/clairiere-lourd.lock` au premier plan, `garde.sh`, `timeout -s KILL 590` sur python.
- **Disque : C: est à 11 Go libres (mesure du 16/11, 23h55), un Go au-dessus du seuil d'arrêt.** Une construction en
  écrit environ 1. Je ne peux pas construire deux fois sans libérer de la place, et je ne supprime rien qui ne
  m'appartient pas. Il faut un arbitrage avant la construction (bases à blanc de Claudette 2, autres déchets à
  identifier par leur propriétaire).
- Backlog : B447 (MMOPK en étapes), B448 (DARES : licence et grain), B449 (brut du 06/11). Mesure : `git grep` sur les
  fichiers de backlog de toutes les branches distantes ; B440 à B446 sont pris, rien au-delà.

## 8. Décisions et amendements (16 et 17/11, avant et pendant la construction)

- **Choix tranchés par Jarvis** (16/11, délégation de Matteo 15558, signalés à Matteo au point du matin, renversables) :
  C1, C2 et C3 oui. C3 seulement pour un métier demandé par son nom ; les chiffres datés de la section restent dans la
  citation, jamais extraits en fait.
- **Libellé « hors du supérieur » retiré** (avant tout code) : faux pour 58 métiers (DEUST, diplômes d'État du social,
  DES de médecine absents du fichier des actions ne sont pas « hors du supérieur »). Formulation retenue : « formations
  minimales citées par l'Onisep que je n'ai pas reliées à mes fiches de formation ». Une formation reliée à ce métier
  par un lien de n'importe quel statut n'est jamais rendue par ce bloc : les liens rejetés par Matteo ne sont pas
  réexposés (contrôle T-METIER-REJET-CACHE, demandé par Jarvis).
- **4 textes de salaire exclus** (décision de Jarvis) et 10 gardés après relecture entière :
  `data/reference/metiers/salaires_relus.csv`. Le détecteur `metiers_vm.suspect` désigne 14 textes sur 889 ; un texte
  désigné sans ligne relue fait rougir la construction (T-METIER-SALAIRE-RELU), pour attraper les suivants au brut du
  06/11.
- **Deux lecteurs du brut** : la construction lit par motifs, les contrôles par `html.parser`. Premier essai : 47
  désaccords, tous des fautes du premier lecteur (retours à la ligne du fichier lus comme des retours du texte ;
  paragraphes avant le premier sous-titre perdus sur MET.88). Règle écrite dans `metiers_vm._propre` ; 0 désaccord sur
  les 1 124 fiches ensuite.
- **« Non reliée » se lit sur les liens, pas sur les diplômes** : première construction refusée par T-METIER-CITEES
  sur 200 métiers, parce que les 122 licences pro de la vague 2 portent leur FOR mais sont construites après les
  métiers. Une FOR est désormais reliée à un métier si un lien `accessible_avec` l'y relie (B451 : relier les `dn:lp`).
- **Le lexique de C5 reste borné aux métiers reliés** (B450). Un métier sans lien garde la phrase « n'est relié à
  aucune formation dans les sources de Clairière » (P2, B225) avant ses textes de fiche, et son `meta` compte zéro
  métier rendu, comme en prod.

## 9. Résultats (17/11)

| Mesure | Résultat | Trace |
|---|---|---|
| Construction VM (`--corpus` témoin de la branche) | refusée par T-DERIVE seul (geste du train) ; 5 min 52 s, pic 2,98 Go | `_orientai-ref/vague-metiers-2026-11-17/base_vm2/` |
| Référence au commit `cd12b036` (export `git archive`) | refusée par T-DERIVE seul ; 5 min 49 s | `base_ref_cd12/` |
| Témoin « ajouts seuls » (`docs/v2/mesures/diff_bases.py`, référence contre VM) | 0 ligne retirée ou modifiée hors `meta` ; ajoutés : 417 nœuds, 1 113 identifiants, 3 698 faits, 3 indicateurs ; `meta` : empreintes des deux fichiers de référence touchés, comptes métiers, mêmes alarmes et même faute (T-DERIVE) | ce rapport |
| Faits | 885 salaires (889 moins 4 exclus), 852 textes marché, 929 listes de formations non reliées, 1 124 métiers | requête sur la base |
| Leviers (11 neufs et `metier_salaire`) | tous rougissent leur cible, base verte avant | `mesures/leviers.py` (copie en mémoire) |
| Échantillon relu (graine 20261117) | 40 extractions de salaire sur 40 exactes ; constats : 4 textes incohérents, 58 libellés « hors du supérieur » faux | `relecture/echantillon_20261117.md` |
| Test d'accès (30 métiers, 4 formes de nom) | 0 case rouge ; 1 synonyme partagé (« marin-pêcheur ») rend la liste des fiches, comme voulu | `mesures/test_acces.py` |

## 10. Contrainte de train (à reporter dans le plan du train 1 et la procédure)

**La base VM et le moteur VM partent ensemble, ou pas du tout.** Le moteur actuel lit `fait_metier_lu` par une table
fermée d'indicateurs (`metiers._faits_enr`). Mesure du 17/11 : le moteur de `cd12b036` sur la base VM lève
`KeyError: 'marche_travail_onisep'` à `metiers(metier="infirmier")`. Inversement, le moteur VM sur la base servie
`2e86c1b31161` rend la sortie d'avant, sans erreur (infirmier : « pas de chiffre officiel de salaire » ; boulanger :
« n'est relié à aucune formation »). `src_v2_sha` change
(`src/v2/metiers.py`, `src/v2/verificateur.py`), en plus de la v2x de Claudette 2.

## 11. L3 : licences pro de la vague 2 vers métiers (17/11, nuit)

- Mesure à sec : 345 liens candidats, tous depuis les noeuds `dn:lp` de la vague 2 (115 sur 122 en servent), vers 200
  métiers dont 37 sans aucun chemin relié aujourd'hui. Clé : 111 des 122 licences pro ont le libellé exact de leur FOR
  dans Idéo-Actions ; les 11 autres viennent du brut des fiches formations (vague 2, relu 30 sur 30 par Claudette 2).
- Construits nés `propose`, invisibles (`Metiers.licences_pro`, après la vague 2 dans `base_etape_c`), décision de
  Jarvis : le train ne dépend pas de la relecture. T-METIER-EXACT relit leur jointure (levier `metier_lp_autre_for`).
- Une formation au lien `propose` reste citée comme « non reliée » ; seuls les liens validés ou rejetés l'en retirent
  (sinon les liens L3 l'auraient retirée des deux blocs). T-METIER-REJET-CACHE porte sur validé et rejeté.
- Base avec L3 (`base_vm3`) : refusée par T-DERIVE seul (6 min 01 s, pic 2,97 Go) ; témoin « ajouts seuls » contre
  `cd12b036` : 0 ligne retirée ou modifiée hors `meta`, ajoutés 417 noeuds, 1 113 identifiants, 3 700 faits, 345 liens
  (`propose`), 3 indicateurs ; 26 leviers rougis, base verte avant.
- Choix laissé à Matteo (Jarvis, R4) : règle « licence pro vers métier de niveau d'accès inférieur à bac+2 : rejeté »,
  mesurée sur ses décisions passées (rejetés : 318 sur 342 vers un métier inférieur à bac+2 ; validés : 43 sur 1 820),
  plus un tirage de 20 liens ; ou relecture complète après le train. Paquet : `relecture/PAQUET-relecture-matteo.md`,
  produit par `mesures/paquet_relecture.py` (graine 20261117), avec les 59 liens encore `propose` des lots d'octobre.

## 12. Suite complète du moteur (17/11, nuit), base VM avec L3, code b3c7b172 puis 4c2c8f82

Jouée par tranches sous verrou et `garde.sh` (plafond 570 s par tranche), sur la base `base_vm3` (fichier
`0397e8be8489`) liée en lecture seule. Comptes relevés sur la sortie de chaque tranche :

| Tranche | Verts | Échecs |
|---|---|---|
| 00 | 1 100 | 1 (empreinte de base) |
| 01 | 739 | 0 |
| 02a | 437 | 3 (2 vague 2 ; 1 corrigé chez moi, puis vert) |
| 02b | 743 | 0 |
| 03 | 1 147 | 5 (2 vague 2 ; 3 corrigés chez moi, puis verts) |
| 04 | 838 | 0 |
| 05a | 757 | 1 (T-DERIVE) |
| 05c | 119 | 1 (vague 2) |
| 05d (`test_v2_lotC.py` seul, plafond 3 000 s) | 22 | 0 (29 min 31 s, B453) |
| 05e (254 premiers) et 05f (89 restants) | 253 + 89 | 1 (vague 2) |
| Rejeu après correctifs (92 fichiers qui lisent les outils) | 2 242 | 3 (vague 2) |

**8 échecs restants, tous attendus au train côté vague 2** : `test_vraie_base_acceptee` (empreinte de base),
`test_fiche_cite_le_compte_de_la_base_servie` et `test_compte_de_la_fiche_sur_la_base_servie` (34 898 formations contre
33 631), `test_c5_levier_types_figes` (« autre » 2 712 contre 1 626), `test_g7_aucun_nombre_lu_dans_un_marqueur_sur_toute_la_base`
(34 944 contre 33 677), `test_ex_aequo_caches_signales_et_options_montrees` (1 016 contre 974),
`test_masters_valides_gardent_t_domaine` et `test_socle_debouches::test_base_propre_verte` (T-DERIVE). **A/B** : les
8 échouent à l'identique sur la base de référence construite sur git archive de `cd12b036` (même code, autre base),
donc sans la vague métiers.

Défauts trouvés par la suite et corrigés chez moi : la phrase « Métiers reliés dont le nom contient ces mots » listait
des métiers sans lien (table élargie) ; `millesime` absent sous le levier `metiers_sans_valeurs` ; le compte des
identifiants d'enregistrement (10 018, mesuré : 0 retiré, 0 changé).

## 13. Décision de Matteo 15603 sur L3 (17/11 au matin)

- Règle adoptée, tirage de 20 relu (« je ne vois rien d'absurde ») : `data/reference/metiers/regle_licences_pro.csv`
  (R1, listes fermées de niveaux). 279 liens validés, 66 rejetés, relecteur Matteo, motif
  `regle_licences_pro.csv:R1 (décideur Matteo 15603 ...)`. Les 59 liens d'octobre restent `propose` (non tranchés).
- Contrôle T-METIER-L3, indépendant de `statut_lien_mention` ; leviers `metier_lp_regle_inversee`,
  `metier_lp_propose_reste`. Moteur : « des licences professionnelles » dans `LIBELLES_RELIES` (garde de
  `phrase_relies`) ; src_v2_sha 7d95dc9aee18 (git archive de ff2a645f).
- Base `base_vm4` (5 min 42 s), refusée par T-DERIVE seul. Témoin contre `base_vm3` (elle-même « ajouts seuls » contre
  `cd12b036`, choix accepté par Jarvis) : 345 liens L3 changés (statut, relecteur, date, motif ; même clé), 200 listes
  de formations non reliées (171 raccourcies, 29 vides retirées ; les formations sorties sont exactement les 345 FOR
  des liens décidés, aucune entrée), `meta` ; rien d'autre. 28 leviers rougis, base verte avant. Tests métiers : 121
  verts sur 122 avant le report d'empreinte, puis verts.
- Défaut trouvé avant la construction : un « ; » dans le texte de la règle décalait les colonnes du CSV sans erreur
  (simulation : 345 propose au lieu de 279/66) ; garde de largeur ajoutée aux tables de la vague.

## 14. B451 : licences pro invisibles par le diplôme (17/11, relevé sur feat/train-1)

- Mesuré sur `base_vm4` : `metier_lu` projetait bien les 279 liens (entrée par le métier juste) ; mais les 1 086 liens
  `releve_de` fiche licence pro vers `dn:lp` (vague 2, `graphe_poursuites_onisep.py`) n'avaient pas de source, et
  `lien_lu` (jointure sur `source`) les écartait sans erreur : `metiers(id=<fiche LP>)` rendait « Pas de métiers », le
  compte côté métier « 0 formation ». L'outil ne lisait pas non plus « licence pro mention X ».
- Pourquoi mes preuves ne l'ont pas vu : le témoin « ajouts seuls » compare des tables, pas ce que les vues projettent ;
  le test d'accès ne jouait que l'entrée par le métier, celle que j'avais construite, pas les entrées que la décision
  de Matteo ouvrait (fiche et mention de licence pro).
- Correctifs : source SISE sur ces liens ; contrôle T-VUE-PROJECTION (table contre vues, pour chaque nature lue ;
  1 086 fautes sur la base fautive, rien d'autre) ; lecture de « licence pro » ; compte et libellé côté métier justes ;
  phrase de salaire vraie en mode liste (C6) ; libellé exact des diplômes du lot L4 (B456, défaut de prod trouvé par
  le test de toutes les entrées). src_v2_sha 5efb98b79aaa.
- Témoin `vm4` (reconstruite sur git archive de 42a33c37, après une suppression prématurée de ma part) -> `vm5` : seule
  `source_id` des 1 086 liens change, et `meta`. 29 leviers rougis, base verte avant. Test d'accès de toutes les
  entrées : 16 types x 2 entrées, 0 rouge.
- Ouvert, à l'assemblage du train 1 (B457) : les 1 086 fiches licence pro, désormais reliées, ne sont atteintes par
  aucun type filtrable de `chercher_formations` (C6 rouge, masqué jusqu'ici par le défaut de source).
