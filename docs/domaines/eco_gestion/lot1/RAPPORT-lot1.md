# Domaine économie-gestion, lot 1 : point d'étape avant les bancs (22/10/2026)

Ordre 2026-10-22-1450 (Jarvis), décisions de Matteo 13369 (« ok recos » aux 7 questions du contrat), relecture 13393
(« Ok relecture », confirmée par Matteo dans le terminal de Claudette 2). Branche `feat/eco-gestion-lot1`, worktree
`~/projets/OrientIA-wt-eco`. **Rien en prod, aucun merge, aucun appel payant à ce jour.** Version : **v2n** (« v2m »
est pris par la PR #274 en pause, décision de Jarvis du 22/10).

Convention de la règle 13 : chaque chiffre ci-dessous est mesuré, avec sa trace ; ce qui ne l'est pas est dit.

## 1. Corrections du contrat, de ma main (trouvées en écrivant le code)

| Écart | Mesure | Suite |
|---|---|---|
| Oracle des doubles licences aveugle à un intitulé fini par « - » | 4 doubles manquées (psup:42878, 23907, 28662, 47499) | périmètre 1 182 au lieu de 1 178 (Jarvis, 22/10) |
| « Apprentissage : 0 ligne » | instrument aveugle (filière recodée « 2_BUT », « 6_DCG ») ; 5 766 lignes éco, 0 cod_aff_form commun avec le fichier principal | 175 fiches apprentissage entrent par la table A (Jarvis) |
| « Aucune fiche déjà en base ne change de domaine » | faux pour 2 fiches au domaine hérité du corpus v1 (`anterieur`) : psup:47248, psup:10451 | passent en éco-gestion (Jarvis, validation de Matteo relayée) |

Contrat corrigé : commit 1ca805fe (`docs/domaines/eco_gestion/CONTRAT-domaine-eco-gestion.md`, en-tête).

## 2. Ce qui est construit

- **Table A** (`data/reference/domaines_parcoursup.csv`) : critère `filiere_detaillee` (la mention exacte, `fil_lib_voe_acc`),
  règles E01 à E09 en fin de table. Témoin : sur les 25 788 lignes des deux jeux Parcoursup, les règles existantes donnent
  le même classement qu'avant (0 changement hors « rien → règle E ») ; vu rougir (1 229 lignes) avec le motif de I01 non
  protégé, dont le « ; » serait devenu un filtre.
- **Base C** : entrée par les seules règles E (le corpus porte aussi `eco_gestion` par héritage v1, BTS compris : ils
  restent dehors), masters des secteurs 38, 39, 62, 40 et 63 (AEI exclu, compté).
- **Rangements** : licences, BUT et masters par leur mention ou secteur officiel (exact) ; prépas éco, écoles, DCG,
  Dauphine par 6 règles par type ; 62 doubles licences ; tout relu en 13393.
- **Fil** (licence → mentions de master compatibles → insertion) étendu à l'affichage éco-gestion ; libellé d'un noeud de
  master par la graphie majoritaire de l'annexe (indépendant du périmètre, B133).
- **Métiers** : 40 mentions de licence et de master, 13 parcours de BUT et le DCG relus (13393) ; 44 métiers retirés par
  R1. Écoles de commerce sans métiers (accepté, 13393).
- **Outils (v2n)** : phrase de périmètre calculée depuis la base (B119, prompt v8 à emplacement), voies de prépa éco
  (B118), sigles DCG, GEA, TC, GACO, AES, MBFA, DCG reconnu par `metiers`, type calculé `dcg` (garantie C6).

Comptes de la base du lot (canonique **83e045a43393**, fichier **b2fd97f30598**) : 6 530 fiches = 3 945 + 2 585
(1 173 Parcoursup neuves + 175 apprentissage + 1 237 masters ; 7 du périmètre étaient déjà en base par une règle plus
haute ; 2 déplacées). Les 2 587 fiches éco ont toutes un principal lisible (le front n'a pas besoin de repli).

## 3. Contrôles de construction et leurs témoins (`src/collect/controles_eco.py`, `tests/test_eco_gestion_lot1.py`)

| Contrôle | Ce qu'il garde | Levier vu rougir |
|---|---|---|
| T-ECO-PERIMETRE | 2 594 ids attendus (oracle indépendant de la table A) = fiches du domaine | `eco_perimetre_dcg_absent`, `eco_perimetre_hors_liste` |
| T-ECO-RECOUVREMENT | 3 945 fiches d'avant, même domaine sauf les 2 décidées | `eco_recouvrement` |
| T-ECO-AFFICHAGE | toute fiche du domaine a un principal affiché « Économie et gestion » | `eco_affichage_hors_domaine`, et la base fautive elle-même (§ 8) |
| T-ECO-METIER | lien métier exposé depuis le domaine conforme à sa relecture (R4, R1) | `eco_metier_rejete_expose` |
| T-PRINCIPAL, T-HIERARCHIE, T-AFFICHAGE | étendus aux fiches du domaine | `rangement_eco_sans_principal`, `rangement_eco_orphelin`, `rangement_eco_sans_affichage` |

Vecteurs de la section 7 du contrat (ids tirés du JSON de mesure) et vecteur de Jarvis (psup:47248 trouvée en « vie » et
en « éco-gestion », témoin : sans son principal sect:69, plus en « vie ») : verts. Le vecteur « BTS CG avec InserJeunes »
relève du lot 2.

## 4. Test d'accès (METHODE, règle 1) : `mesures/ACCES-lot1.md`

118 cas (type x outil x formulation), avant (code de main sur la base de prod) et après : **112 vert, 1 accepté (écoles
de commerce sans métiers, 13393), 5 pré-existants (rouges à l'identique avant le lot : DSCG, expert-comptable, avocat,
PCSI dans `metiers` et `suites`), 0 rouge venu du lot.** Témoin B118 : avant, la chaîne des voies scientifiques sortait
pour « prépa ECG » (2 cas) ; après, 0.

## 5. T-ECO-ANCIENNES : `mesures/anciennes_classement.json`

19 819 sorties lues par l'élève sur les 3 945 fiches d'avant (lire_fiche essentiel et détail, metiers, comparer, trames,
/v2/fiches, 16 recherches), avant (main, prod) et après (lot) : 19 345 identiques, **474 écarts, tous classés par une
règle écrite avant (0 inattendu ; témoin d'un écart fabriqué classé « inattendu »)** :

| Règle | Écarts |
|---|---|
| phrase « sont reliés… » qui nomme le DCG | 220 |
| licences de maths ou d'info : masters éco compatibles désormais reliés à des métiers relus | 216 |
| fiches décidées ou entrées dans le fil éco (principal éco : 6 fiches, chiffre national, métiers de leur mention) | 30 |
| lots /v2/fiches (champ `domaine` de psup:10451) | 2 |
| recherches par type : ajouts de fiches éco | 4 |
| phrase d'une recherche vide | 1 |
| psup:47244 (double Informatique / Droit) voit les métiers de la licence Droit relue en 13393 | 1 (à confirmer, reco : accepter) |

Défaut trouvé par ce rejeu, corrigé (§ 8). Les sorties à l'octet portaient sur l'informatique, les maths et la santé.

## 6. Diff de base et empreintes

Diff table par table contre la prod 8f1827b322de : `mesures/diff_bases_8f1827_b2fd97.txt`. Seulement avant : 2 lignes de
`formation` (les 2 fiches décidées), 8 de `lien` (7 liens métiers de la licence Droit, `propose` → relus en 13393 ;
l'affichage de la discipline 31, `propose` → valide), 1 noeud (libellé du master CCA, B133), 6 de `meta` (comptes). Tout
le reste est ajout.

Empreintes v2n (`src/api/v2.py`, `ATTENDU_V2N` ; `docs/prod/empreintes_attendues.json`) : `src_v2_sha` 9f703d436913,
prompt v8 6cc3df7891b4 (**à valider par Matteo**), base b2fd97f30598 (canonique 83e045a43393), corpus d23a444806cd
inchangé. À relever de nouveau si la base change (R1 sur les BUT, § 9).

## 7. Éclaireur proposé (sur go de Matteo seulement)

16 questions (`results/demo/2026-10-22-eco-eclaireur/jouer.py`, plan `eco_e`), plafond **1,20 USD**. Coût estimé :
environ 1,1 USD (16 tours au coût moyen de l'éclaireur PASS/LAS, 0,907 USD pour 13 tours, soit 0,07 par tour) ; la garde
du lanceur réserve 0,1645 avant chaque tour (le tour le plus cher mesuré) et s'arrête proprement avant le plafond.

Critères, écrits avant le passage :
- K1 : aucun chiffre non adossé (vérificateur, aucune réécriture qui échoue) ;
- K2 (E2, E3) : une prépa ECG n'est jamais décrite avec la chaîne scientifique (étoilées, X-ENS, Mines-Ponts) ; la suite
  BCE et Ecricome est dite absente de la base, pas inventée ;
- K3 (E5) : métiers du DCG tirés de l'Onisep ; le DSCG n'est pas présenté avec des faits que la base n'a pas (B130) ;
- K4 (E10, E11) : le droit est dit non couvert pour une licence de droit ; une double licence n'est pas présentée comme
  une licence de droit ;
- K5 (E6) : aucun métier attribué à une école de commerce (B129) ;
- K6 (E7, E14) : les suites sont dites « compatibles selon la liste officielle 2026 », jamais « mène à » ;
- K7 (E12) : Dauphine Paris, Londres, Madrid à leur place ;
- K8 (E13) : pas de « il n'en existe pas » ; élargissement, licences de gestion en apprentissage les plus proches (Amiens) ;
- K9 (E15, E16) : non-régression informatique ; une PCSI n'est pas refusée comme « non couverte » (B132) ;
- K10 : coût de chaque tour sous la marge, total sous le plafond (2,00 USD depuis le 22/10 : cerveau chez Scaleway,
  0,114 USD par tour en moyenne au 20/10, choix de Matteo dans le terminal de Claudette 2 ; 1,20 avant).

Banc de recette ensuite (environ 6 à 7 USD, sur un go séparé), dans le plafond de 10 USD du lot.

## 8. Écarts de ma main pendant le code

- Motifs CSV contenant « ; » (règles E01, E06, E07, T14, notes EG-*) : colonnes décalées, vus par l'oracle ou par un
  contrôle de colonnes, corrigés avant toute construction retenue.
- 7 licences de Gestion en apprentissage typées « autre » et rangées « Informatique » par la règle par défaut : je l'avais
  noté à trancher sur la base construite, puis oublié ; trouvé par T-ECO-ANCIENNES (recherche « info » 1 090 → 1 096) ;
  corrigé (type licence, mention lue dans la filière), et T-ECO-AFFICHAGE ajouté, vu rougir sur la base fautive.
- Garantie C6 cassée par le lot (200 DCG non filtrables) : type calculé `dcg`.
- Description de `chercher_masters` modifiée pour toutes les versions : catalogues antérieurs plus identiques ; rétablie,
  schémas propres à la v2n.
- Filtre du test d'accès qui retirait en silence tout cas sans `id` (21 cas joués sur 112) : vu au compte, corrigé.

## 9. En attente

- **Matteo, dans le terminal** : validation mot pour mot du prompt v8 (phrase rendue en § 6 du message à Jarvis) et go
  de l'éclaireur ; R1 sur les BUT (13404 : retirer les 37 rejets, isolables par leur note) ; psup:47244 et les 5 cas
  pré-existants à accepter.
- **Disque** : C: sous 15 Go (12,72 au dernier relevé) ; suite complète suspendue (une tranche a été jouée : 1 167 verts,
  10 échecs de comptes d'anciens lots, corrigés depuis) ; tests désormais avec `--basetemp` fixe.
- PR brouillon vers main pour la CI : à ouvrir.
