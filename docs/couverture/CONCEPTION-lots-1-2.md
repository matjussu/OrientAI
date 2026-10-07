# Couverture info et santé, lots 1 et 2 : conception (avant tout code), 07/10/2026

Ordre 2026-10-07-1611 (Jarvis), cap de Matteo (11733, 11753, 11758) : viser 100 % maths, info et santé, en prenant le
temps sur la donnée. État des lieux : `~/projets/_orientai-ref/couverture-2026-10-07/` (Jarvis, base de prod
`c44cb994d85e`). Cette conception est écrite et envoyée à Jarvis avant tout code ; il y ajoute les sources de ses
recherches. Rien n'est construit, aucun appel payant.

## 0. Mesures de départ, refaites à ma mesure (lecture seule, base `c44cb994d85e`, brut Onisep du 15/09/2026)

Scripts : `docs/couverture/mesures/` (versionnés avec ce document).

**Licences dont le rangement principal s'affiche « Informatique »** (`rangement_lu`, `cle = 'info'`) : 82 fiches de type
licence, classées par la règle F1 (`graphe_fil_maths.FilMaths.licences` : filière Parcoursup dont la mention est dans
l'annexe de l'arrêté du 29/06/2026, `doubles_licences.csv` pour les doubles) :

| Classe | Fiches | Par la règle F1 |
|---|---:|---|
| licence simple, filière « Informatique » | 60 | rattachables à `dn:licence:INFORMATIQUE` |
| double licence déjà reliée (périmètre maths) | 14 | inchangées |
| double licence, filière dans l'annexe | 7 | rattachables (filières : Informatique 1, Lettres 1, Informatique et Sciences de la vie 2, Droit et Informatique 1, ...), seconde mention par `doubles_licences.csv` |
| double licence, filière hors de l'annexe | 1 | non rattachée (LLCER, `psup:24026`), alarme comme en F1 |

**Écart à l'état des lieux** : 67 fiches rattachables (60 + 7), pas 62 ni « 3 doubles ». La mesure c5 ne comptait que les
noeuds de mention déjà en base ; la règle F1 crée le noeud de toute mention de l'annexe atteinte.

**Santé, types sans métier** : 640 fiches, 14 filières Parcoursup (lues sur les fiches, pas tapées) :
- IFSI : 344 fiches, 1 filière (« D.E Infirmier ») ;
- diplômes de santé : 185 fiches, 9 filières ;
- BTS santé : 111 fiches, 4 filières.

**Correspondance filière vers formation Onisep (FOR)** : pour chaque filière, une seule FOR du brut Idéo dont le libellé est
celui du diplôme (recherche dans `for_libelle` de `graphe_metiers.Sources`, toutes les candidates listées et écartées une
par une), et les métiers dont la fiche cite cette FOR dans ses formations minimales requises :

| Filière Parcoursup | FOR | Libellé Onisep | Métiers (formations minimales) | Témoin UAI |
|---|---|---|---|---|
| D.E Infirmier | FOR.2378 | diplôme d'État d'infirmier | 5 : infirmier/ère, infirmier/ère coordinateur/trice, humanitaire, scolaire ; assistant/e médical/e | 329/344 |
| DTS Imagerie médicale et radiologie thérapeutique | FOR.6827 | DTS imagerie médicale et radiologie thérapeutique | manipulateur/trice d'électroradiologie médicale | 33/36 |
| D.E manipulateur/trice en électroradiologie médicale | FOR.1112 | diplôme d'État de manipulateur d'électroradiologie médicale | manipulateur/trice d'électroradiologie médicale | 19/28 |
| D.E Ergothérapeute | FOR.1113 | diplôme d'État d'ergothérapeute | ergothérapeute | 22/29 |
| Certificat de capacité d'Orthophoniste | FOR.1180 | certificat de capacité d'orthophoniste | orthophoniste | 17/22 |
| D.E Psychomotricien | FOR.1179 | diplôme d'État de psychomotricien | psychomotricien/ne | 16/21 |
| Certificat de capacité d'Orthoptiste | FOR.372 | certificat de capacité d'orthoptiste | orthoptiste | 11/21 |
| D.E Pédicure-Podologue | FOR.652 | diplôme d'État de pédicure-podologue | pédicure-podologue | 13/14 |
| D.E Audioprothésiste | FOR.9301 | diplôme d'État d'audioprothésiste | audioprothésiste | 5/11 |
| D.E Technicien de Laboratoire Médical | FOR.10383 | diplôme d'État de technicien de laboratoire médical | technicien/ne biologiste ; technicien/ne d'analyses biomédicales | 1/3 |
| BTS Diététique et nutrition | FOR.10892 | BTS diététique et nutrition | diététicien/ne | 37/38 |
| BTS Biologie médicale | FOR.10910 | BTS biologie médicale | technicien/ne biologiste ; d'analyses biomédicales ; de recherche en biologie | 34/36 |
| BTS Opticien-Lunetier | FOR.578 | BTS opticien-lunetier | opticien/ne-lunetier/ère | 29/30 |
| BTS Prothésiste dentaire | FOR.8651 | BTS prothésiste dentaire | prothésiste dentaire | 5/7 |

Témoin UAI : part des fiches dont l'établissement (UAI de la fiche) porte, dans Idéo-Actions de formation, une action de
cette FOR ; 571 sur 640 (89 %). Il confirme la correspondance au niveau du diplôme ; il n'est pas une condition par
fiche (les 69 écarts sont des UAI qui diffèrent entre Parcoursup et l'Onisep, à lire, non lus à ce jour).

Écartées, avec leur motif : variantes de l'infirmier (pratique avancée FOR.6592 à 6595 et 8203, bloc opératoire FOR.7664 :
autres diplômes) ; DES de médecine (FOR.1728, FOR.1390 : autres diplômes) ; prothésiste dentaire hors BTS (FOR.12907,
12908 : autres titres) ; DU de préparation (FOR.8410, FOR.2057) ; bachelor diététique (FOR.3927).

**Info, formations Onisep des mentions** : « licence mention informatique » FOR.11109, 3 métiers (développeur/euse
informatique, médiateur/trice scientifique, technicien/ne de maintenance en informatique). Pour mémoire (hors lot 1 tel
qu'écrit) : « master mention informatique » FOR.10363, 31 métiers ; « master mention informatique et ingénierie des
systèmes complexes » FOR.5106, 17.

## 1. Lot 1 : licences info vers leur mention nationale

**Règle** : celle de F1, inchangée, appliquée au périmètre des licences dont le rangement principal s'affiche
`dom:aff:info` (libellé relu par Matteo, 11302), en plus de `dom:aff:maths`. Le périmètre des masters reste celui des maths
(l'ordre ne vise que les licences).

**Liens créés** (mêmes règles, mêmes sources que F1) :
- `releve_de` fiche vers `dn:licence:<filière normée>`, `mention_licence_annexe_2026`, `exact_code`, source
  `parcoursup_2025`, preuve « filière Parcoursup « … » » : 67 fiches ;
- seconde mention des 7 doubles, `seconde_mention_double_licence`, statut de `regles_relues_fil.csv` (ou de
  `liens_fil_decides.csv` pour une décision nommée) ;
- noeuds `diplome_national` des mentions de licence atteintes et leurs `compatible_reglementaire` vers les masters de
  l'annexe (`compat_annexe_2026`) : la mention Informatique y est déjà ; les doubles en ajoutent (à compter à la
  construction).

**Métiers** : `graphe_metiers.Metiers.mentions` lit les mentions atteintes par le périmètre ; `dn:licence:INFORMATIQUE`
y entre, jointe à FOR.11109 par libellé exact (« licence mention informatique »), d'où 3 liens `accessible_avec` au statut
de `relecture_mentions.csv` : `propose` tant que Matteo n'a pas relu la mention (point 4). Les métiers rendus par les
masters compatibles des maths (data scientist, cryptologue...) sont déjà relus.

**Exclu** : la double licence LLCER hors de l'annexe (1 fiche, nommée en alarme) ; les LAS à dominante info (16, lot
PASS/LAS) ; les masters info (300 fiches) : la décision d'y étendre le périmètre est à Jarvis (section 6, question 1).

## 2. Lot 2 : diplômes de santé vers leur formation Onisep et leurs métiers

**Table de correspondance relue** `data/reference/metiers/correspondance_for_sante.csv` (14 lignes) : `type` Parcoursup,
`filiere` (copiée des fiches par script, jamais tapée), `noeud`, `FOR`, `libelle_for` (lu dans le brut), `temoin_uai`,
`statut` (`propose`), `relu_par`, `relu_le`, `note`. Une ligne par filière, une FOR par ligne : 1 pour 1. La table est
extraite par script, relue par Matteo (ou Jarvis par délégation nommée) ; une ligne non `valide` ne crée aucun lien
exposé.

**Noeuds diplôme** (`diplome_national`, un par ligne) : `dn:<niveau>:<intitulé normé>`, avec `niveau` dans `diplome_etat`,
`certificat_capacite`, `dts`, `bts` (type_formation du même nom), libellé = libellé de la FOR, identifiant `onisep_for`.
Exemples : `dn:diplome_etat:INFIRMIER`, `dn:certificat_capacite:ORTHOPHONISTE`, `dn:bts:DIETETIQUE ET NUTRITION`.

**Liens** :
- `releve_de` fiche vers son noeud, règle neuve `correspondance_for_sante_2026`, source `parcoursup_2025`, preuve
  « filière Parcoursup « … » ; correspondance_for_sante.csv:<ligne> », statut de la ligne ;
- `accessible_avec` noeud vers métier, `onisep_formation_min_requise` (règle existante), source `onisep_ideo_fiches_metiers`,
  preuve « FOR.n « … » dans les formations minimales requises de MET.n », statut de la ligne de relecture de la mention.

**Métiers** : noeuds `met:MET.n` créés par `Metiers.noeud_metier` comme pour les maths (niveau d'accès, voie d'accès,
codes ROME, table des noms) ; environ 18 métiers distincts (section 0). La jointure se fait par la FOR de la table, comme une
ligne d'alias (`alias_mention_metier.csv`), pas par un index de libellé : `mention_vers_metiers` reçoit la FOR explicite.

**Exclu** : PASS et LAS (800 fiches, autre lot : leur suite est une filière de santé, pas un métier direct) ; insertion
(aucun dispositif InserSup pour les diplômes d'État, mesure c3 ; InserJeunes pour les BTS : lot d'insertion) ; les FOR
écartées en section 0.

## 3. Outil `metiers` (v2i) : ce qui doit tenir

- Sens formation vers métiers (`depuis_formation_v06`) sur une fiche IFSI, DE, DTS, BTS : la tête et les lignes lisent
  `type_formation` (« Diplome_etat … » serait illisible) : libellé de niveau à prévoir (« diplôme d'État », « certificat
  de capacité », « DTS », « BTS ») ; aucune suite (pas de compatibilité MESR hors licence) ; `liste_limitee` par le compte
  de la fiche (`metiers_fiches.json` couvre déjà tous les MET).
- Sens métier vers diplômes (`vers_parcours_v06`) sur « infirmier », « diététicien » : formations minimales avec leur
  niveau, compte de la fiche, voie d'accès Onisep.
- `_mention_demandee` (entrée par mention, « master Actuariat ») : à vérifier pour « BTS diététique » et « diplôme d'État
  d'infirmier ».
- Lexique des noms (F2, `TableNoms`) : il ne lit que les métiers de `metier_lu` (statut exposé, `src/v2/metiers.py:159`) :
  avant la relecture, aucun changement de comportement ; après, F2 voit aussi les noms de santé et d'info.
- Maths inchangées : rejeu hors ligne des appels `metiers` des bancs (07/10, rebanc) et du rejeu 8.1, sortie identique à
  l'octet ou écart rattaché à une cause.

## 4. Liste à relire par Matteo (point 4 de l'ordre)

Générée par script depuis la base construite : par mention ou diplôme, la formation Onisep jointe, les métiers et leur
niveau, avec le lien de la fiche Onisep ; en français courant, comme la liste des 23 mentions du 05/10 (11546). Sa
validation passe dans `relecture_mentions.csv` et `correspondance_for_sante.csv` (statut `valide`, `relu_par`, message).

## 5. Critères d'acceptation (chiffrés, écrits avant)

1. Couverture c5 (définition de Jarvis, `c5_definition.py`), rejouée sur la base construite, en deux états : liens tels que
   construits (`propose` invisibles), puis relecture simulée (`valide`) ; par domaine et type. Attendu, état relu :
   - info, licence : 60 sur 60 avec au moins une suite et au moins un métier ;
   - info, double licence : les 7 rattachées gagnent la suite ;
   - santé, IFSI : 344 sur 344 ; diplômes de santé : 185 sur 185 ; BTS santé : 111 sur 111, avec au moins un métier ;
   - maths : identique à avant.
   Tout écart se dit, fiche par fiche.
2. 0 lien neuf sans `source_id` ni `preuve` (contrôle de la construction, avec son levier vu rougir).
3. Témoins positifs : une fiche IFSI atteint infirmier/ère ; une fiche BTS diététique atteint diététicien/ne ; une licence
   Informatique atteint développeur/euse informatique (après relecture). Témoins négatifs : une licence de Droit simple
   n'est pas rattachée à `dn:licence:INFORMATIQUE` ; une LAS info ne l'est pas ; FOR.6592 (pratique avancée) n'est jointe
   à rien ; la double LLCER reste en alarme.
4. Base neuve : empreinte canonique et sha du fichier ; `couverture.py --verifier` ; `metiers_fiches.json --verifier`.
5. Suite complète verte réseau coupé ; outil `metiers` maths identique (section 3).
6. Mise en prod préparée, rien sans go : nouvelle base sur le volume (dossier neuf), variable de base, code si l'outil
   change (section 3), retour arrière (variable vers `base_c_20261005_metiers` et revert).

## 6. À trancher par Jarvis avant le code

1. **Masters info** : les ajouter au lot 1 (mêmes règles F1 : `mention_master_annexe_2026` sur la mention MonMaster) ?
   300 fiches gagneraient les métiers de leur mention (31 pour Informatique). Sans eux, les licences info n'atteignent les
   métiers de l'informatique que par FOR.11109 (3 métiers).
2. **Nom des noeuds de santé** : `dn:diplome_etat:INFIRMIER` (proposé) ou un autre schéma.
3. **Témoin UAI** : le garder comme témoin seul (proposé), ou exclure les fiches dont l'UAI ne porte pas l'action
   Onisep (69 fiches perdraient leurs métiers) ?
4. **« assistant/e médical/e »** atteint par le D.E infirmier : l'Onisep le cite dans les formations minimales (FOR.2378) ;
   il sera dans la liste de relecture, pas filtré par moi.
5. Sources de tes recherches (France compétences, arrêtés de formation, DREES) : je les porterai en `source` des
   noeuds et en note de la table.

## 7. Ce qui n'est pas établi

- Que les 69 écarts UAI ne cachent pas une fiche mal classée (aucune lue).
- Que les fiches santé du lot sont toutes en rangement principal Santé : mesuré sur `c1_out.json` de Jarvis (rôle
  principal), à recompter sur la base construite.
- Le comportement de l'outil sur les nouveaux noeuds : seulement par la lecture du code ici ; mesuré au point 3.
