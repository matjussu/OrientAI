# Fiche d'école, variante B « chiffres d'abord » : conception (ordre 2026-11-21-1625)

Matteo a choisi la variante B sur captures (Telegram 15887, 21/11), maquette `maquette/fiche-ecole-variantes` du front.
Objectif : qu'un élève voie d'un coup d'œil, sur chacune des 379 fiches d'école, quel diplôme c'est, combien il coûte,
combien de places il y a et ce que deviennent les diplômés. Contrat site-moteur : `fiche_ecole_b/CONTRACT.md`. Vecteurs :
`fiche_ecole_b/vecteurs.json`, écrits par `fiche_ecole_b/extraire_vecteurs.py`.

Toutes les mesures portent sur la base servie (sha256 du fichier `6c6761484548`, en prod depuis le 20/11) et sur les
379 fiches qui portent `ecole_cle`, lues par `src.api.fiches.lire` sans modèle, le 21/11.

## 1. Décision à prendre d'abord : la base change-t-elle ?

L'intitulé de l'Onisep (« bachelor en sciences du management - ... ») et le niveau d'entrée et de sortie ne sont **pas
dans la base**. Ils vivent dans `data/reference/v3b_actions.json`, que l'image Docker ne copie pas (Dockerfile relu le
21/11 : aucun `COPY data/reference`). La route ne peut donc lire que ce que la base porte.

| | Règle pleine (intitulé de l'Onisep, nom Parcoursup, intitulé RNCP) | Base seule (nom Parcoursup ou de la fiche) |
|---|---|---|
| Fiches dont le titre dit le type | 217 sur 379 | 155 sur 379 |
| Bachelor de l'ESSEC (psup:26156), PSB (psup:26129) | « Bachelor », « Programme grande école » | repli : leur nom Parcoursup est « Formation des écoles de commerce et de management » |

Les 62 fiches perdues sont 60 fiches Parcoursup et 2 fiches d'école. Ce sont justement celles de la recette. **Je propose
la base** : ajouter trois champs à la construction (section 5). C'est une reconstruction de la base et une mise en prod
de la base, comme pour la V3b. Le lot « après prépa » (#347) est du code seul, sans base (description de la PR relue le
21/11) : ce lot porte donc la prochaine reconstruction, après lui.

Le niveau peut se lire, sans base neuve, dans la phrase `ecole_entree` (« On y entre après le bac, pour 4 ans ; on en sort
à bac+4. »), au format attendu sur 379 fiches sur 379. Mais ce serait relire une phrase que notre propre construction a
écrite. Avec la base neuve, le niveau devient un champ en nombres.

## 2. Le bloc structuré que la route ajoute

La route `GET /v2/fiches` garde tout ce qu'elle rend aujourd'hui et ajoute, à côté de `selon_ecole`, un bloc `ecole`
(détail champ par champ, types et absences : CONTRACT.md) :

- `titre` : type de diplôme retenu, source de ce type, libellé affiché, intitulé de l'Onisep ;
- `reconnaissance` : visé ou non, grade (licence, master ou aucun), identifiant et date de fin RNCP ;
- `niveau` : entrée et sortie en bac+N, durée en années ;
- `valeur` : la phrase « ce que vaut le diplôme », sans l'identifiant RNCP ni la consigne réservée au modèle (D2) ;
- `prix` : total et par an en euros quand la base les porte, et la phrase de l'Onisep pour les nuances (fourchette,
  total partiel) ;
- `places` : les portes du ministère (voie, nombre, moment d'entrée, campus) avec leur portée, qui est « programme » ;
- `devenir` : parts en pourcentage, effectif suivi, promotion, portée (« école, tous campus » ou « diplôme »), salaire ;
- `sources` : les mêmes que `selon_ecole`.

**Ce qui reste en phrases.**
- `selon_ecole.lignes` ne change pas. Claire lit ces phrases par `lire_fiche` (`src/v2/ecoles.lignes_ecole`), et rien
  ne lui est retiré.
- Le site cesse simplement d'afficher ces lignes quand le bloc `ecole` est là.
- Une route sans `ecole` (n'importe quelle fiche d'avant) s'affiche comme aujourd'hui.

## 3. La règle du titre

- **Type** : premier mot de diplôme trouvé, dans cet ordre de sources : intitulé de l'Onisep, nom Parcoursup, intitulé
  RNCP. Mots cherchés : Bachelor, BBA, programme grande école, MSc, MBA, master, ingénieur.
  - Étendue mesurée : Bachelor 127, Programme grande école 82, MSc 4, Diplôme d'ingénieur 2, Master 2.
  - Sources du type : Onisep 196, Parcoursup 17, RNCP 4.
  - « BBA » n'est écrit dans aucun champ, donc n'est jamais affiché. C'est le cas de l'ESSEC : seule une note de
    relecture le mentionne.
- **Repli, pour 162 fiches** : « Diplôme visé par l'État ». Il n'invente aucun type : il dit ce que porte le RNCP.
  - Ventilation : 102 visés sans grade, 58 de grade master, 2 de grade licence.
  - Le grade est affiché dans le bandeau (« visé, grade de master »).
  - La maquette écrivait « Diplôme visé ». La forme longue est plus juste pour un élève, Matteo peut trancher.
- **Libellé affiché** : « type, école » (« Bachelor, ESSEC Business School »). L'intitulé de l'Onisep vient dessous.
- **Où vit la règle** : dans `src/api`, nouveau module du bloc `ecole`, et pas dans `forme.nom_affiche`.
  - Le champ `nom` de la route ne change pas, et la règle ne change rien à ce que Claire dit.
  - Ce `nom` sert aussi aux cartes de la conversation (`forme.formations`) et à la désignation par Claire
    (`src/v2/designation.nom_carte` le recopie). Le changer toucherait le moteur mesuré et la désignation.
  - Le titre de la fiche lit `ecole.titre.libelle` ; les cartes gardent leur nom. Porter le titre sur les cartes est
    une suite possible, proposée au backlog.

## 4. Le bandeau : règle de chaque chiffre quand la donnée manque ou trompe

Les quatre tuiles, dans l'ordre : niveau, prix, places, devenir. Étendue mesurée sur les 379 fiches (sortie de
`extraire_vecteurs.py`) :

| Tuile | Règle | Étendue |
|---|---|---|
| Niveau | « Bac+N » ; libellé « visé, grade de licence ou de master », « visé, sans grade » | 379 |
| Prix | par an quand la base l'a (« 18 000 € par an environ ») | 328 |
| | fourchette ou phrase sans nombre : « Selon le parcours », la section Coût donne la phrase | 49 |
| | rien : « Non publié » | 2 |
| Places | Parcoursup d'abord (« 290 places sur Parcoursup en 2025 », portée : cette formation) | 193 |
| | sinon le concours principal du ministère, avec sa portée (« 445 places au concours, tout le programme ») | 145 |
| | un concours principal dont toutes les portes nomment un campus dit ce campus (Clermont, 40 ; B597) | 1 |
| | aucune des deux : tuile absente | 40 |
| Devenir | situation la plus fréquente des deux suivies (« 64 % poursuivent leurs études ») | 166 |
| | « autre situation » au-dessus du seuil : « Peu suivi », avec la part | 20 |
| | aucun devenir publié : « Non publié » | 193 |

Règles qui ne bougent pas :
- **Jamais d'addition** entre Parcoursup et le ministère. Ils ne comptent pas la même chose : sur 170 fiches, le concours
  principal du ministère diffère des places Parcoursup (ESSEC : 620 contre 290 ; EGC : 70 contre 20).
- Côté ministère, la tuile ne somme que les portes du concours principal (`principale`, `prepa`), jamais les admissions
  sur titres ni les admissions internationales. La maquette avait d'abord écrit « 885 », soit 620 + 265, chiffre retiré.
- **Un diplôme, deux prix (B570).** 20 identifiants RNCP sur 151 ont plusieurs prix totaux selon les fiches. Chaque
  fiche montre le prix de son lieu, publié par l'Onisep, sans moyenne ni fusion.
- **Seuils à trancher par Matteo** (propositions, constantes de `extraire_vecteurs.py`) :
  - « autre situation » : au-dessus de 50 %, le devenir n'est pas mis en avant (20 fiches). À 40 %, 32 fiches seraient
    concernées. La phrase de la section garde son avertissement actuel au-dessus de 50 %.
  - petit effectif : sous 50 diplômés suivis, l'effectif s'écrit dans la tuile (« sur 38 diplômés »), 22 fiches.
  - Aucune fiche n'a moins de 25 suivis, et le seuil de 20 de la construction s'applique déjà.
- **Une porte sans nombre** (« non communiqué par l'école », 1 fiche, psup:48261) donne un nombre `null`, jamais 0.

## 5. Où tombe chaque changement

| Changement | Lieu | Empreinte |
|---|---|---|
| Trois champs neufs : `ecole_intitule` (Onisep), `ecole_niveau` (entrée, sortie, durée), `ecole_titre_type` (type et source, règle de la section 3) | construction, `src/collect/ecoles_v3b.py` ; base neuve | aucune sous `src/v2` ; nouvelle base, donc nouveau volume et variable `ORIENTIA_BASE_C_PATH` |
| Ces champs enregistrés avec `montre_au_modele = 0` | table `champ` de la base | Claire ne les lit pas ; `lignes_ecole` ne les cite pas |
| Bloc `ecole` de la route | `src/api/fiches.py` et un module neuf `src/api/fiche_ecole.py`, qui importe `rendu_v3b.parts_devenir` sans le modifier | `src_v2_sha` inchangé |
| Affichage | front : `fiches-schemas.ts` (schéma tolérant), `fiche.ts` (fonctions pures du bandeau), `Fiche.tsx` | sans effet sur le moteur |

Vérifications de recoupement :
- `controles_v3b.py` liste les champs `ecole_*` attendus. Les trois champs neufs y entrent, avec leurs témoins.
- #347 ne touche ni `src/api/fiches.py` ni `src/api/forme.py`, ni la construction des écoles (liste de ses fichiers
  relue le 21/11). Il modifie `src/v2/ecoles.py`, que ce lot ne modifie pas.

**Empilement.**
- Branche de construction partie de `main` une fois #347 fusionnée, ou de sa tête `5e0053a8` si elle ne l'est pas,
  re-ciblée sur `main` avant fusion (règle des PR empilées).
- Ordre des mises en prod :
  1. #347, code seul ;
  2. ce lot : base neuve puis code de la route, et le front avant le back. Le front tolère l'absence du bloc `ecole`,
     comme pour la V3b.
- Retour arrière : base précédente remise (variable) et revert de la fusion, d'un bloc.

## 6. Ce que la construction ouvre au backlog (numéros à partir de B630)

À verser à l'étape 2 :
- le titre des cartes de la conversation ;
- le choix « Diplôme visé par l'État » ou « Diplôme visé » ;
- les seuils de 50 % et de 50 diplômés ;
- les 40 fiches sans aucun chiffre de places ;
- la phrase « Selon le parcours » pour les 49 fourchettes.
