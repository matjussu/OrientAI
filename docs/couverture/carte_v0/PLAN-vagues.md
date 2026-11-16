# Plan chiffré des vagues (carte v0)

Ordre 2026-11-16-1135. Claudette 2, 16/11/2026. Les volumes sont **mesurés** (script cité) ; les durées et coûts sont
**supposés**, et chacun dit sur quel lot passé il s'appuie. Rien de ce plan n'est engagé : Matteo arbitre.

## 0. Repères mesurés qui servent d'étalon

| Repère | Mesure | Trace |
|---|---|---|
| Couverture totale, base de 6 530 à 33 547 fiches (L0 à L4) | ordre du 27/10 à 08h30, v2r en prod le 28/10 à 08h05, v2s le 29/10 à 17h39 : **2,5 jours** de calendrier, la chaîne d'import Parcoursup et MonMaster existant déjà | REPRISE, entrées du 27/10 au 29/10 |
| Recette d'un train de couverture (P2) | 5 bancs, 222 tours, 10,24 USD, plus un rejeu ciblé de 5,20 USD | REPRISE, entrée du 29/10 à 12h00 |
| Lot Dauphine (un site, 130 fiches) | collecte le 22/10, prod v2t le 30/10 à 19h11 : **8 jours** de calendrier ; plafond de recette 16,50 USD | REPRISE, entrées du 30/10 ; `docs/universites/dauphine/` |
| Domaine éco-gestion (retour d'expérience) | 1 h 47 de code, mais 14 h 39 actives et 18,17 USD : le coût est dans la recette et les décisions | `_orientai-ref/couverture-totale-2026-10-27/RAPPORT.md`, section 3 |
| Catalogue Parcoursup 2025 vers 2026 | 3 109 formations neuves, 2 696 fiches de la base absentes du catalogue 2026, 22 684 communes | `mesures/mesure_catalogue.json` |

## Vague 1 : catalogue Parcoursup 2027 et chaîne d'import annuelle

- **Quoi** : reconstruire la base sur le catalogue de la session 2027 (ouverture le **jeudi 17/12/2026**, calendrier
  officiel), en faire une chaîne rejouable chaque année, et y ajouter MonMaster 2026 s'il paraît à temps.
- **Volume** : environ 25 800 formations au catalogue (2026 : 25 793). Par analogie avec 2025 vers 2026, de l'ordre
  de **3 100 neuves** (dont 1 748 en apprentissage l'an dernier) et **2 700 qui disparaissent** (11 % des fiches
  Parcoursup de la base). Parmi les neuves de 2026 : la **licence professorat des écoles** (125 fiches), que la base
  n'a pas (vrai manque relevé dans `relecture/echantillon_licence_master.md`).
- **Sources et licences** : `fr-esr-cartographie_formations_parcoursup` (Licence Ouverte 2.0) ; les statistiques de
  la session 2026 (`fr-esr-parcoursup`) **ne sont pas publiées** au 16/11 (API : session 2025 seule). L'an dernier,
  MonMaster 2025 a paru le 04/12/2025 et l'apprentissage Parcoursup 2025 le 18/02/2026 : MonMaster 2026 a une chance
  de paraître avant le 18/01 (supposé), les statistiques Parcoursup 2026 probablement pas.
- **Ce que l'élève verra au 18/01** : toutes les formations de la session 2027, avec les chiffres de la session 2025
  pour celles qui existaient, et **sans chiffres** pour les neuves (à dire clairement, pas à masquer).
- **Durée** (supposée, étalon L0-L4) : une **répétition générale sur le catalogue 2026, dès maintenant** (2 à 3 jours
  d'agent), puis 2 à 3 jours entre le 17/12 et la prod. Coût : une recette de l'ordre de **15 USD** (P2 : 15,44).
- **Tient avant le 18/01 : oui**, si la répétition est faite avant le 17/12. La fenêtre réelle est le 17/12 au 18/01,
  fêtes comprises.
- **Risque nommé** : 2 696 fiches disparues, c'est autant de conversations ou de « Mes possibilités » qui pointent vers
  un id mort ; la mémoire de l'élève est allumée en prod (déploiement 897839e5, commit 08e05e3c du 15/11). Mesuré : ce sont de vraies sorties du catalogue, pas des renumérotations (64 sur 2 696 retrouvées sous un autre code,
  témoin à 20 249 intitulés concordants sur 22 684). Il faut une règle d'affichage d'une fiche sortie, à écrire dans
  la répétition.

## Vague 2 : cursus complets (L2, L3, licence pro, M2, parcours) et poursuites

- **Quoi** : les entrées hors Parcoursup et MonMaster, et les liens « après cette formation, laquelle ».
- **Volume** (SISE 2024-25, public sous tutelle, lignes diplôme x établissement x année ; `mesures/mesure_sise.json`) :
  L2 **2 059**, L3 **1 909**, M2 **3 527**, licence professionnelle **1 193**, DU 1 533. La base en porte 0 (L2, L3,
  licence pro) et 31 (M2, Dauphine) (`mesures/mesure_publics.json`).
- **Sources et licences** :
  - SISE `fr-esr-principaux-diplomes-...` (Licence Ouverte 2.0) : l'existence de chaque année ;
  - InserSup (Licence Ouverte 2.0) : l'insertion des licences pro et des masters, au même code diplôme que SISE (clé
    vérifiée sur un cas par l'agent des sources, à vérifier en masse) ;
  - Onisep Idéo-fiches formations (ODbL) : 2 349 fiches avec leurs **poursuites d'études** (formation vers formation,
    au niveau national) et leurs métiers ;
  - les **capacités et conditions** d'entrée en L2, L3 ou M2 (eCandidat, sites) : **aucune source ouverte nationale**.
    Elles demandent la collecte de sites, donc la règle (`REGLE-collecte-sites.md`) et un analyseur par site.
- **Durée** (supposée) : existence et insertion des L2, L3, licences pro et M2 par SISE et InserSup, 4 à 6 jours ;
  poursuites nationales d'Onisep, 2 à 3 jours ; capacités et conditions par les sites : de l'ordre d'une semaine par
  famille de sites (étalon Dauphine : 8 jours pour un site), donc **des semaines** pour couvrir les universités.
- **Coût** : une recette par train (15 USD) ; collecte des sites, 0 USD de modèle.
- **Tient avant le 18/01 : en partie.** L'existence des L2, L3, licences pro et M2 et les poursuites nationales :
  plausible si Matteo les met avant la vague 1 ou en parallèle (deux constructions de base ne tournent pas ensemble
  sur cette machine : verrou `clairiere-lourd`). Les capacités et conditions : **non**.

## Vague 3 : grandes écoles, admissions parallèles, écoles privées reconnues

- **Volume** (Onisep, `mesures/compare_onisep.json` et `mesures/mesure_publics.json`) :
  - écoles spécialisées à titre RNCP : **2 821** actions (2 810 privées), 0 en base ;
  - diplômes visés, grade de licence, grade de master : 76 + 75 + 32, 0 en base ;
  - écoles d'ingénieurs : 876 actions, dont 608 dans un établissement que la base connaît **par son entrée post-bac
    seulement** ; l'entrée après prépa, après bac+2 ou bac+3 n'est nulle part ;
  - écoles de commerce visées bac+4 ou bac+5 : 161 actions ;
  - mastères spécialisés et MSc (labels CGE) : 415 actions ;
  - prépas : les intégrations par école ne couvrent que **MP, MPI et PSI** (`src/v2/prepas_scei_2025.json`) ; rien pour
    PC, PT, TSI, BCPST, ECG, ni les littéraires.
- **Sources et licences** :
  - reconnaissance : Onisep Idéo-fiches formations (ODbL ; seule source ouverte qui qualifie visa, grade, CTI au
    niveau de la formation), RNCP (Licence Ouverte 2.0, mis à jour chaque jour) ; liste des visas et grades au BO
    (arrêté `ESRS2604539A`, non lu) ; CTI : pas d'export public ;
  - insertion : InserSup couvre les **diplômes visés au grade de master** (52 662 lignes), donc des écoles privées ;
  - intégrations après prépa : SCEI (déjà lu pour MP, MPI, PSI, même format pour les autres filières, supposé), BCE
    pour les écoles de commerce (non sourcé) ;
  - **admissions parallèles** (Passerelle, Tremplin, AST, admission sur titre) : **aucune source ouverte** ; sites des
    concours et des écoles, donc la règle de collecte, et la question de la licence des privés (R7).
  - CGE : reproduction soumise à autorisation écrite (mentions légales) ; à demander ou à laisser.
- **Durée** (supposée) : écoles reconnues par Onisep, RNCP et InserSup, 5 à 8 jours ; SCEI pour les autres filières
  scientifiques, 2 à 3 jours ; admissions parallèles, plusieurs semaines (sites).
- **Tient avant le 18/01 : non** pour l'ensemble ; **SCEI des autres filières : oui**, c'est petit et le format existe.

## Vague métiers (les deux sens, salaire, avenir)

- **Ce que la base a** (`mesures/mesure_base.json`, `mesures/mesure_metiers.json`) : 707 métiers, tous Onisep, reliés
  au **diplôme national** (71 % des fiches ont au moins un métier par ce chemin) ; **aucun** métier relié à une
  formation précise hors Dauphine (34 fiches) ; **aucun salaire ni perspective** porté par un métier.
- **Ce qui existe** :
  - Onisep fiches métiers : 1 138 métiers (431 de plus que la base), 889 avec un texte de salaire de début de
    carrière (texte libre, à extraire et à relire) ;
  - sens « je veux devenir X » : par les formations minimales requises d'Onisep, **782 métiers sur 1 124** mènent à au
    moins une formation du supérieur que la base a déjà (borne haute, rapprochement par établissement) ;
  - sens « après ces études, quels métiers » : Onisep fiches formations (6 756 liens formation vers métier) ; RNCP vers
    ROME pour 12 674 des 28 499 actions Onisep du supérieur (codes ROME larges) ;
  - avenir : DARES Métiers en 2030 (en local, FAP x région, rapport de 2022, licence à revérifier, non branché) ;
  - salaires par diplôme : InserSup (déjà en base pour 8 549 fiches).
- **Durée** (supposée) : métiers manquants et sens « devenir X » branchés, 3 à 4 jours ; salaires de début Onisep
  (extraction et relecture), 2 à 3 jours ; DARES 2030 (passage FAP vers ROME à sourcer), 2 à 3 jours.
- **Tient avant le 18/01 : oui pour le sens « devenir X » et les métiers manquants ; probable pour les salaires de
  début ; DARES à condition d'avoir le passage FAP vers ROME.**

## Ce que je propose pour le 18/01 (à arbitrer)

1. **Vague 1 entière**, avec sa répétition générale sur le catalogue 2026 **avant le 17/12**. Non négociable à mon
   sens : sans elle, la base du 18/01 décrit une session passée.
2. **Vague métiers, sens « devenir X » et salaires de début** : c'est la demande la plus forte de Matteo (15527) et
   les données sont prêtes.
3. **Vague 2, existence des L2, L3, licences pro, M2 et poursuites nationales**, sans les capacités.
4. **Vague 3, SCEI des autres filières** seulement.
5. Après le 18/01 : écoles reconnues, admissions parallèles, capacités par les sites.

Charge totale supposée des points 1 à 4 : **15 à 22 jours d'agent**, 3 trains de recette (environ 45 USD). Une
Claudette n'y suffit pas avant le 18/01 ; deux, avec le verrou de construction partagé, c'est tenable sur le papier
(supposé ; les lots L0 à L4 et P1, P2 ont été menés par les deux Claudette, REPRISE du 27/10 au 29/10).

## Décisions demandées à Matteo

- **D1. Licence ODbL d'Onisep.** Onisep est déjà en base (métiers, actions du supérieur) sous ODbL, et les vagues 2,
  3 et métiers s'appuient davantage sur Onisep. L'ODbL demande de partager à l'identique une base dérivée utilisée
  publiquement. La portée exacte pour nous est marquée « avis juridique à prendre » depuis le plan des domaines : à
  trancher avant d'étendre.
- **D2. Ordre des vagues** pour le 18/01 (proposition ci-dessus).
- **D3. Écoles privées** : relever des faits « selon l'école » sur des sites privés sans licence (R7), ou attendre des
  accords écrits.
- **D4. CGE** : demander l'autorisation écrite, ou se passer des labels MS et MSc.
